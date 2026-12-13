
import pandas as pd

from app.core.market_data import Exchange
from app.services.market_data_normalizer import normalize_market_data
from app.core.exceptions import DataNormalizationError

# Test 1: Empty DataFrame
empty_data = pd.DataFrame()

try:
    normalize_market_data(empty_data, Exchange.NSE)
    raise AssertionError("Empty DataFrame was accepted")
except DataNormalizationError as error:
    print("PASS: Empty DataFrame rejected:", error)


# Test 2: Invalid timestamp
invalid_data = pd.DataFrame(
    {
        "Open": [100.0],
        "High": [110.0],
        "Low": [95.0],
        "Close": [105.0],
        "Volume": [1000],
    },
    index=["invalid-date"],
)

try:
    normalize_market_data(invalid_data, Exchange.NSE)
    raise AssertionError("Invalid timestamp was accepted")
except DataNormalizationError as error:
    print("PASS: Invalid timestamp rejected:", error)


print("\nAll invalid-input tests completed.")
