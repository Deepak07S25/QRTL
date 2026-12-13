
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.database import SessionLocal
from app.core.market_data import Exchange, InstrumentKey
from app.repositories.instrument_repository import InstrumentRepository
from app.repositories.candle_repository import CandleRepository


db = SessionLocal()

try:
    # 1. Create or find a dedicated test instrument.
    instrument_repository = InstrumentRepository(db)

    instrument = instrument_repository.get_or_create(
        InstrumentKey(
            symbol="QRTLTEST",
            exchange=Exchange.NSE,
        )
    )

    # 2. Prepare known test candles.
    candles_data = pd.DataFrame(
        {
            "open": [100.0, 105.0],
            "high": [110.0, 115.0],
            "low": [95.0, 100.0],
            "close": [105.0, 110.0],
            "volume": [1000, 1500],
            "adjusted_close": [105.0, 110.0],
        },
        index=pd.DatetimeIndex(
            [
                "2030-01-01 09:15:00",
                "2030-01-02 09:15:00",
            ],
            tz="Asia/Kolkata",
            name="timestamp",
        ),
    )

    candle_repository = CandleRepository(db)

    # 3. Insert test candles.
    inserted_count = candle_repository.upsert_many(
        instrument_id=instrument.id,
        interval="1d",
        candles=candles_data,
    )

    assert inserted_count == 2
    print("PASS: Test candles inserted")

    # 4. Retrieve test candles.
    candles = candle_repository.get_by_instrument(
        instrument_id=instrument.id,
        interval="1d",
        start_time=datetime(
            2030, 1, 1,
            tzinfo=ZoneInfo("Asia/Kolkata"),
        ),
        end_time=datetime(
            2030, 1, 3,
            tzinfo=ZoneInfo("Asia/Kolkata"),
        ),
    )

    # 5. Verify retrieved records.
    assert len(candles) == 2, (
        f"Expected 2 candles, got {len(candles)}"
    )

    assert candles[0].close == 105
    assert candles[1].close == 110

    assert candles[0].timestamp < candles[1].timestamp

    print("Instrument:", instrument.symbol)
    print("Retrieved candles:", len(candles))

    for candle in candles:
        print(
            candle.timestamp,
            "Open:", candle.open,
            "Close:", candle.close,
            "Volume:", candle.volume,
        )

    print("\nPASS: Historical candle retrieval working")

finally:
    # Remove all changes made by this test.
    db.rollback()
    db.close()
