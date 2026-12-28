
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

        first = NormalizedInstrument(
            key=InstrumentKey(
                "QRTLATOMICONE",
                Exchange.NSE,
                InstrumentType.EQUITY,
            ),
            name="QRTL Atomic Test One",
            isin="INE002A01018",
            nse_security_series="EQ",
            nse_deletion_flag="N",
        )

        second = NormalizedInstrument(
            key=InstrumentKey(
                "QRTLATOMICTWO",
                Exchange.NSE,
                InstrumentType.EQUITY,
            ),
            name="QRTL Atomic Test Two",
            isin="INE002A01018",
            nse_security_series="EQ",
            nse_deletion_flag="N",
        )

        # Ensure both test instruments are absent.
        assert repository.get_by_key(first.key) is None
        assert repository.get_by_key(second.key) is None

        print("PASS: Both test instruments are initially absent")

        provider = Mock()
        provider.fetch_instruments.return_value = [first, second]
        provider.rejected_records = []

        sync_service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry_service,
        )

        # Keep the original registration method.
        original_register = registry_service.register_instrument

        registration_count = 0

        def fail_on_second_registration(*args, **kwargs):
            nonlocal registration_count
            registration_count += 1

            if registration_count == 2:
                raise RuntimeError("Simulated registration failure")

            return original_register(*args, **kwargs)

        registry_service.register_instrument = (
            fail_on_second_registration
        )

        # Run synchronization and simulate a failure.
        try:
            sync_service.sync()
            raise AssertionError("Expected simulated failure")
        except RuntimeError as error:
            assert str(error) == "Simulated registration failure"
            print("PASS: Second registration failed as expected")

        # Roll back the transaction.
        db.rollback()

        print("PASS: Transaction rolled back")

        # Verify neither instrument was retained.
        first_after = repository.get_by_key(first.key)
        second_after = repository.get_by_key(second.key)

        assert first_after is None
        assert second_after is None

        print("PASS: First instrument does not exist")
        print("PASS: Second instrument does not exist")

        print("\nPASS: Partial-failure atomicity verified")

    except Exception:
        db.rollback()
        raise

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()
