
import pandas as pd

from unittest.mock import patch

from app.core.exceptions import ProviderError
from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
)
from app.services.yahoo_provider import YahooFinanceProvider


provider = YahooFinanceProvider()

request = HistoricalDataRequest(
    instrument=InstrumentKey(
        symbol="RELIANCE",
        exchange=Exchange.NSE,
    ),
    start_date=pd.Timestamp("2025-01-01").date(),
    end_date=pd.Timestamp("2025-02-01").date(),
)


# Test 1: Yahoo returns an empty DataFrame.
with patch(
    "app.services.yahoo_provider.yf.download",
    return_value=pd.DataFrame(),
):
    try:
        provider.fetch_historical_data(request)
        raise AssertionError("Empty response was accepted")

    except ProviderError as error:
        assert "No historical data returned" in str(error)
        print("PASS: Empty provider response rejected")


# Test 2: Yahoo raises a network/API exception.
with patch(
    "app.services.yahoo_provider.yf.download",
    side_effect=ConnectionError("Simulated network failure"),
):
    try:
        provider.fetch_historical_data(request)
        raise AssertionError("Provider failure was not handled")

    except ProviderError as error:
        assert "Simulated network failure" in str(error)
        assert isinstance(error.__cause__, ConnectionError)
        print("PASS: Provider exception wrapped correctly")


print("\nAll Yahoo provider error tests completed.")
