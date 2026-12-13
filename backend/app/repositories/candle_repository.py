
from decimal import Decimal
from datetime import datetime

import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.historical_candle import HistoricalCandle


class CandleRepository:
    """
    Handles database operations for historical market candles.
    """

    def __init__(self, db: Session):
        self.db = db

    def upsert_many(
        self,
        instrument_id: int,
        interval: str,
        candles: pd.DataFrame,
    ) -> int:

        if candles.empty:
            return 0

        records = []

        for timestamp, row in candles.iterrows():

            adjusted_close = row.get("adjusted_close")

            record = {
                "instrument_id": instrument_id,
                "interval": interval,
                "timestamp": timestamp.to_pydatetime(),
                "open": Decimal(str(row["open"])),
                "high": Decimal(str(row["high"])),
                "low": Decimal(str(row["low"])),
                "close": Decimal(str(row["close"])),
                "volume": int(row["volume"]),
                "adjusted_close": (
                    None
                    if pd.isna(adjusted_close)
                    else Decimal(str(adjusted_close))
                ),
            }

            records.append(record)

        statement = insert(HistoricalCandle).values(records)

        upsert_statement = statement.on_conflict_do_update(
            index_elements=[
                "instrument_id",
                "interval",
                "timestamp",
            ],
            set_={
                "open": statement.excluded.open,
                "high": statement.excluded.high,
                "low": statement.excluded.low,
                "close": statement.excluded.close,
                "volume": statement.excluded.volume,
                "adjusted_close": statement.excluded.adjusted_close,
            },
        )

        self.db.execute(upsert_statement)

        return len(records)

    def get_by_instrument(
        self,
        instrument_id: int,
        interval: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[HistoricalCandle]:

        statement = select(HistoricalCandle).where(
            HistoricalCandle.instrument_id == instrument_id,
            HistoricalCandle.interval == interval,
        )

        if start_time is not None:
            statement = statement.where(
                HistoricalCandle.timestamp >= start_time
            )

        if end_time is not None:
            statement = statement.where(
                HistoricalCandle.timestamp < end_time
            )

        statement = statement.order_by(
            HistoricalCandle.timestamp.asc()
        )

        return list(self.db.scalars(statement).all())
