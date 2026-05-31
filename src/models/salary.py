from datetime import datetime

from sqlalchemy import String, Integer, Numeric, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Salary(Base):
    __tablename__ = "salaries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    year: Mapped[int] = mapped_column(Integer)
    industry_name: Mapped[str] = mapped_column(String(100))
    major_category: Mapped[str | None] = mapped_column(String(100))
    avg_monthly_salary: Mapped[int | None] = mapped_column(Integer)
    median_monthly_salary: Mapped[int | None] = mapped_column(Integer)
    salary_growth_rate: Mapped[float | None] = mapped_column(Numeric(5, 2))
    sample_size: Mapped[int | None] = mapped_column(Integer)
    source: Mapped[str | None] = mapped_column(String(200))
    source_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("year", "industry_name", "major_category"),
        Index("idx_salary_year", "year"),
        Index("idx_salary_industry", "industry_name"),
    )
