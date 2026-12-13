
import pandas as pd
from app.core.database import SessionLocal

from app.core.exceptions import (
    ProviderError,
    DataNormalizationError,
    DataValidationError,
)
from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)
from app.services.market_data_service import MarketDataService


# Common historical-data request.
request = HistoricalDataRequest(
    instrument=InstrumentKey(
        symbol="RELIANCE",
        exchange=Exchange.NSE,
    ),
    start_date=pd.Timestamp("2025-01-01").date(),
    end_date=pd.Timestamp("2025-01-03").date(),
)


# Mock provider: returns controlled data or raises an exception.
class MockProvider:

    def __init__(self, data=None, error=None):
        self.data = data
        self.error = error

    def fetch_historical_data(self, request):
        if self.error:
            raise self.error

        return self.data


# Valid raw provider data.
valid_data = pd.DataFrame(
    {
        "Open": [100.0, 105.0],
        "High": [110.0, 115.0],
        "Low": [95.0, 100.0],
        "Close": [105.0, 110.0],
        "Volume": [1000, 1200],
    },
    index=pd.to_datetime([
        "2025-01-01",
        "2025-01-02",
    ]),
)
db = SessionLocal()

# Test 1: Provider failure.
service = MarketDataService(
    MockProvider(error=ProviderError("Simulated provider failure")),
    db,
)

try:
    service.get_historical_data(request)
    raise AssertionError("Provider failure was not propagated")

except ProviderError:
    print("PASS: Provider error propagated correctly")


# Test 2: Normalization failure.
service = MarketDataService(
    MockProvider(data=pd.DataFrame()),
    db,
)

try:
    service.get_historical_data(request)
    raise AssertionError("Invalid provider data was accepted")

except DataNormalizationError:
    print("PASS: Normalization error propagated correctly")


# Test 3: Validation failure.
invalid_data = valid_data.copy()

# High price is lower than the opening price.
invalid_data.loc[invalid_data.index[0], "High"] = 90.0

service = MarketDataService(
    MockProvider(data=invalid_data),
    db,
)

try:
    service.get_historical_data(request)
    raise AssertionError("Invalid OHLC data was accepted")

except DataValidationError:
    print("PASS: Validation error propagated correctly")


# Test 4: Successful ingestion.
service = MarketDataService(
    MockProvider(data=valid_data),
    db,
)

result = service.get_historical_data(request)

assert not result.empty
assert result.index.name == "timestamp"
assert result.index.tz is not None
assert list(result.columns[:5]) == [
    "open",
    "high",
    "low",
    "close",
    "volume",
]

print("PASS: Successful ingestion completed")


print("\nAll ingestion service error tests completed.")

db.close()
