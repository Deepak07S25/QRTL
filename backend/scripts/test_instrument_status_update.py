
from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository


def main():
    db = SessionLocal()

    try:
        repository = InstrumentRepository(db)
        instrument_id = 2

        # Test 1: Deactivate instrument
        updated = repository.update_status(
            instrument_id,
            "INACTIVE",
        )

        assert updated is not None
        assert updated.status == "INACTIVE"

        print("PASS: Instrument deactivated")

        # Test 2: Activate instrument
        updated = repository.update_status(
            instrument_id,
            "ACTIVE",
        )

        assert updated.status == "ACTIVE"

        print("PASS: Instrument activated")

        # Test 3: Normalize lowercase and whitespace
        updated = repository.update_status(
            instrument_id,
            " inactive ",
        )

        assert updated.status == "INACTIVE"

        print("PASS: Status normalized correctly")

        # Test 4: Reject invalid status
        try:
            repository.update_status(
                instrument_id,
                "DELETED",
            )
            raise AssertionError("Invalid status was accepted")

        except ValueError:
            print("PASS: Invalid status rejected")

        # Test 5: Missing instrument
        missing = repository.update_status(
            999999,
            "ACTIVE",
        )

        assert missing is None

        print("PASS: Missing instrument returns None")

        # Roll back test changes
        db.rollback()

        print("PASS: Test changes rolled back")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
