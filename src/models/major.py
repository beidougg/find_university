from datetime import datetime

from sqlalchemy import String, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Major(Base):
    __tablename__ = "majors"

    code: Mapped[str] = mapped_column(String(6), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    category_code: Mapped[str] = mapped_column(String(2), ForeignKey("discipline_categories.code"))
    level: Mapped[str] = mapped_column(String(10))
    parent_code: Mapped[str | None] = mapped_column(String(6))
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    __table_args__ = (
        Index("idx_majors_category", "category_code"),
        Index("idx_majors_name", "name"),
        Index("idx_majors_parent", "parent_code"),
    )
