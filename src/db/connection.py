from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session

from config.settings import DATABASE_URL

engine: Engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,
)

SessionLocal: sessionmaker[Session] = sessionmaker(bind=engine)


def get_session() -> Session:
    return SessionLocal()
