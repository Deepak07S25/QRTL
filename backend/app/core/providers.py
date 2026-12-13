from typing import Protocol
import pandas as pd

from app.core.market_data import HistoricalDataRequest


class MarketDataProvider(Protocol):
    """
    Common interface for all market data providers.
    """

    def fetch_historical_data(
        self,
        request: HistoricalDataRequest,
    ) -> pd.DataFrame:
        """
        Fetch raw provider-specific historical market data.

        Normalization and validation are handled
        by the MarketDataService.
        """
        ...