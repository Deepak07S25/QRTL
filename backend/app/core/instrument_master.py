from dataclasses import dataclass
from typing import Protocol

from app.core.market_data import InstrumentKey


@dataclass(frozen=True)
class NormalizedInstrument:
    """
    Common normalized representation of an exchange-listed instrument.
    """

    key: InstrumentKey
    name: str | None = None
    isin: str | None = None
    exchange_instrument_id: str | None = None

    # NSE source fields
    nse_security_series: str | None = None
    nse_market_status_code: str | None = None
    nse_deletion_flag: str | None = None

    # BSE source fields
    bse_settlement_group: str | None = None
    bse_security_type_flag: str | None = None
    bse_instrument_type_code: str | None = None
    bse_status_code: str | None = None


class InstrumentMasterProvider(Protocol):
    """
    Contract for exchange instrument master data providers.
    """

    def fetch_instruments(self) -> list[NormalizedInstrument]:
        ...