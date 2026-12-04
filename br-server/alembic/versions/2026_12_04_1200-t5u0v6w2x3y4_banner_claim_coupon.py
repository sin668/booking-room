"""switch banner link types to page / claim_coupon

Revision ID: t5u0v6w2x3y4
Revises: s4t9u5v1w2x3
Create Date: 2026-12-04 12:00:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "t5u0v6w2x3y4"
down_revision = "s4t9u5v1w2x3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 领取新人券改为按后台选择的卡券发放，绑定「新用户首单立减10」模板
    op.execute(
        """
        UPDATE banners
        SET link_type = 'claim_coupon',
            link_value = (
                SELECT CAST(id AS VARCHAR)
                FROM coupons
                WHERE name = '新用户首单立减10'
                LIMIT 1
            )
        WHERE link_type = 'claim_new_user_coupon'
          AND EXISTS (
              SELECT 1 FROM coupons WHERE name = '新用户首单立减10'
          )
        """
    )
    # 找不到对应卡券时仍切换类型，由管理端重新选择卡券
    op.execute(
        """
        UPDATE banners
        SET link_type = 'claim_coupon'
        WHERE link_type = 'claim_new_user_coupon'
        """
    )
    # 自习室跳转并入页面路径
    op.execute(
        """
        UPDATE banners
        SET link_type = 'page'
        WHERE link_type = 'room'
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE banners
        SET link_type = 'claim_new_user_coupon',
            link_value = ''
        WHERE link_type = 'claim_coupon'
          AND link_value = (
              SELECT CAST(id AS VARCHAR)
              FROM coupons
              WHERE name = '新用户首单立减10'
              LIMIT 1
          )
        """
    )
