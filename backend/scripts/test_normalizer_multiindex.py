
import pandas as pd

from app.core.market_data import Exchange
from app.services.market_data_normalizer import normalize_market_data


# Simulate yfinance MultiIndex response.
columns = pd.MultiIndex.from_tuples(
    [
        ("Open", "RELIANCE.NS"),
        ("High", "RELIANCE.NS"),
        ("Low", "RELIANCE.NS"),
        ("Close", "RELIANCE.NS"),
        ("Volume", "RELIANCE.NS"),
    ]
)

raw_data = pd.DataFrame(
    [
        [100.0, 110.0, 95.0, 105.0, 1000],
        [105.0, 115.0, 100.0, 110.0, 1500],
    ],
    columns=columns,
    index=pd.to_datetime([
        "2025-01-01",
        "2025-01-02",
    ]),
)

normalized = normalize_market_data(
    raw_data,
    Exchange.NSE,
)

print("\nNormalized MultiIndex data:")
print(normalized)

print("\nColumns:")
print(normalized.columns.tolist())

assert not isinstance(normalized.columns, pd.MultiIndex)

assert normalized.columns.tolist() == [
    "open",
    "high",
    "low",
    "close",
    "volume",
]

assert len(normalized) == 2

assert normalized.iloc[0]["close"] == 105.0

print("\nPASS: MultiIndex normalization successful")
