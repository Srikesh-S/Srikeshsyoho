"""add phone column to customers

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-07 11:00:00

(Equivalent to: alembic revision --autogenerate -m "add customer phone" )
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("customers", sa.Column("phone", sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column("customers", "phone")
