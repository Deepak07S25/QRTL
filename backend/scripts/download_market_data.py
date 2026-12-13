import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("EODHD_API_KEY")
if not API_KEY:
    raise ValueError("EODHD_API_KEY not found in .env")

BASE_URL = "https://eodhd.com/api/eod"

symbol ="RELIANCE.NSE"
params = {
    "api_token": API_KEY,
    "fmt": "json",
    "from": "2025-01-01",
    "to": "2026-12-06"
}

response = requests.get(
    f"{BASE_URL}/{symbol}",
    params=params,
    timeout=30
)

response.raise_for_status()

data = response.json()

print(f"Records received: {len(data)}")

if data:
    print("First record:")
    print(data[0])

    print("Last record:")
    print(data[-1])
else:
    print("No market data returned.")
