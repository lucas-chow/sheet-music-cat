"""the instrument a score is written for

Revision ID: 20261204_0003
Revises: 20261202_0002
Create Date: 2026-12-04 11:13:41.356861

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_0003"
down_revision: str | None = "20261202_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("score", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("instrument", sa.String(length=16), nullable=False, server_default="piano")
        )



def downgrade() -> None:
    with op.batch_alter_table("score", schema=None) as batch_op:
        batch_op.drop_column("instrument")

