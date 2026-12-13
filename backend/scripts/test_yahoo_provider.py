
from datetime import date

from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
    CandleInterval,
)
from app.services.yahoo_provider import YahooFinanceProvider


request = HistoricalDataRequest(
    instrument=InstrumentKey(
        symbol="RELIANCE",
        exchange=Exchange.NSE,
    ),
    start_date=date(2025, 1, 1),
    end_date=date(2026, 1, 1),
    interval=CandleInterval.ONE_DAY,
)

provider = YahooFinanceProvider()

data = provider.fetch_historical_data(request)

print("\nFirst five records:")
print(data.head())

print("\nColumns:")
print(data.columns.tolist())

print("\nTotal records:", len(data))
print("\nIndex name:", data.index.name)


# Verify raw provider response.
assert not data.empty
assert data.index.name == "Date"

required_columns = {
    "Open", "High", "Low", "Close", "Volume"
}

assert required_columns.issubset(data.columns)

print("\nPASS: Yahoo Finance adapter fetched raw historical data")
