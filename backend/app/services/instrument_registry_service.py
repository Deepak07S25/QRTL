
from app.core.market_data import InstrumentKey
from app.models.instrument import Instrument
from app.repositories.instrument_repository import InstrumentRepository


class InstrumentRegistryService:
    """
    Coordinates instrument registration and metadata management.
    """

    def __init__(self, repository: InstrumentRepository):
        self.repository = repository

    @staticmethod
    def _validate_name(name: str | None) -> str | None:
        if name is None:
            return None

        if not isinstance(name, str):
            raise ValueError("Instrument name must be a string")

        normalized_name = name.strip()

        if not normalized_name:
            raise ValueError("Instrument name cannot be empty")

        if len(normalized_name) > 255:
            raise ValueError(
                "Instrument name cannot exceed 255 characters"
            )

        return normalized_name

    @staticmethod
    def _validate_isin(isin: str | None) -> str | None:
        if isin is None:
            return None

        if not isinstance(isin, str):
            raise ValueError("ISIN must be a string")

        normalized_isin = isin.strip().upper()

        if len(normalized_isin) != 12:
            raise ValueError("ISIN must contain exactly 12 characters")

        if not normalized_isin.startswith("IN"):
            raise ValueError("ISIN must start with 'IN'")

        if not normalized_isin.isalnum():
            raise ValueError("ISIN must contain only letters and numbers")

        return normalized_isin

    def register_instrument(
        self,
        instrument_key: InstrumentKey,
        name: str | None = None,
        isin: str | None = None,
    ) -> Instrument:
        validated_name = self._validate_name(name)
        validated_isin = self._validate_isin(isin)

        instrument = self.repository.get_or_create(instrument_key)

        if validated_name is not None or validated_isin is not None:
            instrument = self.repository.update_metadata(
                instrument.id,
                name=validated_name,
                isin=validated_isin,
            )

        return instrument

    def update_metadata(
        self,
        instrument_id: int,
        name: str | None = None,
        isin: str | None = None,
    ) -> Instrument | None:
        validated_name = self._validate_name(name)
        validated_isin = self._validate_isin(isin)

        return self.repository.update_metadata(
            instrument_id,
            name=validated_name,
            isin=validated_isin,
        )

    def update_status(
        self,
        instrument_id: int,
        status: str,
    ) -> Instrument | None:
        return self.repository.update_status(
            instrument_id,
            status,
        )
