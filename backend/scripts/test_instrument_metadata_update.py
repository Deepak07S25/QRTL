
from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository


def main():
    db = SessionLocal()

    try:
        repository = InstrumentRepository(db)

        instrument_id = 2
        instrument = repository.get_by_id(instrument_id)

        assert instrument is not None, "RELIANCE instrument not found"

        original_name = instrument.name
        original_isin = instrument.isin

        # Test 1: Update name only
        updated = repository.update_metadata(
            instrument_id,
            name="QRTL Temporary Test Name",
        )

        assert updated.name == "QRTL Temporary Test Name"
        assert updated.isin == original_isin

        print("PASS: Name updated without changing ISIN")

        # Test 2: Update ISIN only
        updated = repository.update_metadata(
            instrument_id,
            isin="INE002A01018",
        )

        assert updated.isin == "INE002A01018"
        assert updated.name == "QRTL Temporary Test Name"

        print("PASS: ISIN updated without changing name")

        # Test 3: Update both fields
        updated = repository.update_metadata(
            instrument_id,
            name="Reliance Industries Limited",
            isin="INE002A01018",
        )

        assert updated.name == "Reliance Industries Limited"
        assert updated.isin == "INE002A01018"

        print("PASS: Both metadata fields updated")

        # Test 4: Non-existing instrument
        missing = repository.update_metadata(
            999999,
            name="Unknown Company",
        )

        assert missing is None

        print("PASS: Non-existing instrument returns None")

        # Roll back all test changes
        db.rollback()

        print("PASS: Test changes rolled back")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
