
from io import BytesIO
from pathlib import Path
import zipfile

import pandas as pd

from app.core.exceptions import ProviderError
from app.core.instrument_master import NormalizedInstrument
from app.core.market_data import (
    Exchange,
    InstrumentKey,
    InstrumentType,
)


class BSEInstrumentMasterProvider:
    """
    Reads and normalizes the official BSE equity instrument master
    from the standardized CSV inside the BSE ZIP archive.
    """

    REQUIRED_COLUMNS = {
        "FinInstrmId",
        "TckrSymb",
        "SctySrs",
        "FinInstrmNm",
        "ISIN",
        "SctyTpFlg",
        "FinInstrmTp",
        "Sts",
        "Xchg",
    }

    DEFAULT_MEMBER = "SCRIP/BSE_EQ_SCRIP_21122026.csv"

    def __init__(
        self,
        file_path: str | Path,
        member_name: str = DEFAULT_MEMBER,
    ):
        self.file_path = Path(file_path)
        self.member_name = member_name
        self._rejected_records: list[dict[str, str]] = []

    @property
    def rejected_records(self) -> list[dict[str, str]]:
        """Return rejected records from the latest fetch."""
        return self._rejected_records.copy()

    @staticmethod
    def _clean_optional(value: str) -> str | None:
        if value is None:
            return None

        normalized = str(value).strip()

        return normalized.upper() if normalized else None

    def fetch_instruments(self) -> list[NormalizedInstrument]:
        self._rejected_records = []

        try:
            if not self.file_path.is_file():
                raise ProviderError(
                    f"BSE instrument master ZIP not found: "
                    f"{self.file_path}"
                )

            with zipfile.ZipFile(self.file_path, "r") as archive:
                if self.member_name not in archive.namelist():
                    raise ProviderError(
                        f"BSE CSV not found inside ZIP: "
                        f"{self.member_name}"
                    )

                csv_content = archive.read(self.member_name)

            data = pd.read_csv(
                BytesIO(csv_content),
                dtype=str,
                keep_default_na=False,
            )

            missing_columns = (
                self.REQUIRED_COLUMNS - set(data.columns)
            )

            if missing_columns:
                raise ProviderError(
                    f"BSE file is missing required columns: "
                    f"{sorted(missing_columns)}"
                )

            equity_data = data[
                (data["SctyTpFlg"].str.strip().str.upper() == "EQ")
                & (data["FinInstrmTp"].str.strip().str.upper() == "E")
                & (data["Xchg"].str.strip().str.upper() == "BSE")
            ]

            instruments = []

            for _, row in equity_data.iterrows():
                raw_symbol = row["TckrSymb"]

                try:
                    instrument_key = InstrumentKey(
                        symbol=raw_symbol.strip(),
                        exchange=Exchange.BSE,
                        instrument_type=InstrumentType.EQUITY,
                    )

                except ValueError as error:
                    self._rejected_records.append(
                        {
                            "exchange_instrument_id": (
                                row["FinInstrmId"].strip()
                            ),
                            "raw_symbol": raw_symbol,
                            "reason": str(error),
                        }
                    )
                    continue

                instrument = NormalizedInstrument(
                    key=instrument_key,
                    name=self._clean_optional(row["FinInstrmNm"]),
                    isin=self._clean_optional(row["ISIN"]),
                    exchange_instrument_id=(
                        self._clean_optional(row["FinInstrmId"])
                    ),
                    bse_settlement_group=(
                        self._clean_optional(row["SctySrs"])
                    ),
                    bse_security_type_flag=(
                        self._clean_optional(row["SctyTpFlg"])
                    ),
                    bse_instrument_type_code=(
                        self._clean_optional(row["FinInstrmTp"])
                    ),
                    bse_status_code=(
                        self._clean_optional(row["Sts"])
                    ),
                )

                instruments.append(instrument)

            return instruments

        except ProviderError:
            raise

        except Exception as error:
            raise ProviderError(
                f"BSE instrument master reading failed: {error}"
            ) from error
