
import pandas as pd

from app.core.exceptions import DataValidationError
from app.services.market_data_validator import validate_market_data


# Create valid data with a timezone-aware DatetimeIndex.
valid_data = pd.DataFrame(
    {
        "open": [100.0],
        "high": [110.0],
        "low": [95.0],
        "close": [105.0],
        "volume": [1000],
    },
    index=pd.DatetimeIndex(
        ["2025-01-01"],
        tz="Asia/Kolkata",
        name="timestamp",
    ),
)


# Test 1: Valid numeric data.
validate_market_data(valid_data)
print("PASS: Numeric data accepted")


# Test 2: Non-numeric price.
invalid_data = valid_data.copy()
invalid_data["close"] = ["not-a-price"]

try:
    validate_market_data(invalid_data)
    raise AssertionError("Non-numeric price was accepted")

except DataValidationError as error:
    print("PASS: Non-numeric price rejected:", error)


# Test 3: Non-numeric volume.
invalid_volume = valid_data.copy()
invalid_volume["volume"] = ["unknown"]

try:
    validate_market_data(invalid_volume)
    raise AssertionError("Non-numeric volume was accepted")

except DataValidationError as error:
    print("PASS: Non-numeric volume rejected:", error)


print("\nNumeric-type tests completed.")
