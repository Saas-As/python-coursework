#!/usr/bin/env python3
"""Проверка подключения к PostgreSQL."""

from sqlalchemy import text
from app.db import get_engine, get_session, Program, Run


def main() -> None:
    engine = get_engine()
    with engine.connect() as conn:
        version = conn.execute(text("SELECT version()")).scalar()
        print("Connected to PostgreSQL")
        print(f"  {version}")

    with get_session() as session:
        programs = session.query(Program).count()
        runs = session.query(Run).count()
        print(f"Programs: {programs}, Runs: {runs}")


if __name__ == "__main__":
    main()
