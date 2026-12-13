
import pandas as pd

from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)
from app.core.providers import MarketDataProvider


class MockMarketDataProvider:
    def fetch_historical_data(
        self,
        request: HistoricalDataRequest,
    ) -> pd.DataFrame:

        print(f"Fetching data for: {request.instrument.symbol}")

        return pd.DataFrame({
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        })


instrument = InstrumentKey(
    symbol="RELIANCE",
    exchange=Exchange.NSE,
)

request = HistoricalDataRequest(
    instrument=instrument,
    start_date=pd.Timestamp("2025-01-01").date(),
    end_date=pd.Timestamp("2025-02-01").date(),
)

provider: MarketDataProvider = MockMarketDataProvider()

data = provider.fetch_historical_data(request)

assert isinstance(data, pd.DataFrame)
assert list(data.columns) == [
    "open", "high", "low", "close", "volume"
]

print("PASS: Provider satisfies the contract")
print(data)
