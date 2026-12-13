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