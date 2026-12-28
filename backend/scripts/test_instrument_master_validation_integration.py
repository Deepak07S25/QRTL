
from app.services.nse_instrument_master_provider import (
    NSEInstrumentMasterProvider,
)
from app.services.bse_instrument_master_provider import (
    BSEInstrumentMasterProvider,
)
from app.services.instrument_master_validator import validate_instruments


NSE_FILE = r"C:\Users\Deepak Singh\QRTL\NSE_CM_security_21122026.csv.gz"
BSE_FILE = r"C:\Users\Deepak Singh\QRTL\scrip.zip"


def validate_exchange(name, provider):
    source_records = provider.fetch_instruments()
    result = validate_instruments(source_records)

    print(f"\n{name} INSTRUMENT MASTER")
    print("-" * 45)
    print(f"Source records:    {len(source_records)}")
    print(f"Accepted:          {len(result.accepted)}")
    print(f"Warnings:          {len(result.warnings)}")
    print(f"Rejected:          {len(result.rejected)}")

    if result.warnings:
        print("\nSample warnings:")
        for warning in result.warnings[:5]:
            print(warning)

    if result.rejected:
        print("\nSample rejections:")
        for rejected in result.rejected[:5]:
            print(rejected)

    assert len(result.accepted) + len(result.rejected) == len(source_records)

    return result


if __name__ == "__main__":
    nse_result = validate_exchange(
        "NSE",
        NSEInstrumentMasterProvider(NSE_FILE),
    )

    bse_result = validate_exchange(
        "BSE",
        BSEInstrumentMasterProvider(BSE_FILE),
    )

    print("\nINTEGRATION CHECK COMPLETED")
