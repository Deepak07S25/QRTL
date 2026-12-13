
import pandas as pd

from app.core.market_data import Exchange
from app.services.market_data_normalizer import normalize_market_data


# Simulate Yahoo Finance response.
raw_data = pd.DataFrame(
    {
        "Open": [100.0, 110.0],
        "High": [115.0, 120.0],
        "Low": [95.0, 105.0],
        "Close": [110.0, 115.0],
        "Adj Close": [108.0, 113.0],
        "Volume": [1000, 2000],
    },
    index=pd.to_datetime([
        "2025-01-02",
        "2025-01-01",
    ]),
)

normalized = normalize_market_data(
    raw_data,
    Exchange.NSE,
)

print("\nNormalized data:")
print(normalized)

print("\nColumns:")
print(normalized.columns.tolist())

print("\nTimezone:")
print(normalized.index.tz)

# Assertions
assert normalized.index.name == "timestamp"

assert normalized.index.tz is not None

assert str(normalized.index.tz) == "Asia/Kolkata"

assert normalized.index.is_monotonic_increasing

assert normalized.columns.tolist() == [
    "open",
    "high",
    "low",
    "close",
    "volume",
    "adjusted_close",
]

assert normalized.iloc[0]["close"] == 115.0

print("\nPASS: Market data normalization successful")
