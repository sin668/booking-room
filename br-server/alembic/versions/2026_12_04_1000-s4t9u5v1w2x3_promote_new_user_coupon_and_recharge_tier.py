"""promote new-user coupon banner and recharge tier banner

Revision ID: s4t9u5v1w2x3
Revises: r3s8t4u6v2w3
Create Date: 2026-12-04 10:00:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "s4t9u5v1w2x3"
down_revision = "r3s8t4u6v2w3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE banners
        SET title = '新用户首单立减10元',
            subtitle = '新用户专享，先到先得',
            cta_text = '立即领取',
            link_type = 'claim_new_user_coupon',
            link_value = ''
        WHERE title = '新用户首单立减20元'
        """
    )
    op.execute(
        """
        UPDATE banners
        SET title = '充值200送10元',
            subtitle = '充值200送10，充值500送30',
            cta_text = '了解详情',
            link_type = 'page',
            link_value = '/pages-sub/recharge/index?amount=200'
        WHERE title = '充值100送30'
        """
    )
    op.execute(
        """
        INSERT INTO coupons (
            name, description, type, discount_amount, discount_percent,
            min_order_amount, scope, seat_zone, valid_from, expires_at,
            is_active, created_at, updated_at
        )
        SELECT
            '新用户首单立减10', '新用户专享，首单立减10元', 'amount_off', 10.00, NULL,
            0.00, 'first_booking', NULL, now(), now() + interval '1 year',
            true, now(), now()
        WHERE NOT EXISTS (
            SELECT 1 FROM coupons WHERE name = '新用户首单立减10'
        )
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE banners
        SET title = '新用户首单立减20元',
            subtitle = '限时优惠，先到先得',
            cta_text = '立即领取',
            link_type = 'page',
            link_value = '/pages/coupon/index'
        WHERE title = '新用户首单立减10元'
        """
    )
    op.execute(
        """
        UPDATE banners
        SET title = '充值100送30',
            subtitle = '更多充值优惠等你来',
            cta_text = '了解详情',
            link_type = 'page',
            link_value = '/pages/recharge/index'
        WHERE title = '充值200送10元'
        """
    )
    op.execute(
        """
        UPDATE coupons
        SET is_active = false, updated_at = now()
        WHERE name = '新用户首单立减10'
        """
    )
