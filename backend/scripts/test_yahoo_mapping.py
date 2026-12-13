
from app.core.market_data import Exchange, InstrumentKey
from app.services.yahoo_provider import YahooFinanceProvider

provider = YahooFinanceProvider()

nse_instrument = InstrumentKey(
    symbol="RELIANCE",
    exchange=Exchange.NSE,
)

bse_instrument = InstrumentKey(
    symbol="RELIANCE",
    exchange=Exchange.BSE,
)

assert provider._to_yahoo_ticker(nse_instrument) == "RELIANCE.NS"
assert provider._to_yahoo_ticker(bse_instrument) == "RELIANCE.BO"

print("PASS: NSE ticker mapping")
print("PASS: BSE ticker mapping")
