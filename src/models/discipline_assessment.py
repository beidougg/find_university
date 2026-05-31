from datetime import datetime

from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class DisciplineAssessment(Base):
    __tablename__ = "discipline_assessments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    university_id: Mapped[int] = mapped_column(ForeignKey("universities.id", ondelete="CASCADE"))
    major_code: Mapped[str] = mapped_column(String(6), ForeignKey("majors.code", ondelete="CASCADE"))
    assessment_round: Mapped[int] = mapped_column(Integer)
    grade: Mapped[str] = mapped_column(String(3))
    assessment_year: Mapped[int] = mapped_column(Integer)
    source_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("university_id", "major_code", "assessment_round"),
        Index("idx_da_university", "university_id"),
        Index("idx_da_major", "major_code"),
        Index("idx_da_grade", "grade"),
    )
