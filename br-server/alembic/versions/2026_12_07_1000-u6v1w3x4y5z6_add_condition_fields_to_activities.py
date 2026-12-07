"""add condition fields to activities

Revision ID: u6v1w3x4y5z6
Revises: t5u0v6w2x3y4
Create Date: 2026-12-07 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'u6v1w3x4y5z6'
down_revision = 't5u0v6w2x3y4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'activities',
        sa.Column(
            'condition_type',
            sa.String(length=32),
            nullable=False,
            server_default='none',
            comment='活动条件类型',
        ),
    )
    op.add_column(
        'activities',
        sa.Column('condition_value', sa.Integer(), nullable=True, comment='活动条件数值'),
    )


def downgrade() -> None:
    op.drop_column('activities', 'condition_value')
    op.drop_column('activities', 'condition_type')
