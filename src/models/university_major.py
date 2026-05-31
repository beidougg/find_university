from datetime import datetime

from sqlalchemy import String, Integer, Boolean, Text, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class UniversityMajor(Base):
    __tablename__ = "university_majors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    university_id: Mapped[int] = mapped_column(ForeignKey("universities.id", ondelete="CASCADE"))
    major_code: Mapped[str] = mapped_column(String(6), ForeignKey("majors.code", ondelete="CASCADE"))
    degree_level: Mapped[str] = mapped_column(String(10), default="本科")
    established_year: Mapped[int | None] = mapped_column(Integer)
    is_key_discipline: Mapped[bool] = mapped_column(Boolean, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_double_first: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        UniqueConstraint("university_id", "major_code", "degree_level"),
        Index("idx_um_university", "university_id"),
        Index("idx_um_major", "major_code"),
        Index("idx_um_double_first", "is_double_first"),
    )
