"""add points fields to bookings

Revision ID: v7w2x4y5z6a7
Revises: u6v1w3x4y5z6
Create Date: 2026-12-07 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'v7w2x4y5z6a7'
down_revision = 'u6v1w3x4y5z6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'bookings',
        sa.Column(
            'points_used',
            sa.Integer(),
            nullable=False,
            server_default='0',
            comment='使用积分数',
        ),
    )
    op.add_column(
        'bookings',
        sa.Column(
            'points_discount',
            sa.Numeric(precision=10, scale=2),
            nullable=False,
            server_default='0',
            comment='积分抵扣金额',
        ),
    )


def downgrade() -> None:
    op.drop_column('bookings', 'points_discount')
    op.drop_column('bookings', 'points_used')
