"""add_mtf_config

Revision ID: a1b2c3d4e5f6
Revises: 03bfd11cc85c
Create Date: 2026-07-09 17:18:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = '03bfd11cc85c' # Pointing to the enterprise_bot_configs revision
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('bot_configs', sa.Column('mtf_config', sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column('bot_configs', 'mtf_config')
