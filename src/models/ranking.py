from datetime import datetime

from sqlalchemy import String, Integer, Numeric, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Ranking(Base):
    __tablename__ = "rankings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    university_id: Mapped[int] = mapped_column(ForeignKey("universities.id", ondelete="CASCADE"))
    year: Mapped[int] = mapped_column(Integer)
    source: Mapped[str] = mapped_column(String(30))
    total_rank: Mapped[int | None] = mapped_column(Integer)
    category_rank: Mapped[int | None] = mapped_column(Integer)
    category_name: Mapped[str | None] = mapped_column(String(50))
    score: Mapped[float | None] = mapped_column(Numeric(10, 2))
    source_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("university_id", "year", "source"),
        Index("idx_rank_year_source", "year", "source"),
        Index("idx_rank_total", "source", "year", "total_rank"),
    )
