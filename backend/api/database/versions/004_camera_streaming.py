"""add camera streaming fields

Revision ID: 004_camera_streaming
Revises: 003_temperature
Create Date: 2025-01-05 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import os

# revision identifiers, used by Alembic.
revision: str = '004_camera_streaming'
down_revision: Union[str, None] = '003_temperature'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sql_file = os.path.join(os.path.dirname(__file__), '004.sql')
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    op.execute(sql)


def downgrade() -> None:
    op.execute('DROP INDEX IF EXISTS idx_camera_last_seen')
    op.execute('DROP INDEX IF EXISTS idx_camera_status')
    op.execute('ALTER TABLE camera DROP COLUMN IF EXISTS stream_url')
    op.execute('ALTER TABLE camera DROP COLUMN IF EXISTS status')
    op.execute('ALTER TABLE camera DROP COLUMN IF EXISTS last_seen')
