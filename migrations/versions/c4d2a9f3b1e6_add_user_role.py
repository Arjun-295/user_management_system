"""Placeholder revision for the pending user-role migration.

Revision ID: c4d2a9f3b1e6
Revises: a729ccd66522
"""
from typing import Sequence, Union

revision: str = "c4d2a9f3b1e6"
down_revision: Union[str, Sequence[str], None] = "a729ccd66522"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass