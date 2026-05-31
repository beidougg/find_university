from sqlalchemy import create_engine, text

engine = create_engine("postgresql://find_university:find_university_dev@localhost:5432/find_university")
with engine.connect() as conn:
    print("=== 按办学层次 ===")
    for row in conn.execute(text("SELECT level, COUNT(*) FROM universities GROUP BY level ORDER BY COUNT(*) DESC")):
        print(f"  {row[0]:25s} {row[1]:5d}")
    print()
    print("=== 按学校类型 ===")
    for row in conn.execute(text("SELECT type, COUNT(*) FROM universities GROUP BY type ORDER BY COUNT(*) DESC")):
        print(f"  {row[0]:15s} {row[1]:5d}")
    print()
    print("=== 样本数据 ===")
    for row in conn.execute(text("SELECT name, province, city, level, type FROM universities LIMIT 5")):
        print(f"  {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")
