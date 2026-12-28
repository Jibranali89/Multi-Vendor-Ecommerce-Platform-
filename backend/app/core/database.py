"""Database engine + session. Every request gets its own session via get_db()."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """All models inherit from this."""


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
