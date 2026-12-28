
from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository
from app.services.bse_instrument_master_provider import (
    BSEInstrumentMasterProvider,
)
from app.services.instrument_master_sync_service import (
    InstrumentMasterSyncService,
)
from app.services.instrument_registry_service import (
    InstrumentRegistryService,
)


BSE_FILE = r"C:\Users\Deepak Singh\QRTL\scrip.zip"


def print_report(title, report):
    print(f"\n{title}")
    print("Source:", report.source_count)
    print("Accepted:", report.accepted_count)
    print("Warnings:", report.warning_count)
    print("Rejected:", report.rejected_count)
    print("Provider rejected:", len(report.provider_rejected))
    print("Created:", report.created_count)
    print("Existing:", report.existing_count)
    print("Updated:", report.updated_count)


def main():
    db = SessionLocal()

    try:
        provider = BSEInstrumentMasterProvider(BSE_FILE)
        repository = InstrumentRepository(db)
        registry_service = InstrumentRegistryService(repository)

        sync_service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry_service,
        )

        first_report = sync_service.sync()
        print_report("FIRST SYNCHRONIZATION", first_report)

        assert first_report.accepted_count > 0
        assert len(first_report.provider_rejected) == 4

        assert (
            first_report.created_count + first_report.existing_count
            == first_report.accepted_count
        )

        assert first_report.updated_count <= first_report.existing_count

        second_report = sync_service.sync()
        print_report("SECOND SYNCHRONIZATION", second_report)

        assert second_report.created_count == 0
        assert second_report.existing_count == second_report.accepted_count
        assert second_report.updated_count == 0
        assert len(second_report.provider_rejected) == 4

        print("\nPASS: BSE synchronization and idempotency verified")

    except Exception:
        db.rollback()
        raise

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()
