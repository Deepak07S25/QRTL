
import yfinance as yf
import pandas as pd


# 1. Configuration
SYMBOLS = [
    "RELIANCE.NS",
    "RELIANCE.BO",
]

START_DATE = "2025-01-01"
END_DATE = "2026-01-01"
INTERVAL = "1d"


def validate_data(symbol: str, df: pd.DataFrame):
    """Perform basic OHLCV data-quality checks."""

    required_columns = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
    ]

    print("\n--- DATA VALIDATION ---")

    # Check required columns
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    print("Required columns: PASS")

    # Check missing values
    missing_values = df[required_columns].isna().sum()

    print("\nMissing values:")
    print(missing_values)

    # Check invalid prices
    prices = df[["Open", "High", "Low", "Close"]]

    invalid_prices = (
        (prices <= 0).any(axis=1)
        | (df["High"] < df["Low"])
        | (df["High"] < df[["Open", "Close"]].max(axis=1))
        | (df["Low"] > df[["Open", "Close"]].min(axis=1))
    )

    print("\nInvalid price rows:", invalid_prices.sum())

    # Check volume
    invalid_volume = df["Volume"].isna() | (df["Volume"] < 0)

    print("Invalid volume rows:", invalid_volume.sum())

    # Check timestamp ordering
    print("Chronologically sorted:", df.index.is_monotonic_increasing)

    # Check duplicate timestamps
    print("Duplicate timestamps:", df.index.duplicated().sum())


def fetch_historical_data(symbol: str):
    """Download historical market data for one instrument."""

    print("\n" + "=" * 60)
    print(f"Fetching data for: {symbol}")
    print("=" * 60)

    try:
        ticker = yf.Ticker(symbol)

        df = ticker.history(
            start=START_DATE,
            end=END_DATE,
            interval=INTERVAL,
            auto_adjust=False,
            actions=False,
        )

        if df.empty:
            print("ERROR: No historical data returned.")
            return

        print("\nData retrieval: SUCCESS")
        print("Total records:", len(df))

        print("\nColumns:")
        print(df.columns.tolist())

        print("\nFirst 5 candles:")
        print(df.head())

        print("\nLast 5 candles:")
        print(df.tail())

        validate_data(symbol, df)

    except Exception as error:
        print(f"ERROR fetching {symbol}: {error}")


def main():
    for symbol in SYMBOLS:
        fetch_historical_data(symbol)


if __name__ == "__main__":
    main()
