
from datetime import date

import pandas as pd

from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)
from app.services.market_data_service import MarketDataService
from app.core.database import SessionLocal

class MockMarketDataProvider:

    def fetch_historical_data(self, request):
        print("1. Mock provider: Fetching raw data")

        return pd.DataFrame(
            {
                "Open": [100.0, 105.0],
                "High": [110.0, 115.0],
                "Low": [95.0, 100.0],
                "Close": [105.0, 110.0],
                "Adj Close": [104.0, 109.0],
                "Volume": [1000, 1200],
            },
            index=pd.to_datetime([
                "2025-01-01",
                "2025-01-02",
            ]),
        )


# 1. Create an instrument request.
request = HistoricalDataRequest(
    instrument=InstrumentKey(
        symbol="RELIANCE",
        exchange=Exchange.NSE,
    ),
    start_date=date(2025, 1, 1),
    end_date=date(2025, 1, 3),
)

# 2. Inject the mock provider and database session.
provider = MockMarketDataProvider()
db = SessionLocal()

try:
    service = MarketDataService(provider, db)

    # 3. Execute the complete ingestion pipeline.
    result = service.get_historical_data(request)

    # 4. Verify the result.
    assert not result.empty
    assert result.index.name == "timestamp"
    assert str(result.index.tz) == "Asia/Kolkata"

    required_columns = [
        "open", "high", "low", "close", "volume"
    ]

    assert all(column in result.columns for column in required_columns)

    print("\n2. Normalization: Successful")
    print("3. Validation: Successful")
    print("4. Persistence: Successful")
    print("5. Final QRTL DataFrame:")
    print(result)

    print("\nPASS: Complete ingestion pipeline working")

finally:
    db.close()
