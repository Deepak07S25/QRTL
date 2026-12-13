
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("EODHD_API_KEY")

url = "https://eodhd.com/api/exchange-symbol-list/NSE"

response = requests.get(
    url,
    params={
        "api_token": API_KEY,
        "fmt": "json"
    },
    timeout=30
)

print("Status:", response.status_code)

response.raise_for_status()

symbols = response.json()

print("Total NSE symbols:", len(symbols))

matches = [
    item for item in symbols
    if "RELIANCE" in item.get("Code", "").upper()
]

print("\nMatching symbols:")

for item in matches[:10]:
    print(item)
