"""add instrument registry metadata

Revision ID: 88fe9e089161
Revises: e9ea55eebcab
Create Date: 2026-12-14 00:10:59.989564

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '88fe9e089161'
down_revision: Union[str, Sequence[str], None] = 'e9ea55eebcab'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "instruments",
        sa.Column("name", sa.String(length=255), nullable=True),
    )

    op.add_column(
        "instruments",
        sa.Column("isin", sa.String(length=12), nullable=True),
    )

    op.add_column(
        "instruments",
        sa.Column(
            "status",
            sa.String(length=16),
            server_default=sa.text("'ACTIVE'"),
            nullable=False,
        ),
    )

    op.add_column(
        "instruments",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_check_constraint(
        "ck_instruments_status",
        "instruments",
        "status IN ('ACTIVE', 'INACTIVE')",
    )
def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        "ck_instruments_status",
        "instruments",
        type_="check",
    )

    op.drop_column("instruments", "updated_at")
    op.drop_column("instruments", "status")
    op.drop_column("instruments", "isin")
    op.drop_column("instruments", "name")