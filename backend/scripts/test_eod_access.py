
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("EODHD_API_KEY")

tests = [
    "AAPL.US",
    "RELIANCE.NSE",
]

for symbol in tests:
    url = f"https://eodhd.com/api/eod/{symbol}"

    response = requests.get(
        url,
        params={
            "api_token": API_KEY,
            "fmt": "json",
            "from": "2025-01-01",
            "to": "2025-12-31"
        },
        timeout=30
    )

    print(f"\nSymbol: {symbol}")
    print("Status:", response.status_code)
    print("Response:", response.text[:500])
