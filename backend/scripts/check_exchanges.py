import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("EODHD_API_KEY")
URL = "https://eodhd.com/api/exchanges-list/"

response = requests.get(
    URL,
    params={"api_token": API_KEY, "fmt": "json"},
    timeout=30
)

response.raise_for_status()
exchanges = response.json()

for exchange in exchanges:
    print(
        exchange.get("Code"),
        "|",
        exchange.get("Name"),
        "|",
        exchange.get("Country")
    )