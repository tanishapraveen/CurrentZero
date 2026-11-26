"""Add minimized owned Learning Studio progress.

Revision ID: 9d2e8f4c7a10
Revises: 6f8b3c4a2d11
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "9d2e8f4c7a10"
down_revision: str | None = "6f8b3c4a2d11"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "learning_activity_progress",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("activity_id", sa.String(length=80), nullable=False),
        sa.Column("content_version", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("last_component_id", sa.String(length=80), nullable=False),
        sa.Column("earned_points", sa.BigInteger(), nullable=False),
        sa.Column("available_points", sa.BigInteger(), nullable=False),
        sa.Column("xp_awarded", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('in_progress', 'completed')",
            name="ck_learning_activity_status",
        ),
        sa.CheckConstraint(
            "earned_points >= 0 AND available_points >= 0 "
            "AND earned_points <= available_points",
            name="ck_learning_activity_points",
        ),
        sa.CheckConstraint(
            "xp_awarded >= 0 AND xp_awarded <= 20",
            name="ck_learning_activity_xp",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "activity_id", "content_version"),
    )
    op.create_index(
        "ix_learning_activity_user_updated",
        "learning_activity_progress",
        ["user_id", "updated_at"],
        unique=False,
    )
    op.create_table(
        "learning_concept_evidence",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("activity_id", sa.String(length=80), nullable=False),
        sa.Column("content_version", sa.String(length=32), nullable=False),
        sa.Column("component_id", sa.String(length=80), nullable=False),
        sa.Column("concept_id", sa.String(length=80), nullable=False),
        sa.Column("earned_points", sa.BigInteger(), nullable=False),
        sa.Column("available_points", sa.BigInteger(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "earned_points >= 0 AND available_points > 0 "
            "AND earned_points <= available_points",
            name="ck_learning_evidence_points",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint(
            "user_id",
            "activity_id",
            "content_version",
            "component_id",
            "concept_id",
        ),
    )
    op.create_index(
        "ix_learning_evidence_user_concept",
        "learning_concept_evidence",
        ["user_id", "concept_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_learning_evidence_user_concept",
        table_name="learning_concept_evidence",
    )
    op.drop_table("learning_concept_evidence")
    op.drop_index(
        "ix_learning_activity_user_updated",
        table_name="learning_activity_progress",
    )
    op.drop_table("learning_activity_progress")
