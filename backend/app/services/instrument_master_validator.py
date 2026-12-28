
from dataclasses import dataclass, field

from app.core.instrument_master import NormalizedInstrument
from app.core.market_data import Exchange, InstrumentType


@dataclass(frozen=True)
class ValidationIssue:
    field: str
    value: str | None
    reason: str


@dataclass
class InstrumentMasterValidationResult:
    accepted: list[NormalizedInstrument] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)
    rejected: list[dict] = field(default_factory=list)


def _clean(value: str | None) -> str | None:
    if value is None:
        return None

    value = value.strip()
    return value or None


def _expand_isin(isin: str) -> str:
    """Convert ISIN letters into numbers for checksum calculation."""
    return "".join(
        str(ord(char) - ord("A") + 10) if char.isalpha() else char
        for char in isin
    )


def _is_valid_isin(isin: str) -> bool:
    """Validate ISIN structure and its Luhn checksum."""
    if (
        len(isin) != 12
        or not isin.startswith("IN")
        or not isin[2:11].isalnum()
        or not isin[11].isdigit()
    ):
        return False

    expanded = _expand_isin(isin)

    total = 0
    double = False

    for char in reversed(expanded):
        digit = int(char)

        if double:
            digit *= 2
            digit = digit // 10 + digit % 10

        total += digit
        double = not double

    return total % 10 == 0


def _validate_exchange_fields(
    instrument: NormalizedInstrument,
) -> list[ValidationIssue]:
    issues = []

    if instrument.key.exchange == Exchange.NSE:
        if instrument.nse_security_series != "EQ":
            issues.append(
                ValidationIssue(
                    "nse_security_series",
                    instrument.nse_security_series,
                    "Expected NSE equity series EQ",
                )
            )

        if instrument.nse_deletion_flag != "N":
            issues.append(
                ValidationIssue(
                    "nse_deletion_flag",
                    instrument.nse_deletion_flag,
                    "Expected non-deleted NSE record (N)",
                )
            )

    elif instrument.key.exchange == Exchange.BSE:
        if instrument.bse_security_type_flag != "EQ":
            issues.append(
                ValidationIssue(
                    "bse_security_type_flag",
                    instrument.bse_security_type_flag,
                    "Expected BSE equity security flag EQ",
                )
            )

        if instrument.bse_instrument_type_code != "E":
            issues.append(
                ValidationIssue(
                    "bse_instrument_type_code",
                    instrument.bse_instrument_type_code,
                    "Expected BSE equity instrument type E",
                )
            )

    return issues


def validate_instruments(
    instruments: list[NormalizedInstrument],
) -> InstrumentMasterValidationResult:
    result = InstrumentMasterValidationResult()

    for instrument in instruments:
        errors = []
        warnings = []

        symbol = instrument.key.symbol
        name = _clean(instrument.name)
        isin = _clean(instrument.isin)
        exchange_id = _clean(instrument.exchange_instrument_id)

        if not symbol:
            errors.append("Instrument symbol is empty")

        if len(symbol) > 32:
            errors.append("Instrument symbol exceeds 32 characters")

        if instrument.key.exchange not in (
            Exchange.NSE,
            Exchange.BSE,
        ):
            errors.append("Unsupported exchange")

        if instrument.key.instrument_type != InstrumentType.EQUITY:
            errors.append("Only equity instruments are supported")

        if name is not None and len(name) > 255:
            errors.append("Instrument name exceeds 255 characters")

        if isin is not None and not _is_valid_isin(isin):
            warnings.append(
                {
                    "field": "isin",
                    "original_value": isin,
                    "reason": "Invalid ISIN format or checksum",
                }
            )
            isin = None

        if exchange_id is not None and not exchange_id:
            exchange_id = None

        exchange_issues = _validate_exchange_fields(instrument)

        errors.extend(
            f"{issue.field}: {issue.reason}"
            for issue in exchange_issues
        )

        if errors:
            result.rejected.append(
                {
                    "instrument": instrument,
                    "reasons": errors,
                }
            )
            continue

        normalized = NormalizedInstrument(
            key=instrument.key,
            name=name,
            isin=isin,
            exchange_instrument_id=exchange_id,
            nse_security_series=instrument.nse_security_series,
            nse_market_status_code=instrument.nse_market_status_code,
            nse_deletion_flag=instrument.nse_deletion_flag,
            bse_settlement_group=instrument.bse_settlement_group,
            bse_security_type_flag=instrument.bse_security_type_flag,
            bse_instrument_type_code=instrument.bse_instrument_type_code,
            bse_status_code=instrument.bse_status_code,
        )

        result.accepted.append(normalized)

        for warning in warnings:
            result.warnings.append(
                {
                    "symbol": symbol,
                    "exchange": instrument.key.exchange.value,
                    **warning,
                }
            )

    return result
