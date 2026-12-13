
import pandas as pd

from app.core.exceptions import DataValidationError
from app.services.market_data_validator import validate_market_data


# Create valid OHLCV data with a timezone-aware DatetimeIndex.
valid_data = pd.DataFrame(
    {
        "open": [100],
        "high": [110],
        "low": [95],
        "close": [105],
        "volume": [1000],
    },
    index=pd.DatetimeIndex(
        ["2025-01-01"],
        tz="Asia/Kolkata",
        name="timestamp",
    ),
)


# Test 1: Valid dataset.
validate_market_data(valid_data)
print("PASS: Required columns accepted")


# Test 2: Missing volume.
invalid_data = valid_data.drop(columns=["volume"])

try:
    validate_market_data(invalid_data)
    raise AssertionError("Missing column was accepted")

except DataValidationError as error:
    print("PASS: Missing column rejected:", error)


print("\nRequired-column tests completed.")
