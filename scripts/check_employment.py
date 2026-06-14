from sqlalchemy import create_engine, text

engine = create_engine("postgresql://find_university:find_university_dev@localhost:5432/find_university")
with engine.connect() as conn:
    print("=== 就业数据概览 ===")
    for row in conn.execute(text("SELECT COUNT(*), COUNT(DISTINCT university_id), COUNT(DISTINCT major_code) FROM employments")).fetchall():
        print(f"  总记录: {row[0]}, 覆盖 {row[1]} 所大学, {row[2]} 个专业")

    print()
    print("=== 覆盖的大学 ===")
    for row in conn.execute(text(
        "SELECT u.name, COUNT(*) AS cnt FROM employments e "
        "JOIN universities u ON e.university_id=u.id "
        "GROUP BY u.name ORDER BY cnt DESC"
    )).fetchall():
        print(f"  {row[0]:12s} {row[1]} 个专业")

    print()
    print("=== 就业率 Top 10 ===")
    for row in conn.execute(text(
        "SELECT u.name, m.name, e.employment_rate, e.avg_salary "
        "FROM employments e "
        "JOIN universities u ON e.university_id=u.id "
        "JOIN majors m ON e.major_code=m.code "
        "ORDER BY e.employment_rate DESC LIMIT 10"
    )).fetchall():
        print(f"  {row[0]:10s} {row[1]:20s} 就业率 {row[2]}%  薪资 {row[3]}元/月")

    print()
    print("=== 薪资 Top 10 ===")
    for row in conn.execute(text(
        "SELECT u.name, m.name, e.avg_salary, e.employment_rate "
        "FROM employments e "
        "JOIN universities u ON e.university_id=u.id "
        "JOIN majors m ON e.major_code=m.code "
        "ORDER BY e.avg_salary DESC LIMIT 10"
    )).fetchall():
        print(f"  {row[0]:10s} {row[1]:20s} 薪资 {row[2]}元/月  就业率 {row[3]}%")
