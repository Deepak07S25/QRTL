
import yfinance as yf
import pandas as pd

symbol = "TCS.BO"

df = yf.Ticker(symbol).history(
    start="2025-01-01",
    end="2026-01-01",
    interval="1d",
    auto_adjust=False,
    actions=False,
)

if df.empty:
    raise RuntimeError(f"No data available for {symbol}")

required = ["Open", "High", "Low", "Close", "Volume"]

print("Symbol:", symbol)
print("Records:", len(df))
print("First date:", df.index.min())
print("Last date:", df.index.max())

print("\nMissing values:")
print(df[required].isna().sum())

prices = df[["Open", "High", "Low", "Close"]]

invalid_prices = (
    prices.isna().any(axis=1)
    | (prices <= 0).any(axis=1)
    | (df["High"] < df["Low"])
    | (df["High"] < prices[["Open", "Close"]].max(axis=1))
    | (df["Low"] > prices[["Open", "Close"]].min(axis=1))
)

invalid_volume = (
    df["Volume"].isna()
    | (df["Volume"] < 0)
)

print("\nInvalid price rows:", invalid_prices.sum())
print("Invalid volume rows:", invalid_volume.sum())
print("Chronologically sorted:", df.index.is_monotonic_increasing)
print("Duplicate timestamps:", df.index.duplicated().sum())

print("\nSample data:")
print(df.head(3))
