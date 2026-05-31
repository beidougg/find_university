from datetime import datetime

from sqlalchemy import String, Integer, Text, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Industry(Base):
    __tablename__ = "industries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    growth_trend: Mapped[str] = mapped_column(String(20))
    avg_salary_range: Mapped[str | None] = mapped_column(String(50))
    talent_gap: Mapped[str | None] = mapped_column(String(20))
    related_majors: Mapped[dict | None] = mapped_column(JSONB)
    year: Mapped[int] = mapped_column(Integer)
    description: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("name", "year"),
        Index("idx_industry_trend", "growth_trend"),
        Index("idx_industry_year", "year"),
    )
