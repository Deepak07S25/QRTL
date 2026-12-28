
import unittest

from app.core.instrument_master import NormalizedInstrument
from app.core.market_data import Exchange, InstrumentKey, InstrumentType
from app.services.instrument_master_validator import (
    _is_valid_isin,
    validate_instruments,
)


class TestInstrumentMasterValidator(unittest.TestCase):

    def make_nse_instrument(self, **overrides):
        data = {
            "key": InstrumentKey(
                "RELIANCE", Exchange.NSE, InstrumentType.EQUITY
            ),
            "name": "RELIANCE INDUSTRIES LTD",
            "isin": "INE002A01018",
            "exchange_instrument_id": "2885",
            "nse_security_series": "EQ",
            "nse_market_status_code": "6",
            "nse_deletion_flag": "N",
        }
        data.update(overrides)
        return NormalizedInstrument(**data)

    def make_bse_instrument(self, **overrides):
        data = {
            "key": InstrumentKey(
                "RELIANCE", Exchange.BSE, InstrumentType.EQUITY
            ),
            "name": "RELIANCE INDUSTRIES LTD.",
            "isin": "INE002A01018",
            "exchange_instrument_id": "500325",
            "bse_settlement_group": "A",
            "bse_security_type_flag": "EQ",
            "bse_instrument_type_code": "E",
            "bse_status_code": "A",
        }
        data.update(overrides)
        return NormalizedInstrument(**data)

    def test_valid_isin_checksum(self):
        self.assertTrue(_is_valid_isin("INE002A01018"))

    def test_invalid_isin_checksum(self):
        self.assertFalse(_is_valid_isin("INE002A01019"))

    def test_valid_nse_instrument_accepted(self):
        result = validate_instruments([self.make_nse_instrument()])

        self.assertEqual(len(result.accepted), 1)
        self.assertEqual(len(result.warnings), 0)
        self.assertEqual(len(result.rejected), 0)

    def test_valid_bse_instrument_accepted(self):
        result = validate_instruments([self.make_bse_instrument()])

        self.assertEqual(len(result.accepted), 1)
        self.assertEqual(len(result.warnings), 0)
        self.assertEqual(len(result.rejected), 0)

    def test_invalid_isin_generates_warning_but_accepts_instrument(self):
        instrument = self.make_nse_instrument(isin="INE002A01019")
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 1)
        self.assertEqual(len(result.warnings), 1)
        self.assertEqual(len(result.rejected), 0)

        self.assertIsNone(result.accepted[0].isin)
        self.assertEqual(
            result.warnings[0]["original_value"],
            "INE002A01019",
        )

    def test_invalid_nse_series_rejected(self):
        instrument = self.make_nse_instrument(
            nse_security_series="BE"
        )
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 0)
        self.assertEqual(len(result.rejected), 1)

    def test_deleted_nse_instrument_rejected(self):
        instrument = self.make_nse_instrument(
            nse_deletion_flag="Y"
        )
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 0)
        self.assertEqual(len(result.rejected), 1)

    def test_invalid_bse_security_flag_rejected(self):
        instrument = self.make_bse_instrument(
            bse_security_type_flag="DEBT"
        )
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 0)
        self.assertEqual(len(result.rejected), 1)

    def test_invalid_bse_instrument_type_rejected(self):
        instrument = self.make_bse_instrument(
            bse_instrument_type_code="D"
        )
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 0)
        self.assertEqual(len(result.rejected), 1)

    def test_name_over_255_characters_rejected(self):
        instrument = self.make_nse_instrument(name="A" * 256)
        result = validate_instruments([instrument])

        self.assertEqual(len(result.accepted), 0)
        self.assertEqual(len(result.rejected), 1)

    def test_name_outer_whitespace_normalized(self):
        instrument = self.make_nse_instrument(
            name="  RELIANCE INDUSTRIES LTD  "
        )
        result = validate_instruments([instrument])

        self.assertEqual(
            result.accepted[0].name,
            "RELIANCE INDUSTRIES LTD",
        )

    def test_multiple_instruments_are_processed_independently(self):
        instruments = [
            self.make_nse_instrument(),
            self.make_bse_instrument(),
            self.make_nse_instrument(isin="INVALID"),
            self.make_bse_instrument(bse_status_code="S"),
        ]

        result = validate_instruments(instruments)

        self.assertEqual(len(result.accepted), 4)
        self.assertEqual(len(result.warnings), 1)
        self.assertEqual(len(result.rejected), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)