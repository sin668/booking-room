"""Admin banner API tests: CRUD, status toggle, permissions."""

import uuid

import pytest
from httpx import AsyncClient

from app.api.dependencies import AdminContext, get_current_admin
from app.main import app

SUPER_ADMIN = uuid.uuid4()
NORMAL_ADMIN = uuid.uuid4()


def as_admin(context: AdminContext | None):
    app.dependency_overrides[get_current_admin] = lambda: context


def super_admin_ctx() -> AdminContext:
    return AdminContext(
        admin_id=SUPER_ADMIN,
        username="super",
        is_super_admin=True,
        permission_codes=set(),
        menu_ids=set(),
    )


def admin_ctx(permissions: set[str]) -> AdminContext:
    return AdminContext(
        admin_id=NORMAL_ADMIN,
        username="operator",
        is_super_admin=False,
        permission_codes=permissions,
        menu_ids=set(),
    )


BANNER_PAYLOAD = {
    "image_url": "https://cdn.example.com/banner.jpg",
    "title": "轮播图标题",
    "subtitle": "副标题",
    "cta_text": "立即领取",
    "link_type": "page",
    "link_value": "/pages-sub/recharge/index",
    "sort_order": 3,
    "is_active": True,
}


class TestAdminBannerCrud:
    @pytest.mark.asyncio
    async def test_crud_lifecycle(self, client: AsyncClient):
        as_admin(super_admin_ctx())

        created = await client.post("/api/v1/admin/banners", json=BANNER_PAYLOAD)
        assert created.status_code == 201
        body = created.json()
        banner_id = body["id"]
        assert body["title"] == "轮播图标题"
        assert body["is_active"] is True
        assert "created_at" in body and "updated_at" in body

        listed = await client.get("/api/v1/admin/banners")
        assert listed.status_code == 200
        data = listed.json()
        assert data["total"] == 1
        assert data["items"][0]["id"] == banner_id

        updated = await client.put(
            f"/api/v1/admin/banners/{banner_id}", json={"title": "新标题", "sort_order": 9}
        )
        assert updated.status_code == 200
        assert updated.json()["title"] == "新标题"
        assert updated.json()["sort_order"] == 9
        assert updated.json()["subtitle"] == "副标题"

        offline = await client.patch(
            f"/api/v1/admin/banners/{banner_id}/status", json={"is_active": False}
        )
        assert offline.status_code == 200
        assert offline.json()["is_active"] is False

        client_side = await client.get("/api/v1/banners")
        assert client_side.status_code == 200
        assert client_side.json() == []

        deleted = await client.delete(f"/api/v1/admin/banners/{banner_id}")
        assert deleted.status_code == 204
        assert (await client.get("/api/v1/admin/banners")).json()["total"] == 0

    @pytest.mark.asyncio
    async def test_create_missing_required_fields(self, client: AsyncClient):
        as_admin(super_admin_ctx())
        resp = await client.post("/api/v1/admin/banners", json={"title": "缺图片"})
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_create_invalid_link_type(self, client: AsyncClient):
        as_admin(super_admin_ctx())
        for legacy_type in ("invalid", "room", "claim_new_user_coupon"):
            resp = await client.post(
                "/api/v1/admin/banners",
                json={**BANNER_PAYLOAD, "link_type": legacy_type},
            )
            assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_create_claim_coupon_banner(self, client: AsyncClient):
        as_admin(super_admin_ctx())
        resp = await client.post(
            "/api/v1/admin/banners",
            json={**BANNER_PAYLOAD, "link_type": "claim_coupon", "link_value": "12"},
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["link_type"] == "claim_coupon"
        assert body["link_value"] == "12"

    @pytest.mark.asyncio
    async def test_not_found(self, client: AsyncClient):
        as_admin(super_admin_ctx())
        assert (await client.put("/api/v1/admin/banners/999", json={"title": "x"})).status_code == 404
        assert (await client.delete("/api/v1/admin/banners/999")).status_code == 404


class TestAdminBannerPermission:
    @pytest.mark.asyncio
    async def test_forbidden_without_permission(self, client: AsyncClient):
        as_admin(admin_ctx(set()))
        assert (await client.get("/api/v1/admin/banners")).status_code == 403
        assert (await client.post("/api/v1/admin/banners", json=BANNER_PAYLOAD)).status_code == 403

    @pytest.mark.asyncio
    async def test_allowed_with_permission(self, client: AsyncClient):
        as_admin(admin_ctx({"banner:view"}))
        assert (await client.get("/api/v1/admin/banners")).status_code == 200
        assert (await client.post("/api/v1/admin/banners", json=BANNER_PAYLOAD)).status_code == 403
