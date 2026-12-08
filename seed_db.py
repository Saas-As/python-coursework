#!/usr/bin/env python3
"""
Заполнение БД стандартными программами (Сложение, Вычитание, Умножение).
Запуск: python seed_db.py
"""

from app.db import get_session, init_db
from app.db.models import Program
from app.db.session import get_session_factory


ADDITION_CODE = [
    {"op": "DEC", "reg": 1, "nonzero": 1, "zero": 3},
    {"op": "INC", "reg": 0, "next": 2},
    {"op": "JUMP", "target": 0},
    {"op": "HALT"},
]

SUBTRACTION_CODE = [
    {"op": "DEC", "reg": 1, "nonzero": 1, "zero": 3},
    {"op": "DEC", "reg": 0, "nonzero": 2, "zero": 2},
    {"op": "JUMP", "target": 0},
    {"op": "HALT"},
]

MULTIPLICATION_CODE = [
    {"op": "DEC", "reg": 1, "nonzero": 1, "zero": 8},
    {"op": "DEC", "reg": 0, "nonzero": 2, "zero": 4},
    {"op": "INC", "reg": 2, "next": 3},
    {"op": "JUMP", "target": 1},
    {"op": "DEC", "reg": 2, "nonzero": 5, "zero": 0},
    {"op": "INC", "reg": 3, "next": 6},
    {"op": "INC", "reg": 0, "next": 7},
    {"op": "JUMP", "target": 4},
    {"op": "DEC", "reg": 0, "nonzero": 8, "zero": 9},
    {"op": "DEC", "reg": 3, "nonzero": 10, "zero": 12},
    {"op": "INC", "reg": 0, "next": 11},
    {"op": "JUMP", "target": 9},
    {"op": "HALT"},
]


def seed():
    print("Инициализация БД...")
    init_db()

        # Получаем фабрику сессий и создаём сессию вручную
    from app.db.session import get_session_factory
    SessionLocal = get_session_factory()
    session = SessionLocal()
    
    try:
        # Проверяем, не заполнено ли уже
        existing = session.query(Program).count()
        if existing > 0:
            print(f"БД уже содержит {existing} программ. Пропускаем заполнение.")
            return

        programs = [
            Program(
                name="Сложение",
                description="r0 := r0 + r1",
                num_registers=2,
                instructions=ADDITION_CODE,
            ),
            Program(
                name="Вычитание",
                description="r0 := max(0, r0 - r1)",
                num_registers=2,
                instructions=SUBTRACTION_CODE,
            ),
            Program(
                name="Умножение",
                description="r0 := r0 * r1 (использует r2, r3)",
                num_registers=4,
                instructions=MULTIPLICATION_CODE,
            ),
        ]
        session.add_all(programs)
        session.commit()
        print(f"Добавлено {len(programs)} программ: Сложение, Вычитание, Умножение.")
    finally:
        session.close()


if __name__ == "__main__":
    seed()