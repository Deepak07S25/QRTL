
from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository
from app.services.nse_instrument_master_provider import (
    NSEInstrumentMasterProvider,
)
from app.services.instrument_master_sync_service import (
    InstrumentMasterSyncService,
)
from app.services.instrument_registry_service import (
    InstrumentRegistryService,
)


NSE_FILE = r"C:\Users\Deepak Singh\QRTL\NSE_CM_security_21122026.csv.gz"


def print_report(title, report):
    print(f"\n{title}")
    print("Source:", report.source_count)
    print("Accepted:", report.accepted_count)
    print("Warnings:", report.warning_count)
    print("Rejected:", report.rejected_count)
    print("Created:", report.created_count)
    print("Existing:", report.existing_count)
    print("Updated:", report.updated_count)


def main():
    db = SessionLocal()

    try:
        provider = NSEInstrumentMasterProvider(NSE_FILE)
        repository = InstrumentRepository(db)
        registry_service = InstrumentRegistryService(repository)

        sync_service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry_service,
        )

        # First synchronization
        first_report = sync_service.sync()

        print_report("FIRST SYNCHRONIZATION", first_report)

        assert first_report.accepted_count > 0

        assert (
            first_report.created_count + first_report.existing_count
            == first_report.accepted_count
        )

        assert first_report.updated_count <= first_report.existing_count

        # Second synchronization
        second_report = sync_service.sync()

        print_report("SECOND SYNCHRONIZATION", second_report)

        assert second_report.created_count == 0

        assert (
            second_report.existing_count
            == second_report.accepted_count
        )

        assert second_report.updated_count == 0

        print("\nPASS: NSE synchronization and idempotency verified")

    except Exception:
        db.rollback()
        raise

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()
