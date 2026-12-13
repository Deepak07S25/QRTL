
import pandas as pd

from app.services.market_data_validator import validate_market_data
from app.core.exceptions import DataValidationError


def valid_dataset():
    index = pd.date_range(
        start="2025-01-01",
        periods=2,
        freq="D",
        tz="Asia/Kolkata",
        name="timestamp",
    )

    return pd.DataFrame(
        {
            "open": [100.0, 105.0],
            "high": [110.0, 115.0],
            "low": [95.0, 100.0],
            "close": [105.0, 110.0],
            "volume": [1000, 1200],
            "adjusted_close": [104.0, 109.0],
        },
        index=index,
    )


def expect_failure(data, expected_message):
    try:
        validate_market_data(data)
        raise AssertionError("Invalid data was accepted")

    except DataValidationError as error:
        assert expected_message in str(error)


# Test 1: Valid dataset
validate_market_data(valid_dataset())
print("PASS: Valid dataset accepted")


# Test 2: Missing column
data = valid_dataset().drop(columns=["volume"])
expect_failure(data, "Missing required columns")


# Test 3: Non-numeric value
data = valid_dataset()
data["close"] = ["invalid", 110.0]
expect_failure(data, "must contain numeric values")


# Test 4: Missing value
data = valid_dataset()
data.loc[data.index[0], "close"] = float("nan")
expect_failure(data, "contains missing values")


# Test 5: Infinite value
data = valid_dataset()
data.loc[data.index[0], "close"] = float("inf")
expect_failure(data, "contains infinite values")


# Test 6: Zero price
data = valid_dataset()
data.loc[data.index[0], "close"] = 0
expect_failure(data, "must contain positive prices")


# Test 7: Negative volume
data = valid_dataset()
data.loc[data.index[0], "volume"] = -100
expect_failure(data, "Volume cannot be negative")


# Test 8: Invalid high price
data = valid_dataset()
data.loc[data.index[0], "high"] = 103
expect_failure(data, "High must be greater than")


# Test 9: Invalid low price
data = valid_dataset()
data.loc[data.index[0], "low"] = 106
expect_failure(data, "Low must be less than")


# Test 10: Zero volume is valid
data = valid_dataset()
data.loc[data.index[0], "volume"] = 0
validate_market_data(data)
print("PASS: Zero volume accepted")


# Test 11: Timezone-naive timestamps
data = valid_dataset()
data.index = data.index.tz_localize(None)
expect_failure(data, "timezone-aware")


# Test 12: Unsorted timestamps
data = valid_dataset().iloc[::-1]
expect_failure(data, "sorted ascending")


# Test 13: Duplicate timestamps
data = valid_dataset()
data.index = pd.DatetimeIndex(
    [data.index[0], data.index[0]],
    name="timestamp",
)
expect_failure(data, "Duplicate timestamps")


# Test 14: Invalid timestamp
data = valid_dataset()
data.index = pd.DatetimeIndex(
    [data.index[0], pd.NaT],
    name="timestamp",
)
expect_failure(data, "invalid values")


print("\nAll market-data validator tests completed.")
