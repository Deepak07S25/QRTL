
from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository


def main():
    db = SessionLocal()

    try:
        repository = InstrumentRepository(db)

        # Test 1: Existing instrument
        instrument = repository.get_by_id(2)

        assert instrument is not None, (
            "Expected instrument with ID 2, but got None"
        )

        assert instrument.symbol == "RELIANCE"
        assert instrument.exchange == "NSE"

        print("PASS: Existing instrument retrieved by ID")
        print(
            f"Instrument: {instrument.symbol} "
            f"({instrument.exchange})"
        )

        # Test 2: Non-existing instrument
        missing_instrument = repository.get_by_id(999999)

        assert missing_instrument is None, (
            "Expected None for non-existing instrument"
        )

        print("PASS: Non-existing instrument returns None")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
