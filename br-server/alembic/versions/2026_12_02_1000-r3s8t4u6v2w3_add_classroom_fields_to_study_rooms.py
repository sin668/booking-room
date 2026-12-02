"""add classroom fields to study_rooms

Revision ID: r3s8t4u6v2w3
Revises: q2r7s3t9u5v1
Create Date: 2026-12-02 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'r3s8t4u6v2w3'
down_revision = 'q2r7s3t9u5v1'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'study_rooms',
        sa.Column(
            'classroom_count',
            sa.Integer(),
            nullable=False,
            server_default='0',
            comment='培训教室数量（培训室/综合室配置）',
        ),
    )
    op.add_column(
        'study_rooms',
        sa.Column(
            'class_capacity',
            sa.String(length=50),
            nullable=True,
            comment='小班容量（培训室/综合室配置），如 8-12',
        ),
    )


def downgrade() -> None:
    op.drop_column('study_rooms', 'class_capacity')
    op.drop_column('study_rooms', 'classroom_count')
