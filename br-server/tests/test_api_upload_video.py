"""Integration tests for lesson video upload endpoint (TDD)."""

import io

import pytest
from httpx import AsyncClient

from app.core.config import settings

ADMIN_TOKEN = "test-admin-token"
# MP4 容器头：4 字节 box 长度 + 'ftyp'
MP4_BYTES = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom" + b"\x00" * 64


class TestVideoUploadAPI:
    @pytest.mark.asyncio
    async def test_admin_upload_video(self, client: AsyncClient, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("lesson.mp4", io.BytesIO(MP4_BYTES), "video/mp4")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 200
        data = resp.json()
        assert data["url"].startswith("/uploads/videos/course-video/")
        assert data["url"].endswith(".mp4")
        assert data["object_key"].startswith("videos/course-video/")
        assert data["size"] == len(MP4_BYTES)
        assert data["content_type"] == "video/mp4"

    @pytest.mark.asyncio
    async def test_admin_upload_mov_with_moov_header(
        self, client: AsyncClient, tmp_path, monkeypatch
    ):
        """QuickTime 文件以 moov box 开头时也应接受。"""
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        mov_bytes = b"\x00\x00\x00\x08moov" + b"\x00" * 64
        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("lesson.mov", io.BytesIO(mov_bytes), "video/quicktime")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 200
        assert resp.json()["url"].endswith(".mov")

    @pytest.mark.asyncio
    async def test_video_endpoint_rejects_image(self, client: AsyncClient, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("photo.png", io.BytesIO(b"\x89PNG\r\n\x1a\nfake"), "image/png")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 422
        assert "视频" in resp.json()["detail"]

    @pytest.mark.asyncio
    async def test_image_endpoint_rejects_video(self, client: AsyncClient, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        resp = await client.post(
            "/api/v1/admin/upload",
            files={"file": ("lesson.mp4", io.BytesIO(MP4_BYTES), "video/mp4")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 422
        assert "图片" in resp.json()["detail"]

    @pytest.mark.asyncio
    async def test_video_endpoint_rejects_unsupported_format(
        self, client: AsyncClient, tmp_path, monkeypatch
    ):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("lesson.avi", io.BytesIO(b"RIFF....AVI "), "video/x-msvideo")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 422
        assert "视频" in resp.json()["detail"]

    @pytest.mark.asyncio
    async def test_video_endpoint_rejects_fake_content(
        self, client: AsyncClient, tmp_path, monkeypatch
    ):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")

        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("lesson.mp4", io.BytesIO(b"#!/bin/sh\necho hi\n"), "video/mp4")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 422
        assert "视频" in resp.json()["detail"]

    @pytest.mark.asyncio
    async def test_video_endpoint_rejects_oversize(
        self, client: AsyncClient, tmp_path, monkeypatch
    ):
        import app.services.upload_service as upload_service

        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(settings, "UPLOAD_STORAGE_DRIVER", "local")
        monkeypatch.setattr(upload_service, "VIDEO_MAX_SIZE", 1024)

        big = MP4_BYTES + b"\x00" * 2048
        resp = await client.post(
            "/api/v1/admin/upload/video",
            files={"file": ("lesson.mp4", io.BytesIO(big), "video/mp4")},
            headers={"X-Admin-Token": ADMIN_TOKEN},
        )

        assert resp.status_code == 422
        assert "大小" in resp.json()["detail"]
