
from unittest.mock import Mock

from app.core.database import SessionLocal
from app.core.instrument_master import NormalizedInstrument
from app.core.market_data import Exchange, InstrumentKey, InstrumentType
from app.repositories.instrument_repository import InstrumentRepository
from app.services.instrument_master_sync_service import (
    InstrumentMasterSyncService,
)
from app.services.instrument_registry_service import (
    InstrumentRegistryService,
)


def main():
    db = SessionLocal()

    try:
        repository = InstrumentRepository(db)
        registry_service = InstrumentRegistryService(repository)

        # Step 1: Define a unique test instrument.
        instrument = NormalizedInstrument(
            key=InstrumentKey(
                "QRTLTESTROLLBACK",
                Exchange.NSE,
                InstrumentType.EQUITY,
            ),
            name="QRTL Rollback Test Company",
            isin="INE002A01018",
            exchange_instrument_id="999999",
            nse_security_series="EQ",
            nse_market_status_code="6",
            nse_deletion_flag="N",
        )

        # Step 2: Ensure the test instrument does not already exist.
        existing = repository.get_by_key(instrument.key)

        assert existing is None, (
            "Test instrument already exists. "
            "Choose another unique symbol."
        )

        print("PASS: Test instrument does not already exist")

        # Step 3: Create a mock provider.
        provider = Mock()
        provider.fetch_instruments.return_value = [instrument]
        provider.rejected_records = []

        # Step 4: Create the synchronization service.
        sync_service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry_service,
        )

        # Step 5: Synchronize the instrument.
        report = sync_service.sync()

        assert report.created_count == 1
        assert report.accepted_count == 1

        print("PASS: Instrument synchronized")

        # Step 6: Verify it exists inside the transaction.
        saved = repository.get_by_key(instrument.key)

        assert saved is not None
        assert saved.symbol == "QRTLTESTROLLBACK"

        print("PASS: Instrument exists before rollback")

        # Step 7: Roll back the transaction.
        db.rollback()

        print("PASS: Database transaction rolled back")

        # Step 8: Verify the instrument no longer exists.
        after_rollback = repository.get_by_key(instrument.key)

        assert after_rollback is None, (
            "Instrument still exists after rollback"
        )

        print("PASS: Instrument does not exist after rollback")

        print("\nPASS: Sync transaction rollback verified")

    except Exception:
        db.rollback()
        raise

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()
