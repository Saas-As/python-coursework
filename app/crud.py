"""CRUD-обёртки над SQLAlchemy-сессией."""
from __future__ import annotations
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db.models import Program, Run


def create_program(session: Session, data: dict) -> Program:
    prog = Program(**data)
    session.add(prog)
    session.flush()
    return prog


def get_program(session: Session, program_id: int) -> Optional[Program]:
    return session.get(Program, program_id)


def list_programs(session: Session) -> list[Program]:
    return list(session.scalars(select(Program).order_by(Program.id)))


def delete_program(session: Session, program_id: int) -> bool:
    prog = session.get(Program, program_id)
    if not prog:
        return False
    session.delete(prog)
    return True


def create_run(session: Session, **kwargs) -> Run:
    run = Run(**kwargs)
    session.add(run)
    session.flush()
    return run


def list_runs(session: Session, program_id: Optional[int] = None, limit: int = 50) -> list[Run]:
    q = select(Run).order_by(Run.started_at.desc()).limit(limit)
    if program_id is not None:
        q = q.where(Run.program_id == program_id)
    return list(session.scalars(q))