
from dataclasses import dataclass
from datetime import date
from enum import Enum


# --------------------------------------------------
# 1. Exchange definitions
# --------------------------------------------------

class Exchange(str, Enum):
    NSE = "NSE"
    BSE = "BSE"


# --------------------------------------------------
# 2. Instrument definitions
# --------------------------------------------------

class InstrumentType(str, Enum):
    EQUITY = "EQUITY"


@dataclass(frozen=True)
class InstrumentKey:
    """
    Provider-independent identity of a financial instrument.

    Example:
        InstrumentKey(
            symbol="RELIANCE",
            exchange=Exchange.NSE
        )
    """

    symbol: str
    exchange: Exchange
    instrument_type: InstrumentType = InstrumentType.EQUITY

    def __post_init__(self):
        normalized_symbol = self.symbol.strip().upper()

        if not normalized_symbol:
            raise ValueError("Instrument symbol cannot be empty")

        object.__setattr__(self, "symbol", normalized_symbol)


# --------------------------------------------------
# 3. Candle interval definitions
# --------------------------------------------------

class CandleInterval(str, Enum):
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    FIFTEEN_MINUTES = "15m"
    ONE_HOUR = "1h"
    ONE_DAY = "1d"
    DAILY = "1d"


# --------------------------------------------------
# 4. Historical data request
# --------------------------------------------------

@dataclass(frozen=True)
class HistoricalDataRequest:
    """
    Standard request for historical market data.

    The request does not contain provider-specific symbols.
    """

    instrument: InstrumentKey
    start_date: date
    end_date: date
    interval: CandleInterval = CandleInterval.ONE_DAY

    def __post_init__(self):
        if self.start_date >= self.end_date:
            raise ValueError(
                "start_date must be earlier than end_date"
            )


# --------------------------------------------------
# 5. Canonical OHLCV DataFrame contract
# --------------------------------------------------

CANDLE_REQUIRED_COLUMNS = (
    "open",
    "high",
    "low",
    "close",
    "volume",
)

CANDLE_OPTIONAL_COLUMNS = (
    "adjusted_close",
)

CANDLE_INDEX_NAME = "timestamp"
