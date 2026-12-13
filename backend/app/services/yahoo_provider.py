
import yfinance as yf
import pandas as pd

from app.core.exceptions import ProviderError
from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)


class YahooFinanceProvider:

    @staticmethod
    def _to_yahoo_ticker(instrument: InstrumentKey) -> str:
        if instrument.exchange == Exchange.NSE:
            return f"{instrument.symbol}.NS"

        if instrument.exchange == Exchange.BSE:
            return f"{instrument.symbol}.BO"

        raise ValueError(
            f"Unsupported exchange: {instrument.exchange}"
        )

    def fetch_historical_data(
        self,
        request: HistoricalDataRequest,
    ) -> pd.DataFrame:

        try:
            # 1. Convert QRTL instrument identity to Yahoo ticker.
            ticker = self._to_yahoo_ticker(request.instrument)

            # 2. Fetch historical data.
            data = yf.download(
                ticker,
                start=request.start_date.isoformat(),
                end=request.end_date.isoformat(),
                interval=request.interval.value,
                auto_adjust=False,
                progress=False,
                multi_level_index=False,
            )

            # 3. Reject empty responses.
            if data.empty:
                raise ProviderError(
                    f"No historical data returned for {ticker}"
                )

            return data

        except ProviderError:
            raise

        except Exception as error:
            raise ProviderError(
                f"Yahoo Finance data retrieval failed: {error}"
            ) from error
