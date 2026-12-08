"""add price and video_url to course_lessons

Revision ID: w8x3y5z6a7b8
Revises: v7w2x4y5z6a7
Create Date: 2026-12-08 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'w8x3y5z6a7b8'
down_revision = 'v7w2x4y5z6a7'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'course_lessons',
        sa.Column(
            'price',
            sa.Numeric(precision=10, scale=2),
            nullable=True,
            comment='课时费用',
        ),
    )
    op.add_column(
        'course_lessons',
        sa.Column(
            'video_url',
            sa.String(length=500),
            nullable=True,
            comment='课时视频地址',
        ),
    )


def downgrade() -> None:
    op.drop_column('course_lessons', 'video_url')
    op.drop_column('course_lessons', 'price')
