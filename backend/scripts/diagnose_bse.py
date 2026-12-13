
import yfinance as yf
import pandas as pd

SYMBOL = "RELIANCE.BO"

print("yfinance version:", yf.__version__)

ticker = yf.Ticker(SYMBOL)

# Experiment 1: Request maximum available history
print("\nTEST 1: Maximum historical data")

try:
    df = ticker.history(
        period="max",
        interval="1d",
        auto_adjust=False,
        actions=False,
    )

    if df.empty:
        print("No historical records returned.")
    else:
        print("Total records:", len(df))
        print("First available date:", df.index.min())
        print("Last available date:", df.index.max())

        # Check whether 2025 data exists
        historical_2025 = df.loc[
            (df.index >= "2025-01-01")
            & (df.index < "2026-01-01")
        ]

        print("\n2025 records:", len(historical_2025))

        print("\nFirst 5 records:")
        print(df.head())

        print("\nLast 5 records:")
        print(df.tail())

except Exception as error:
    print("Maximum history request failed:")
    print(type(error).__name__, str(error))


# Experiment 2: Request a two-year period
print("\nTEST 2: Two-year historical data")

try:
    df = ticker.history(
        period="2y",
        interval="1d",
        auto_adjust=False,
        actions=False,
    )

    print("Records:", len(df))

    if not df.empty:
        print("First date:", df.index.min())
        print("Last date:", df.index.max())

except Exception as error:
    print("Two-year request failed:")
    print(type(error).__name__, str(error))
