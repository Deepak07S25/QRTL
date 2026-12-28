
import tempfile
from pathlib import Path

import pandas as pd

from app.core.exceptions import ProviderError
from app.core.market_data import Exchange, InstrumentType
from app.services.nse_instrument_master_provider import (
    NSEInstrumentMasterProvider,
)


REQUIRED_COLUMNS = [
    "FinInstrmId",
    "TckrSymb",
    "SctySrs",
    "FinInstrmNm",
    "ISIN",
    "DelFlg",
    "SctyStsNrmlMkt",
]


def create_gzip_file(data, file_path):
    data.to_csv(
        file_path,
        index=False,
        compression="gzip",
    )


with tempfile.TemporaryDirectory() as temp_dir:
    temp_path = Path(temp_dir)

    # Test 1: Missing file.
    missing_file = temp_path / "missing.csv.gz"

    try:
        NSEInstrumentMasterProvider(missing_file).fetch_instruments()
        raise AssertionError("Missing file was accepted")

    except ProviderError as error:
        assert "file not found" in str(error).lower()
        print("PASS: Missing NSE file rejected")

    # Test 2: Missing required columns.
    incomplete_data = pd.DataFrame({
        "TckrSymb": ["RELIANCE"],
        "SctySrs": ["EQ"],
    })

    incomplete_file = temp_path / "incomplete.csv.gz"
    create_gzip_file(incomplete_data, incomplete_file)

    try:
        NSEInstrumentMasterProvider(
            incomplete_file
        ).fetch_instruments()

        raise AssertionError("Incomplete file was accepted")

    except ProviderError as error:
        assert "missing required columns" in str(error).lower()
        print("PASS: Missing required columns rejected")

    # Test 3: Correct filtering and normalization.
    sample_data = pd.DataFrame([
        {
            "FinInstrmId": "2885",
            "TckrSymb": "RELIANCE",
            "SctySrs": "EQ",
            "FinInstrmNm": "RELIANCE INDUSTRIES LTD",
            "ISIN": "INE002A01018",
            "DelFlg": "N",
            "SctyStsNrmlMkt": "6",
        },
        {
            "FinInstrmId": "1001",
            "TckrSymb": "TESTBE",
            "SctySrs": "BE",
            "FinInstrmNm": "TEST BE SECURITY",
            "ISIN": "INE000A01001",
            "DelFlg": "N",
            "SctyStsNrmlMkt": "1",
        },
        {
            "FinInstrmId": "1002",
            "TckrSymb": "DELETED",
            "SctySrs": "EQ",
            "FinInstrmNm": "DELETED SECURITY",
            "ISIN": "INE000A01002",
            "DelFlg": "Y",
            "SctyStsNrmlMkt": "1",
        },
    ])

    valid_file = temp_path / "valid.csv.gz"
    create_gzip_file(sample_data, valid_file)

    instruments = NSEInstrumentMasterProvider(
        valid_file
    ).fetch_instruments()

    assert len(instruments) == 1

    reliance = instruments[0]

    assert reliance.key.symbol == "RELIANCE"
    assert reliance.key.exchange == Exchange.NSE
    assert reliance.key.instrument_type == InstrumentType.EQUITY
    assert reliance.isin == "INE002A01018"
    assert reliance.exchange_instrument_id == "2885"
    assert reliance.nse_security_series == "EQ"

    print("PASS: Equity filtering and normalization")

    # Test 4: Placeholder ISIN is preserved.
    placeholder_data = pd.DataFrame([{
        "FinInstrmId": "14747",
        "TckrSymb": "011NSETEST",
        "SctySrs": "EQ",
        "FinInstrmNm": "011NSETEST",
        "ISIN": "DUMMYSAN005",
        "DelFlg": "N",
        "SctyStsNrmlMkt": "6",
    }])

    placeholder_file = temp_path / "placeholder.csv.gz"
    create_gzip_file(placeholder_data, placeholder_file)

    placeholder_items = NSEInstrumentMasterProvider(
        placeholder_file
    ).fetch_instruments()

    assert len(placeholder_items) == 1
    assert placeholder_items[0].isin == "DUMMYSAN005"

    print("PASS: Placeholder ISIN preserved")

    # Test 5: Empty symbol rejected.
    empty_symbol_data = pd.DataFrame([{
        "FinInstrmId": "2001",
        "TckrSymb": "",
        "SctySrs": "EQ",
        "FinInstrmNm": "EMPTY SYMBOL",
        "ISIN": "INE000A01003",
        "DelFlg": "N",
        "SctyStsNrmlMkt": "1",
    }])

    empty_symbol_file = temp_path / "empty_symbol.csv.gz"
    create_gzip_file(empty_symbol_data, empty_symbol_file)

    try:
        NSEInstrumentMasterProvider(
            empty_symbol_file
        ).fetch_instruments()

        raise AssertionError("Empty symbol was accepted")

    except ProviderError as error:
        assert "empty symbol" in str(error).lower()
        print("PASS: Empty instrument symbol rejected")


print("\nAll NSE instrument master provider tests completed.")
