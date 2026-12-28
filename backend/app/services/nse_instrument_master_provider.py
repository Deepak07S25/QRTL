
from pathlib import Path

import pandas as pd

from app.core.exceptions import ProviderError
from app.core.instrument_master import (
    InstrumentMasterProvider,
    NormalizedInstrument,
)
from app.core.market_data import (
    Exchange,
    InstrumentKey,
    InstrumentType,
)


class NSEInstrumentMasterProvider:
    """
    Reads and normalizes the official NSE equity instrument master.
    """

    REQUIRED_COLUMNS = {
        "FinInstrmId",
        "TckrSymb",
        "SctySrs",
        "FinInstrmNm",
        "ISIN",
        "DelFlg",
        "SctyStsNrmlMkt",
    }

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    @staticmethod
    def _clean_optional(value: str) -> str | None:
        if value is None:
            return None

        normalized = str(value).strip()

        return normalized.upper() if normalized else None

    def fetch_instruments(self) -> list[NormalizedInstrument]:
        try:
            if not self.file_path.is_file():
                raise ProviderError(
                    f"NSE instrument master file not found: "
                    f"{self.file_path}"
                )

            data = pd.read_csv(
                self.file_path,
                compression="gzip",
                dtype=str,
                keep_default_na=False,
            )

            missing_columns = (
                self.REQUIRED_COLUMNS - set(data.columns)
            )

            if missing_columns:
                raise ProviderError(
                    f"NSE file is missing required columns: "
                    f"{sorted(missing_columns)}"
                )

            # Select equity securities that are not marked deleted.
            equity_data = data[
                (data["SctySrs"].str.strip().str.upper() == "EQ")
                & (data["DelFlg"].str.strip().str.upper() == "N")
            ]

            if equity_data["TckrSymb"].str.strip().eq("").any():
                raise ProviderError(
                    "NSE equity records contain an empty symbol"
                )

            instruments = []

            for _, row in equity_data.iterrows():
                instrument_key = InstrumentKey(
                    symbol=row["TckrSymb"].strip(),
                    exchange=Exchange.NSE,
                    instrument_type=InstrumentType.EQUITY,
                )

                instrument = NormalizedInstrument(
                    key=instrument_key,
                    name=self._clean_optional(row["FinInstrmNm"]),
                    isin=self._clean_optional(row["ISIN"]),
                    exchange_instrument_id=(
                        self._clean_optional(row["FinInstrmId"])
                    ),
                    nse_security_series=(
                        self._clean_optional(row["SctySrs"])
                    ),
                    nse_market_status_code=(
                        self._clean_optional(row["SctyStsNrmlMkt"])
                    ),
                    nse_deletion_flag=(
                        self._clean_optional(row["DelFlg"])
                    ),
                )

                instruments.append(instrument)

            return instruments

        except ProviderError:
            raise

        except Exception as error:
            raise ProviderError(
                f"NSE instrument master reading failed: {error}"
            ) from error
