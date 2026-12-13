
import yfinance as yf

SYMBOLS = [
    "RELIANCE.BO",
    "TCS.BO",
    "INFY.BO",
]

START_DATE = "2025-01-01"
END_DATE = "2026-01-01"

# Test A: Individual ticker history
print("\n========== INDIVIDUAL HISTORY ==========")

for symbol in SYMBOLS:
    try:
        df = yf.Ticker(symbol).history(
            start=START_DATE,
            end=END_DATE,
            interval="1d",
            auto_adjust=False,
            actions=False,
        )

        print(f"\n{symbol}")
        print("Records:", len(df))

        if not df.empty:
            print("First date:", df.index.min())
            print("Last date:", df.index.max())

    except Exception as error:
        print(f"{symbol} failed:", error)


# Test B: Yahoo Finance download API
print("\n========== DOWNLOAD API ==========")

try:
    df = yf.download(
        ["RELIANCE.BO", "RELIANCE.NS"],
        start=START_DATE,
        end=END_DATE,
        interval="1d",
        auto_adjust=False,
        actions=False,
        progress=False,
    )

    print("Returned columns:")
    print(df.columns)

    print("\nDownload result:")
    print(df.tail())

except Exception as error:
    print("Download failed:", error)
