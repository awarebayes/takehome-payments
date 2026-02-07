"""add index on transactions.occurred_at

Revision ID: 4200e7447607
Revises: add_transactions_occurred_at_index
Create Date: 2026-02-07 15:36:30.236999

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "4200e7447607"
down_revision: Union[str, Sequence[str], None] = "9106092aa11d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_index(
        "idx_transactions_occurred_at",
        "transactions",
        ["occured_at"],
    )


def downgrade():
    op.drop_index(
        "idx_transactions_occurred_at",
        table_name="transactions",
    )
