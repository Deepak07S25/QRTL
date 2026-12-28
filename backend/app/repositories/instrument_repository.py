
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.market_data import InstrumentKey
from app.models.instrument import Instrument


class InstrumentRepository:
    """
    Handles database operations for financial instruments.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_key(
        self,
        instrument_key: InstrumentKey,
    ) -> Instrument | None:
        statement = select(Instrument).where(
            Instrument.symbol == instrument_key.symbol,
            Instrument.exchange == instrument_key.exchange.value,
            Instrument.instrument_type
            == instrument_key.instrument_type.value,
        )

        return self.db.scalar(statement)

    def get_by_id(
        self,
        instrument_id: int,
    ) -> Instrument | None:
        statement = select(Instrument).where(
            Instrument.id == instrument_id
        )

        return self.db.scalar(statement)

    def get_or_create(
        self,
        instrument_key: InstrumentKey,
    ) -> Instrument:
        instrument = self.get_by_key(instrument_key)

        if instrument is not None:
            return instrument

        instrument = Instrument(
            symbol=instrument_key.symbol,
            exchange=instrument_key.exchange.value,
            instrument_type=instrument_key.instrument_type.value,
        )

        self.db.add(instrument)
        self.db.flush()

        return instrument

    def update_metadata(
        self,
        instrument_id: int,
        name: str | None = None,
        isin: str | None = None,
    ) -> Instrument | None:
        instrument = self.get_by_id(instrument_id)

        if instrument is None:
            return None

        if name is not None:
            instrument.name = name

        if isin is not None:
            instrument.isin = isin

        self.db.flush()

        return instrument

    def update_status(
        self,
        instrument_id: int,
        status: str,
    ) -> Instrument | None:
        instrument = self.get_by_id(instrument_id)

        if instrument is None:
            return None

        normalized_status = status.strip().upper()

        if normalized_status not in ("ACTIVE", "INACTIVE"):
            raise ValueError(
                "Status must be either 'ACTIVE' or 'INACTIVE'"
            )

        instrument.status = normalized_status

        self.db.flush()

        return instrument
