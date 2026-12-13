
import pandas as pd

from app.core.market_data import Exchange
from app.services.market_data_normalizer import normalize_market_data


raw_data = pd.DataFrame(
    {
        "Open": [100.0],
        "High": [110.0],
        "Low": [95.0],
        "Close": [105.0],
        "Volume": [1000],
    },
    index=pd.DatetimeIndex(
        ["2025-01-01 09:15:00"],
        tz="UTC",
    ),
)

normalized = normalize_market_data(
    raw_data,
    Exchange.NSE,
)

print("\nNormalized timestamp:")
print(normalized.index[0])

print("\nTimezone:")
print(normalized.index.tz)

assert str(normalized.index.tz) == "Asia/Kolkata"

expected_timestamp = pd.Timestamp(
    "2025-01-01 14:45:00",
    tz="Asia/Kolkata",
)

assert normalized.index[0] == expected_timestamp

print("\nPASS: Timezone conversion successful")
