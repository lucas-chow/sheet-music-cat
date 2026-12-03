"""the background track filename

Revision ID: 20261202_0002
Revises: 20261201_0001
Create Date: 2026-12-02 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261202_0002"
down_revision: str | None = "20261201_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The name the user gave the file; the path on disk is generated.
    with op.batch_alter_table("score_file", schema=None) as batch_op:
        batch_op.add_column(sa.Column("filename", sa.String(length=255), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("score_file", schema=None) as batch_op:
        batch_op.drop_column("filename")
