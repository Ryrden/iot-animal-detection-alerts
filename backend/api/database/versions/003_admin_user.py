"""add pgcrypto and admin user

Revision ID: 003_admin_user
Revises: 002_users
Create Date: 2025-01-03 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import os

# revision identifiers, used by Alembic.
revision: str = '003_admin_user'
down_revision: Union[str, None] = '002_users'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sql_file = os.path.join(os.path.dirname(__file__), '003.sql')
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    op.execute(sql)


def downgrade() -> None:
    op.execute("DELETE FROM users WHERE username = 'admin'")
