"""
Подключение к PostgreSQL через SQLAlchemy 2.x + psycopg3.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session

load_dotenv()

# На Windows иногда помогает явно задать кодировку клиента
os.environ.setdefault("PGCLIENTENCODING", "UTF8")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://minsky:minsky_secret@localhost:5433/minsky",
)

_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def get_engine() -> Engine:
    global _engine, _SessionLocal
    if _engine is None:
        _engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            echo=os.getenv("SQL_ECHO", "0") == "1",
        )
        _SessionLocal = sessionmaker(
            bind=_engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    get_engine()
    assert _SessionLocal is not None
    return _SessionLocal

def get_session() -> Generator[Session, None, None]:
    """Контекстный менеджер для сессии."""
    factory = get_session_factory()
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Создать все таблицы (для разработки / первого запуска)."""
    from .models import Base

    engine = get_engine()
    # Сначала проверяем, что БД вообще отвечает
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    Base.metadata.create_all(bind=engine)
