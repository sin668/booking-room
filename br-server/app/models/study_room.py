from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.city import City


class StudyRoom(Base):
    __tablename__ = "study_rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    cover_image: Mapped[str | None] = mapped_column(String(512), nullable=True)
    environment_images: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="环境图片 URL 列表，最多 5 张"
    )
    tags: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="学习室标签列表，最多 4 个"
    )
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    city_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("cities.id"), nullable=True
    )
    business_hours: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False)
    room_type: Mapped[str] = mapped_column(String(20), default="study", nullable=False)
    classroom_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, comment="培训教室数量（培训室/综合室配置）"
    )
    class_capacity: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="小班容量（培训室/综合室配置），如 8-12"
    )
    min_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    rating: Mapped[float] = mapped_column(Numeric(3, 1), default=0.0, nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    city: Mapped["City"] = relationship(lazy="selectin")
