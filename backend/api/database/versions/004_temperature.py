"""add temperature to capture

Revision ID: 004_temperature
Revises: 003_admin_user
Create Date: 2025-01-04 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import os

# revision identifiers, used by Alembic.
revision: str = '004_temperature'
down_revision: Union[str, None] = '003_admin_user'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sql_file = os.path.join(os.path.dirname(__file__), '004.sql')
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    op.execute(sql)


def downgrade() -> None:
    op.execute('ALTER TABLE capture DROP COLUMN IF EXISTS temperature')
