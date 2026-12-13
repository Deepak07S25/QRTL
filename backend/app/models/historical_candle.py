
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class HistoricalCandle(Base):
    __tablename__ = "historical_candles"

    __table_args__ = (
        UniqueConstraint(
            "instrument_id",
            "interval",
            "timestamp",
            name="uq_candles_instrument_interval_timestamp",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.id", ondelete="CASCADE"),
        nullable=False,
    )

    interval: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    open: Mapped[Decimal] = mapped_column(
        Numeric(18, 6),
        nullable=False,
    )

    high: Mapped[Decimal] = mapped_column(
        Numeric(18, 6),
        nullable=False,
    )

    low: Mapped[Decimal] = mapped_column(
        Numeric(18, 6),
        nullable=False,
    )

    close: Mapped[Decimal] = mapped_column(
        Numeric(18, 6),
        nullable=False,
    )

    volume: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    adjusted_close: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 6),
        nullable=True,
    )
