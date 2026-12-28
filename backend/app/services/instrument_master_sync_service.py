
from dataclasses import dataclass, field

from app.core.instrument_master import InstrumentMasterProvider
from app.services.instrument_master_validator import validate_instruments
from app.services.instrument_registry_service import (
    InstrumentRegistryService,
)


@dataclass
class InstrumentMasterSyncReport:
    """Summary of one exchange instrument-master synchronization."""

    source_count: int = 0
    accepted_count: int = 0
    warning_count: int = 0
    rejected_count: int = 0

    created_count: int = 0
    existing_count: int = 0
    updated_count: int = 0

    warnings: list[dict] = field(default_factory=list)
    rejected: list[dict] = field(default_factory=list)
    provider_rejected: list[dict] = field(default_factory=list)


class InstrumentMasterSyncService:
    """Coordinates instrument-master validation and registry sync."""

    def __init__(
        self,
        provider: InstrumentMasterProvider,
        registry_service: InstrumentRegistryService,
    ):
        self.provider = provider
        self.registry_service = registry_service

    def sync(self) -> InstrumentMasterSyncReport:
        """
        Fetch, validate, and synchronize one exchange's instruments.

        The caller is responsible for committing or rolling back
        the database transaction.
        """

        # Step 1: Fetch source records.
        source_records = self.provider.fetch_instruments()

        # Step 2: Collect provider-level rejected records.
        provider_rejected = getattr(
            self.provider,
            "rejected_records",
            [],
        )

        # Step 3: Validate fetched records.
        validation_result = validate_instruments(source_records)

        report = InstrumentMasterSyncReport(
            source_count=len(source_records) + len(provider_rejected),
            accepted_count=len(validation_result.accepted),
            warning_count=len(validation_result.warnings),
            rejected_count=(
                len(validation_result.rejected)
                + len(provider_rejected)
            ),
            warnings=validation_result.warnings,
            rejected=validation_result.rejected,
            provider_rejected=provider_rejected,
        )

        # Step 4: Register accepted instruments.
        repository = self.registry_service.repository

        for instrument in validation_result.accepted:
            existing = repository.get_by_key(instrument.key)

            if existing is None:
                self.registry_service.register_instrument(
                    instrument.key,
                    name=instrument.name,
                    isin=instrument.isin,
                )

                report.created_count += 1

            else:
                report.existing_count += 1

                # Determine whether incoming metadata changes anything.
                name_changed = (
                    instrument.name is not None
                    and instrument.name != existing.name
                )

                isin_changed = (
                    instrument.isin is not None
                    and instrument.isin != existing.isin
                )

                if name_changed or isin_changed:
                    self.registry_service.register_instrument(
                        instrument.key,
                        name=instrument.name,
                        isin=instrument.isin,
                    )

                    report.updated_count += 1

        return report
