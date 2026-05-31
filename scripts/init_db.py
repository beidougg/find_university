import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.db.connection import engine
from src.models.base import Base
from src.models import DisciplineCategory


def init_database():
    Base.metadata.create_all(engine)

    from src.db.connection import SessionLocal
    session = SessionLocal()
    try:
        existing = session.query(DisciplineCategory).count()
        if existing == 0:
            categories = [
                ("01", "哲学"), ("02", "经济学"), ("03", "法学"),
                ("04", "教育学"), ("05", "文学"), ("06", "历史学"),
                ("07", "理学"), ("08", "工学"), ("09", "农学"),
                ("10", "医学"), ("11", "军事学"), ("12", "管理学"),
                ("13", "艺术学"), ("14", "交叉学科"),
            ]
            for code, name in categories:
                session.add(DisciplineCategory(code=code, name=name))
            session.commit()
            print(f"已插入 {len(categories)} 个学科门类")
        else:
            print(f"学科门类已存在 ({existing} 条)")
    finally:
        session.close()

    print("数据库初始化完成")


if __name__ == "__main__":
    init_database()
