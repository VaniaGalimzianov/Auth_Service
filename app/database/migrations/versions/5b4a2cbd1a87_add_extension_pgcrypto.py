"""add extension pgcrypto

Revision ID: 5b4a2cbd1a87
Revises:
Create Date: 2025-12-22 12:04:32.612935

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b4a2cbd1a87'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS pgcrypto;")
