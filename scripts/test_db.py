from sqlalchemy import create_engine, text

engine = create_engine("postgresql://find_university:find_university_dev@localhost:5432/find_university")
with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print("PostgreSQL 连接成功:", result.fetchone())
