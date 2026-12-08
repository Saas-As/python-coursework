#!/usr/bin/env python3
"""Создать таблицы в PostgreSQL."""

from __future__ import annotations

import sys


def main() -> None:
    print("Creating tables...")
    try:
        from app.db import init_db

        init_db()
        print("Done.")
    except Exception as exc:
        print("\n[ERROR] Не удалось подключиться к PostgreSQL / создать таблицы.")
        print(f"  {type(exc).__name__}: {exc}")
        print(
            "\nПроверь:\n"
            "  1) docker compose up -d\n"
            "  2) docker compose ps   (должен быть healthy)\n"
            "  3) файл .env (DATABASE_URL с postgresql+psycopg://...)\n"
            "  4) pip install -r requirements.txt  (нужен пакет psycopg, не psycopg2)\n"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
