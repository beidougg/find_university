from sqlalchemy import create_engine, text

engine = create_engine("postgresql://find_university:find_university_dev@localhost:5432/find_university")
with engine.connect() as conn:
    result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename"))
    for row in result:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {row[0]}")).fetchone()
        print(f"  {row[0]:30s} {count[0]:5d} rows")
