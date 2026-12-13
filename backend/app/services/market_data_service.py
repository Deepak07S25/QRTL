
import pandas as pd
from sqlalchemy.orm import Session

from app.core.market_data import HistoricalDataRequest
from app.core.providers import MarketDataProvider
from app.repositories.instrument_repository import InstrumentRepository
from app.repositories.candle_repository import CandleRepository
from app.services.market_data_normalizer import normalize_market_data
from app.services.market_data_validator import validate_market_data


class MarketDataService:
    """
    Coordinates fetching, normalization, validation,
    and persistence of historical market data.
    """

    def __init__(
        self,
        provider: MarketDataProvider,
        db: Session,
    ):
        self.provider = provider
        self.db = db

        self.instrument_repository = InstrumentRepository(db)
        self.candle_repository = CandleRepository(db)

    def get_historical_data(
        self,
        request: HistoricalDataRequest,
    ) -> pd.DataFrame:

        # 1. Fetch raw data from the provider.
        raw_data = self.provider.fetch_historical_data(request)

        # 2. Normalize provider-specific data.
        normalized_data = normalize_market_data(
            raw_data,
            request.instrument.exchange,
        )

        # 3. Validate normalized data.
        validate_market_data(normalized_data)

        try:
            # 4. Find or register the instrument.
            instrument = self.instrument_repository.get_or_create(
                request.instrument
            )

            # 5. Save historical candles.
            self.candle_repository.upsert_many(
                instrument_id=instrument.id,
                interval=request.interval.value,
                candles=normalized_data,
            )

            # 6. Commit the transaction.
            self.db.commit()

        except Exception:
            # Roll back database changes if persistence fails.
            self.db.rollback()
            raise

        # 7. Return validated data.
        return normalized_data
