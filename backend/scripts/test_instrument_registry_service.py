
from app.core.database import SessionLocal
from app.core.market_data import Exchange, InstrumentKey, InstrumentType
from app.repositories.instrument_repository import InstrumentRepository
from app.services.instrument_registry_service import (
    InstrumentRegistryService,
)


def main():
    db = SessionLocal()

    try:
        repository = InstrumentRepository(db)
        service = InstrumentRegistryService(repository)

        # Test 1: Register a new instrument
        new_key = InstrumentKey(
            symbol="QRTLTEST",
            exchange=Exchange.NSE,
            instrument_type=InstrumentType.EQUITY,
        )

        instrument = service.register_instrument(
            new_key,
            name=" QRTL Test Company ",
            isin=" in1234567890 ",
        )

        assert instrument.name == "QRTL Test Company"
        assert instrument.isin == "IN1234567890"

        print("PASS: New instrument registered with normalized metadata")

        # Test 2: Register the same instrument with updated metadata
        updated = service.register_instrument(
            new_key,
            name="QRTL Updated Company",
        )

        assert updated.id == instrument.id
        assert updated.name == "QRTL Updated Company"
        assert updated.isin == "IN1234567890"

        print("PASS: Existing instrument metadata updated without duplication")

        # Test 3: Existing status must be preserved
        repository.update_status(instrument.id, "INACTIVE")

        updated = service.register_instrument(
            new_key,
            name="QRTL Final Company",
        )

        assert updated.status == "INACTIVE"

        print("PASS: Registration preserves existing instrument status")

        # Test 4: Reject empty name
        try:
            service.register_instrument(new_key, name="   ")
            raise AssertionError("Empty name was accepted")
        except ValueError:
            print("PASS: Empty instrument name rejected")

        # Test 5: Reject invalid ISIN length
        try:
            service.register_instrument(new_key, isin="IN123")
            raise AssertionError("Invalid ISIN was accepted")
        except ValueError:
            print("PASS: Invalid ISIN length rejected")

        # Test 6: Reject ISIN with wrong country prefix
        try:
            service.register_instrument(new_key, isin="US1234567890")
            raise AssertionError("Invalid ISIN prefix was accepted")
        except ValueError:
            print("PASS: Invalid ISIN prefix rejected")

        # Test 7: Reject non-alphanumeric ISIN
        try:
            service.register_instrument(new_key, isin="IN12345678@0")
            raise AssertionError("Invalid ISIN characters were accepted")
        except ValueError:
            print("PASS: Invalid ISIN characters rejected")

        # Test 8: Missing instrument metadata update
        missing = service.update_metadata(
            999999,
            name="Unknown Company",
        )

        assert missing is None

        print("PASS: Missing instrument metadata update returns None")

        # Test 9: Status update through service
        service.update_status(instrument.id, "ACTIVE")

        assert repository.get_by_id(instrument.id).status == "ACTIVE"

        print("PASS: Status update delegated correctly")

        # Roll back all database changes
        db.rollback()

        print("PASS: All test changes rolled back")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
