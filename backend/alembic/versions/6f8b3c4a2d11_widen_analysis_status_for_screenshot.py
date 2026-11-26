"""Widen analysis status for screenshot insufficient_evidence.

Revision ID: 6f8b3c4a2d11
Revises: 410d5679314f
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "6f8b3c4a2d11"
down_revision: str | None = "410d5679314f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "analyses",
        "status",
        existing_type=sa.String(length=16),
        type_=sa.String(length=32),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "analyses",
        "status",
        existing_type=sa.String(length=32),
        type_=sa.String(length=16),
        existing_nullable=False,
    )
