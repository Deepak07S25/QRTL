
import pandas as pd

from app.core.market_data import (
    Exchange,
    CANDLE_REQUIRED_COLUMNS,
    CANDLE_OPTIONAL_COLUMNS,
    CANDLE_INDEX_NAME,
)
from app.core.exceptions import DataNormalizationError



EXCHANGE_TIMEZONES = {
    Exchange.NSE: "Asia/Kolkata",
    Exchange.BSE: "Asia/Kolkata",
}


def _normalize_market_data(
    data: pd.DataFrame,
    exchange: Exchange,
) -> pd.DataFrame:
    """
    Convert provider-specific market data into
    QRTL's canonical DataFrame format.
    """

    if data.empty:
        raise ValueError("Cannot normalize empty market data")

    normalized = data.copy()

    # 1. Handle MultiIndex columns returned by some providers.
    if isinstance(normalized.columns, pd.MultiIndex):
        price_fields = {
            "open", "high", "low", "close",
            "adj close", "adjusted close", "volume"
        }

        for level in range(normalized.columns.nlevels):
            values = {
                str(value).strip().lower()
                for value in normalized.columns.get_level_values(level)
            }

            if price_fields.intersection(values):
                normalized.columns = (
                    normalized.columns.get_level_values(level)
                )
                break
        else:
            raise ValueError(
                "Could not identify price columns in MultiIndex"
            )

    # 2. Standardize column names.
    column_mapping = {
        "open": "open",
        "high": "high",
        "low": "low",
        "close": "close",
        "adj close": "adjusted_close",
        "adj_close": "adjusted_close",
        "adjusted close": "adjusted_close",
        "volume": "volume",
    }

    normalized.columns = [
        column_mapping.get(
            str(column).strip().lower(),
            str(column).strip().lower().replace(" ", "_")
        )
        for column in normalized.columns
    ]
    if normalized.columns.duplicated().any():
        duplicates = normalized.columns[
            normalized.columns.duplicated()
        ].tolist()

        raise ValueError(
            f"Duplicate columns after normalization: {duplicates}"
        )
    
    
    # 3. Ensure timestamp index is a DatetimeIndex.
    normalized.index = pd.to_datetime(normalized.index)

    if normalized.index.hasnans:
        raise ValueError("Timestamp index contains invalid values")

    # 4. Apply exchange timezone.
    timezone = EXCHANGE_TIMEZONES[exchange]

    if normalized.index.tz is None:
        normalized.index = normalized.index.tz_localize(timezone)
    else:
        normalized.index = normalized.index.tz_convert(timezone)

    normalized.index.name = CANDLE_INDEX_NAME

    # 5. Keep canonical columns in a predictable order.
    expected_columns = (
        list(CANDLE_REQUIRED_COLUMNS)
        + list(CANDLE_OPTIONAL_COLUMNS)
    )

    available_columns = [
        column for column in expected_columns
        if column in normalized.columns
    ]

    normalized = normalized[available_columns]

    # 6. Sort candles chronologically.
    normalized = normalized.sort_index()

    return normalized

def normalize_market_data(
    data: pd.DataFrame,
    exchange: Exchange,
) -> pd.DataFrame:
    """
    Normalize provider data and standardize exceptions.
    """

    try:
        return _normalize_market_data(data, exchange)

    except DataNormalizationError:
        raise

    except Exception as error:
        raise DataNormalizationError(
            f"Market data normalization failed: {error}"
        ) from error
