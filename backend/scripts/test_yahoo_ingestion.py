
from datetime import date

from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)
from app.core.database import SessionLocal
from app.services.yahoo_provider import YahooFinanceProvider
from app.services.market_data_service import MarketDataService


# 1. Define the historical data request.
request = HistoricalDataRequest(
    instrument=InstrumentKey(
        symbol="RELIANCE",
        exchange=Exchange.NSE,
    ),
    start_date=date(2025, 1, 1),
    end_date=date(2026, 1, 1),
)

# 2. Initialize Yahoo Finance provider.
provider = YahooFinanceProvider()

# 3. Create database session.
db = SessionLocal()

try:
    # 4. Initialize ingestion service.
    service = MarketDataService(provider, db)

    # 5. Fetch, normalize, validate and persist market data.
    result = service.get_historical_data(request)

    # 6. Display results.
    print("\nPASS: Yahoo Finance ingestion successful")

    print("\nDataset shape:", result.shape)
    print("\nColumns:", result.columns.tolist())
    print("\nTimestamp timezone:", result.index.tz)
    print("\nFirst 5 candles:")
    print(result.head())

    print("\nLast 5 candles:")
    print(result.tail())

    print("\nMissing values:")
    print(result.isna().sum())

    print("\nDuplicate timestamps:", result.index.has_duplicates)
    print("Chronological order:", result.index.is_monotonic_increasing)

finally:
    db.close()
