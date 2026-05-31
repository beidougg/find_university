from datetime import datetime

from sqlalchemy import String, Boolean, Text, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class University(Base):
    __tablename__ = "universities"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    short_name: Mapped[str | None] = mapped_column(String(50))
    english_name: Mapped[str | None] = mapped_column(String(200))
    province: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(50))
    level: Mapped[str] = mapped_column(String(20))
    type: Mapped[str | None] = mapped_column(String(30))
    governing_body: Mapped[str | None] = mapped_column(String(50))
    website: Mapped[str | None] = mapped_column(String(200))
    admission_site: Mapped[str | None] = mapped_column(String(200))
    is_undergraduate: Mapped[bool] = mapped_column(Boolean, default=True)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index("idx_universities_level", "level"),
        Index("idx_universities_province", "province"),
        Index("idx_universities_city", "city"),
        Index("idx_universities_type", "type"),
    )
