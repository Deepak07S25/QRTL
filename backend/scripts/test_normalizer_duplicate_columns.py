import pandas as pd

from app.core.market_data import Exchange
from app.services.market_data_normalizer import normalize_market_data
from app.core.exceptions import DataNormalizationError

# Two columns that normalize to the same name.
data = pd.DataFrame(
    [
        [100, 110, 95, 105, 1000, 104],
    ],
    columns=[
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "Adj Close",
    ],
)

# Introduce a duplicate canonical column name.
data["adjusted_close"] = [103]

try:
    normalize_market_data(data, Exchange.NSE)
    raise AssertionError("Duplicate columns were accepted")

except DataNormalizationError as error:
    print("PASS: Duplicate columns rejected:", error)


print("\nDuplicate-column test completed.")