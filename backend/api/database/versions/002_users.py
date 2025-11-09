"""add users table

Revision ID: 002_users
Revises: 001_initial
Create Date: 2025-01-02 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import os

# revision identifiers, used by Alembic.
revision: str = '002_users'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sql_file = os.path.join(os.path.dirname(__file__), '002.sql')
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    op.execute(sql)


def downgrade() -> None:
    op.execute('DROP TABLE IF EXISTS users CASCADE')
