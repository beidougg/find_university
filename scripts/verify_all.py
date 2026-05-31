"""验证数据"""
from sqlalchemy import create_engine, text

engine = create_engine("postgresql://find_university:find_university_dev@localhost:5432/find_university")
with engine.connect() as conn:
    print("=== 大学 (按层次) ===")
    for row in conn.execute(text("SELECT level, COUNT(*) FROM universities GROUP BY level ORDER BY COUNT(*) DESC")):
        print(f"  {row[0]:25s} {row[1]:5d}")

    print("\n=== 排名 Top 10 ===")
    for row in conn.execute(text(
        "SELECT r.total_rank, u.name, u.level FROM rankings r "
        "JOIN universities u ON r.university_id = u.id "
        "WHERE r.source='soft_science' ORDER BY r.total_rank LIMIT 10"
    )):
        print(f"  #{row[0]:3d} {row[1]:20s} {row[2]}")

    print("\n=== 采集日志 ===")
    for row in conn.execute(text(
        "SELECT table_name, status, records_count, collected_at FROM data_sources ORDER BY collected_at DESC LIMIT 10"
    )):
        print(f"  {row[0]:20s} {row[1]:10s} {row[2]:5d} rows  {row[3]}")
