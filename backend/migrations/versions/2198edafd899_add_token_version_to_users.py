"""add token version to users

Revision ID: 2198edafd899
Revises: 376814fa18d8
Create Date: 2026-12-15 19:08:15.272583

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "2198edafd899"
down_revision: Union[str, Sequence[str], None] = "376814fa18d8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add token_version column to users table."""

    op.add_column(
        "users",
        sa.Column(
            "token_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )


def downgrade() -> None:
    """Remove token_version column from users table."""

    op.drop_column("users", "token_version")