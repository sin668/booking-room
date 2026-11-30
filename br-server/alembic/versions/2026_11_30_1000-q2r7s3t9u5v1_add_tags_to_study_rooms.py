"""add tags to study_rooms

Revision ID: q2r7s3t9u5v1
Revises: p1q6r2s8t4u0
Create Date: 2026-11-30 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'q2r7s3t9u5v1'
down_revision = 'p1q6r2s8t4u0'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'study_rooms',
        sa.Column('tags', sa.JSON(), nullable=True, comment='学习室标签列表，最多 5 个'),
    )


def downgrade() -> None:
    op.drop_column('study_rooms', 'tags')
