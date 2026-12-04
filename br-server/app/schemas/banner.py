from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

BannerLinkType = Literal["none", "page", "room", "url", "claim_new_user_coupon"]


class BannerResponse(BaseModel):
    id: int
    image_url: str
    title: str
    subtitle: str | None
    cta_text: str | None
    link_type: str
    link_value: str | None
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class BannerAdminResponse(BaseModel):
    id: int
    image_url: str
    title: str
    subtitle: str | None
    cta_text: str | None
    link_type: str
    link_value: str | None
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BannerCreate(BaseModel):
    image_url: str = Field(min_length=1, max_length=512)
    title: str = Field(min_length=1, max_length=100)
    subtitle: str | None = Field(default=None, max_length=200)
    cta_text: str | None = Field(default=None, max_length=50)
    link_type: BannerLinkType = "none"
    link_value: str | None = Field(default=None, max_length=512)
    sort_order: int = 0
    is_active: bool = True


class BannerUpdate(BaseModel):
    image_url: str | None = Field(default=None, min_length=1, max_length=512)
    title: str | None = Field(default=None, min_length=1, max_length=100)
    subtitle: str | None = Field(default=None, max_length=200)
    cta_text: str | None = Field(default=None, max_length=50)
    link_type: BannerLinkType | None = None
    link_value: str | None = Field(default=None, max_length=512)
    sort_order: int | None = None
    is_active: bool | None = None


class BannerStatusUpdate(BaseModel):
    is_active: bool


class BannerListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[BannerAdminResponse]
