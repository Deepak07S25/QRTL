
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from app.core.instrument_master import NormalizedInstrument
from app.core.market_data import Exchange, InstrumentKey, InstrumentType
from app.services.instrument_master_sync_service import (
    InstrumentMasterSyncService,
)


class TestInstrumentMasterSyncService(unittest.TestCase):

    def test_same_symbol_on_nse_and_bse_are_separate_instruments(self):
        nse_instrument = self.make_instrument()

        bse_instrument = NormalizedInstrument(
            key=InstrumentKey(
                "RELIANCE",
                Exchange.BSE,
                InstrumentType.EQUITY,
            ),
            name="RELIANCE INDUSTRIES LTD",
            isin="INE002A01018",
            exchange_instrument_id="500325",
            bse_settlement_group="A",
            bse_security_type_flag="EQ",
            bse_instrument_type_code="E",
            bse_status_code="A",
        )

        service, _, repository, registry = self.make_service(
            [nse_instrument, bse_instrument]
        )

        report = service.sync()

        self.assertEqual(report.accepted_count, 2)
        self.assertEqual(report.created_count, 2)
        self.assertEqual(report.existing_count, 0)

        self.assertEqual(repository.get_by_key.call_count, 2)
        self.assertEqual(registry.register_instrument.call_count, 2)

        keys = [
            call.args[0]
            for call in registry.register_instrument.call_args_list
        ]

        self.assertEqual(keys[0].symbol, keys[1].symbol)
        self.assertNotEqual(keys[0].exchange, keys[1].exchange)

    def make_instrument(self, **overrides):
        data = {
                "key": InstrumentKey(
                    "RELIANCE",
                    Exchange.NSE,
                    InstrumentType.EQUITY,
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

    def make_service(self, instruments, existing=None, rejected=None):
        provider = Mock()
        provider.fetch_instruments.return_value = instruments
        provider.rejected_records = rejected or []

        repository = Mock()
        repository.get_by_key.side_effect = (
            lambda key: (existing or {}).get(
                (
                    key.symbol,
                    key.exchange.value,
                    key.instrument_type.value,
                )
            )
        )

        registry = Mock()
        registry.repository = repository

        service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry,
        )

        return service, provider, repository, registry

    def test_new_instrument_is_created(self):
        instrument = self.make_instrument()
        service, _, _, registry = self.make_service([instrument])

        report = service.sync()

        self.assertEqual(report.accepted_count, 1)
        self.assertEqual(report.created_count, 1)
        self.assertEqual(report.existing_count, 0)
        self.assertEqual(report.updated_count, 0)

        registry.register_instrument.assert_called_once()

    def test_existing_instrument_with_same_metadata_is_not_updated(self):
        instrument = self.make_instrument()

        existing = {
            ("RELIANCE", "NSE", "EQUITY"): SimpleNamespace(
                name="RELIANCE INDUSTRIES LTD",
                isin="INE002A01018",
            )
        }

        service, _, _, registry = self.make_service(
            [instrument],
            existing,
        )

        report = service.sync()

        self.assertEqual(report.created_count, 0)
        self.assertEqual(report.existing_count, 1)
        self.assertEqual(report.updated_count, 0)

        registry.register_instrument.assert_not_called()

    def test_existing_instrument_with_changed_name_is_updated(self):
        instrument = self.make_instrument()

        existing = {
            ("RELIANCE", "NSE", "EQUITY"): SimpleNamespace(
                name="OLD COMPANY NAME",
                isin="INE002A01018",
            )
        }

        service, _, _, registry = self.make_service(
            [instrument],
            existing,
        )

        report = service.sync()

        self.assertEqual(report.existing_count, 1)
        self.assertEqual(report.updated_count, 1)

        registry.register_instrument.assert_called_once()

    def test_existing_instrument_with_changed_isin_is_updated(self):
        instrument = self.make_instrument()

        existing = {
            ("RELIANCE", "NSE", "EQUITY"): SimpleNamespace(
                name="RELIANCE INDUSTRIES LTD",
                isin=None,
            )
        }

        service, _, _, registry = self.make_service(
            [instrument],
            existing,
        )

        report = service.sync()

        self.assertEqual(report.existing_count, 1)
        self.assertEqual(report.updated_count, 1)

        registry.register_instrument.assert_called_once()

    def test_invalid_isin_generates_warning_without_rejecting(self):
        instrument = self.make_instrument(isin="INE002A01019")
        service, _, _, _ = self.make_service([instrument])

        report = service.sync()

        self.assertEqual(report.accepted_count, 1)
        self.assertEqual(report.warning_count, 1)
        self.assertEqual(report.rejected_count, 0)
        self.assertEqual(report.warnings[0]["field"],"isin",)
        self.assertEqual(
            report.warnings[0]["original_value"],
            "INE002A01019",)
        self.assertEqual(report.warnings[0]["reason"],"Invalid ISIN format or checksum",)

    def test_provider_rejections_are_included_in_report(self):
        instrument = self.make_instrument()
        rejected = [
            {
                "raw_symbol": "INVALID SYMBOL",
                "reason": "Invalid symbol",
            }
        ]

        service, _, _, _ = self.make_service(
            [instrument],
            rejected=rejected,
        )

        report = service.sync()

        self.assertEqual(report.source_count, 2)
        self.assertEqual(report.accepted_count, 1)
        self.assertEqual(report.rejected_count, 1)
        self.assertEqual(len(report.provider_rejected), 1)

    def test_empty_provider_response(self):
        service, _, _, registry = self.make_service([])

        report = service.sync()

        self.assertEqual(report.source_count, 0)
        self.assertEqual(report.accepted_count, 0)
        self.assertEqual(report.created_count, 0)
        self.assertEqual(report.updated_count, 0)

        registry.register_instrument.assert_not_called()

    def test_provider_failure_propagates(self):
        provider = Mock()
        provider.fetch_instruments.side_effect = RuntimeError(
            "Exchange source unavailable"
        )

        registry = Mock()

        service = InstrumentMasterSyncService(
            provider=provider,
            registry_service=registry,
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Exchange source unavailable",
        ):
            service.sync()

        registry.register_instrument.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
