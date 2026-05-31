from datetime import datetime

from sqlalchemy import String, Integer, Numeric, Text, ForeignKey, UniqueConstraint, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Employment(Base):
    __tablename__ = "employments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    university_id: Mapped[int] = mapped_column(ForeignKey("universities.id", ondelete="CASCADE"))
    major_code: Mapped[str] = mapped_column(String(6), ForeignKey("majors.code", ondelete="CASCADE"))
    year: Mapped[int] = mapped_column(Integer)
    total_graduates: Mapped[int | None] = mapped_column(Integer)
    employment_rate: Mapped[float | None] = mapped_column(Numeric(5, 2))
    postgraduate_rate: Mapped[float | None] = mapped_column(Numeric(5, 2))
    abroad_rate: Mapped[float | None] = mapped_column(Numeric(5, 2))
    avg_salary: Mapped[int | None] = mapped_column(Integer)
    median_salary: Mapped[int | None] = mapped_column(Integer)
    top_industries: Mapped[dict | None] = mapped_column(JSONB)
    top_cities: Mapped[dict | None] = mapped_column(JSONB)
    major_relevance: Mapped[float | None] = mapped_column(Numeric(5, 2))
    source_url: Mapped[str | None] = mapped_column(String(500))
    data_quality: Mapped[str] = mapped_column(String(20), default="official")
    notes: Mapped[str | None] = mapped_column(Text)
    collected_at: Mapped[datetime] = mapped_column(default=datetime.now)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("university_id", "major_code", "year"),
        CheckConstraint("employment_rate >= 0 AND employment_rate <= 100"),
        CheckConstraint("postgraduate_rate >= 0 AND postgraduate_rate <= 100"),
        CheckConstraint("abroad_rate >= 0 AND abroad_rate <= 100"),
        Index("idx_emp_year", "year"),
        Index("idx_emp_university", "university_id"),
        Index("idx_emp_major", "major_code"),
        Index("idx_emp_rate", "employment_rate"),
        Index("idx_emp_salary", "avg_salary"),
        Index("idx_emp_um_year", "university_id", "major_code", "year"),
        Index("idx_emp_major_year_rate", "major_code", "year", "employment_rate"),
    )
