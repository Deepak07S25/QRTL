from datetime import date

from app.core.market_data import (
    Exchange,
    InstrumentKey,
    HistoricalDataRequest,
    CandleInterval,
)


# Test 1: Create instrument identity

instrument = InstrumentKey(
    symbol=" reliance ",
    exchange=Exchange.NSE,
)

assert instrument.symbol == "RELIANCE"
assert instrument.exchange == Exchange.NSE

print("PASS: Instrument identity")


# Test 2: Create historical request

request = HistoricalDataRequest(
    instrument=instrument,
    start_date=date(2025, 1, 1),
    end_date=date(2026, 1, 1),
    interval=CandleInterval.ONE_DAY,
)

assert request.instrument == instrument
assert request.interval == CandleInterval.ONE_DAY

print("PASS: Historical data request")


# Test 3: Reject invalid date range

try:
    HistoricalDataRequest(
        instrument=instrument,
        start_date=date(2026, 1, 1),
        end_date=date(2025, 1, 1),
    )

    raise AssertionError("Invalid date range was accepted")

except ValueError:
    print("PASS: Invalid date range rejected")


# Test 4: Reject empty instrument symbol

try:
    InstrumentKey(
        symbol="   ",
        exchange=Exchange.NSE,
    )

    raise AssertionError("Empty symbol was accepted")

except ValueError:
    print("PASS: Empty symbol rejected")


print("\nAll domain contract tests passed.")
