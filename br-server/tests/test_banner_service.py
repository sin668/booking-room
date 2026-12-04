"""Unit tests for banner_service module."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.banner import Banner
from app.services import banner_service


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
async def seed_banners(db_session: AsyncSession):
    """Seed banners for tests."""
    for i in range(3):
        db_session.add(
            Banner(
                image_url=f"https://example.com/banner{i}.jpg",
                title=f"Banner {i}",
                subtitle=f"Subtitle {i}",
                sort_order=i,
                is_active=True,
            )
        )
    # One inactive banner
    db_session.add(Banner(image_url="https://example.com/inactive.jpg", title="Inactive", is_active=False))
    await db_session.flush()


# ---------------------------------------------------------------------------
# list_active_banners
# ---------------------------------------------------------------------------


class TestListActiveBanners:
    @pytest.mark.asyncio
    async def test_returns_only_active(self, db_session: AsyncSession, seed_banners):
        """Only active banners are returned."""
        result = await banner_service.list_active_banners(db_session)
        assert len(result) == 3
        assert all(b.is_active is True for b in result)

    @pytest.mark.asyncio
    async def test_order_by_sort_order(self, db_session: AsyncSession, seed_banners):
        """Results are ordered by sort_order ascending."""
        result = await banner_service.list_active_banners(db_session)
        sort_orders = [b.sort_order for b in result]
        assert sort_orders == sorted(sort_orders)

    @pytest.mark.asyncio
    async def test_empty_db(self, db_session: AsyncSession):
        """Empty DB returns empty list."""
        result = await banner_service.list_active_banners(db_session)
        assert result == []


# ---------------------------------------------------------------------------
# list_banners (admin)
# ---------------------------------------------------------------------------


class TestListBannersAdmin:
    @pytest.mark.asyncio
    async def test_returns_active_and_inactive(self, db_session: AsyncSession, seed_banners):
        """Admin list includes inactive banners."""
        result = await banner_service.list_banners(db_session)
        assert result.total == 4
        assert len(result.items) == 4
        assert {item.title for item in result.items} == {
            "Banner 0",
            "Banner 1",
            "Banner 2",
            "Inactive",
        }

    @pytest.mark.asyncio
    async def test_filter_by_is_active(self, db_session: AsyncSession, seed_banners):
        """is_active filter narrows the list."""
        inactive = await banner_service.list_banners(db_session, is_active=False)
        assert inactive.total == 1
        assert inactive.items[0].title == "Inactive"

        active = await banner_service.list_banners(db_session, is_active=True)
        assert active.total == 3

    @pytest.mark.asyncio
    async def test_keyword_matches_title_or_subtitle(self, db_session: AsyncSession, seed_banners):
        """Keyword matches title and subtitle."""
        by_title = await banner_service.list_banners(db_session, keyword="Banner 1")
        assert by_title.total == 1
        assert by_title.items[0].title == "Banner 1"

        by_subtitle = await banner_service.list_banners(db_session, keyword="Subtitle 2")
        assert by_subtitle.total == 1
        assert by_subtitle.items[0].subtitle == "Subtitle 2"

    @pytest.mark.asyncio
    async def test_pagination(self, db_session: AsyncSession, seed_banners):
        """Pagination returns the requested slice with stable ordering."""
        result = await banner_service.list_banners(db_session, page=2, page_size=2)
        assert result.total == 4
        assert result.page == 2
        assert result.page_size == 2
        assert len(result.items) == 2

    @pytest.mark.asyncio
    async def test_order_by_sort_order_then_id(self, db_session: AsyncSession, seed_banners):
        """Ordering is sort_order asc, then id asc."""
        result = await banner_service.list_banners(db_session)
        sort_orders = [item.sort_order for item in result.items]
        assert sort_orders == sorted(sort_orders)
        zero_sort_ids = [item.id for item in result.items if item.sort_order == 0]
        assert zero_sort_ids == sorted(zero_sort_ids)


# ---------------------------------------------------------------------------
# create / update / delete
# ---------------------------------------------------------------------------


class TestBannerMutations:
    @pytest.mark.asyncio
    async def test_create_banner(self, db_session: AsyncSession):
        """Creating a banner persists it and returns defaults."""
        banner = await banner_service.create_banner(
            db_session,
            {
                "image_url": "https://example.com/new.jpg",
                "title": "New Banner",
                "link_type": "none",
                "sort_order": 5,
                "is_active": True,
            },
        )
        assert banner.id is not None
        assert banner.title == "New Banner"
        assert banner.is_active is True

        stored = await banner_service.get_banner_by_id(db_session, banner.id)
        assert stored is not None
        assert stored.image_url == "https://example.com/new.jpg"

    @pytest.mark.asyncio
    async def test_update_banner(self, db_session: AsyncSession, seed_banners):
        """Updating a banner only changes the given fields."""
        admin_list = await banner_service.list_banners(db_session)
        target = next(item for item in admin_list.items if item.title == "Banner 0")
        banner = await banner_service.get_banner_by_id(db_session, target.id)

        updated = await banner_service.update_banner(
            db_session, banner, {"title": "新标题", "sort_order": 9}
        )
        assert updated.title == "新标题"
        assert updated.sort_order == 9
        assert updated.subtitle == "Subtitle 0"

    @pytest.mark.asyncio
    async def test_update_banner_status(self, db_session: AsyncSession, seed_banners):
        """Status update toggles is_active."""
        admin_list = await banner_service.list_banners(db_session)
        target = next(item for item in admin_list.items if item.title == "Banner 1")
        banner = await banner_service.get_banner_by_id(db_session, target.id)

        updated = await banner_service.update_banner(db_session, banner, {"is_active": False})
        assert updated.is_active is False

        active = await banner_service.list_active_banners(db_session)
        assert all(item.id != target.id for item in active)

    @pytest.mark.asyncio
    async def test_delete_banner(self, db_session: AsyncSession, seed_banners):
        """Deleting a banner removes it from storage."""
        admin_list = await banner_service.list_banners(db_session)
        target = next(item for item in admin_list.items if item.title == "Banner 2")
        banner = await banner_service.get_banner_by_id(db_session, target.id)

        await banner_service.delete_banner(db_session, banner)

        assert await banner_service.get_banner_by_id(db_session, target.id) is None
        remaining = await banner_service.list_banners(db_session)
        assert remaining.total == 3
