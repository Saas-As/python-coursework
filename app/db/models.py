"""
Модели БД для симулятора машины Минского.

Program  — сохранённая программа (набор инструкций)
Run      — один запуск программы (вход, выход, шаги, статус)
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Program(Base):
    """Сохранённая программа машины Минского."""

    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Список инструкций в JSON, например:
    # [{"op": "DEC", "reg": 1, "next": 1, "zero": 3}, {"op": "INC", "reg": 0, "next": 2}, ...]
    instructions: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)

    num_registers: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    runs: Mapped[list["Run"]] = relationship(
        "Run", back_populates="program", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Program id={self.id} name={self.name!r}>"


class Run(Base):
    """Один запуск программы."""

    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    program_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("programs.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Входные / выходные регистры
    input_registers: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    output_registers: Mapped[Optional[list[int]]] = mapped_column(JSON, nullable=True)

    steps: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    program: Mapped[Optional["Program"]] = relationship("Program", back_populates="runs")

    def __repr__(self) -> str:
        return f"<Run id={self.id} program_id={self.program_id} success={self.success}>"
