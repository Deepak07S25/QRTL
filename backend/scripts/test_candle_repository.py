
import pandas as pd

from app.core.database import SessionLocal
from app.repositories.instrument_repository import InstrumentRepository
from app.repositories.candle_repository import CandleRepository
from app.core.market_data import InstrumentKey, Exchange, CandleInterval


def main():
    db = SessionLocal()

    try:
        instrument_key = InstrumentKey(
            symbol="RELIANCE",
            exchange=Exchange.NSE,
        )

        instrument = InstrumentRepository(db).get_or_create(
            instrument_key
        )

        candles = pd.DataFrame(
            {
                "open": [1450.0, 1470.0],
                "high": [1480.0, 1490.0],
                "low": [1440.0, 1460.0],
                "close": [1470.0, 1485.0],
                "volume": [1250000, 1300000],
                "adjusted_close": [1470.0, 1485.0],
            },
            index=pd.to_datetime(
                [
                    "2026-12-10 09:15:00",
                    "2026-12-11 09:15:00",
                ],
            ).tz_localize("Asia/Kolkata"),
        )

        candles.index.name = "timestamp"

        repository = CandleRepository(db)

        count = repository.upsert_many(
            instrument_id=instrument.id,
            interval=CandleInterval.DAILY.value,
            candles=candles,
        )

        db.commit()

        print("Instrument:", instrument.symbol)
        print("Candles processed:", count)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
