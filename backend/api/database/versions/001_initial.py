"""initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2025-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import os

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Lê e executa 001.sql
    sql_file = os.path.join(os.path.dirname(__file__), '001.sql')
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    op.execute(sql)


def downgrade() -> None:
    op.execute('DROP TABLE IF EXISTS detection CASCADE')
    op.execute('DROP TABLE IF EXISTS capture CASCADE')
    op.execute('DROP TABLE IF EXISTS species CASCADE')
    op.execute('DROP TABLE IF EXISTS image CASCADE')
    op.execute('DROP TABLE IF EXISTS camera CASCADE')
