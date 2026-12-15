"""create revoked access tokens

Revision ID: d71e2c4a9f80
Revises: c4d2a9f3b1e6
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d71e2c4a9f80"
down_revision: Union[str, Sequence[str], None] = "c4d2a9f3b1e6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "revoked_access_tokens",
        sa.Column("jti", sa.String(length=36), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("jti"),
    )
    op.create_index(
        "ix_revoked_access_tokens_expires_at",
        "revoked_access_tokens",
        ["expires_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_revoked_access_tokens_expires_at",
        table_name="revoked_access_tokens",
    )
    op.drop_table("revoked_access_tokens")
