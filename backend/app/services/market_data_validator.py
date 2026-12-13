
import numpy as np
import pandas as pd

from app.core.market_data import (
    CANDLE_REQUIRED_COLUMNS,
    CANDLE_OPTIONAL_COLUMNS,
)
from app.core.exceptions import DataValidationError


def _validate_market_data(data: pd.DataFrame) -> None:
    """
    Validate normalized market data before downstream processing.
    """

    # 1. Check that data exists.
    if data.empty:
        raise ValueError("Market data cannot be empty")

    # 2. Check required columns.
    missing_columns = [
        column
        for column in CANDLE_REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # 3. Validate timestamp index.
    if not isinstance(data.index, pd.DatetimeIndex):
        raise ValueError("Index must be a DatetimeIndex")

    if data.index.hasnans:
        raise ValueError("Timestamp index contains invalid values")

    if data.index.tz is None:
        raise ValueError("Timestamps must be timezone-aware")

    if not data.index.is_monotonic_increasing:
        raise ValueError("Timestamps must be sorted ascending")

    if data.index.has_duplicates:
        raise ValueError("Duplicate timestamps found")

    # 4. Validate numeric types.
    columns_to_validate = list(CANDLE_REQUIRED_COLUMNS)

    for column in CANDLE_OPTIONAL_COLUMNS:
        if column in data.columns:
            columns_to_validate.append(column)

    for column in columns_to_validate:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(
                f"Column '{column}' must contain numeric values"
            )

    # 5. Reject missing and infinite values.
    for column in columns_to_validate:
        if data[column].isna().any():
            raise ValueError(
                f"Column '{column}' contains missing values"
            )

        if not np.isfinite(data[column].to_numpy(dtype=float)).all():
            raise ValueError(
                f"Column '{column}' contains infinite values"
            )

    # 6. Prices must be positive.
    price_columns = ["open", "high", "low", "close"]

    if "adjusted_close" in data.columns:
        price_columns.append("adjusted_close")

    for column in price_columns:
        if (data[column] <= 0).any():
            raise ValueError(
                f"Column '{column}' must contain positive prices"
            )

    # 7. Volume cannot be negative.
    if (data["volume"] < 0).any():
        raise ValueError("Volume cannot be negative")

    # 8. Validate OHLC relationships.
    if (data["high"] < data[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError(
            "High must be greater than or equal to Open, Close and Low"
        )

    if (data["low"] > data[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError(
            "Low must be less than or equal to Open, Close and High"
        )



def validate_market_data(data: pd.DataFrame) -> None:
    """
    Validate normalized market data and standardize exceptions.
    """

    try:
        _validate_market_data(data)

    except DataValidationError:
        raise

    except Exception as error:
        raise DataValidationError(
            f"Market data validation failed: {error}"
        ) from error
