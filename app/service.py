"""Бизнес-логика: запуск программы из БД на машине Минского."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from minsky_machine import MinskyMachine, OpType, Instruction
from .db.models import Program, Run
from . import crud


OP_MAP = {
    "INC": OpType.INC,
    "DEC": OpType.DEC,
    "JUMP": OpType.JUMP,
    "HALT": OpType.HALT,
}


def _build_machine(program: Program) -> MinskyMachine:
    """Собрать MinskyMachine из сохранённого JSON-описания."""
    m = MinskyMachine(num_registers=program.num_registers, name=program.name)
    for item in program.instructions:
        op = OP_MAP[item["op"].upper()]
        if op == OpType.INC:
            m.add_inc(item["reg"], item["next"])
        elif op == OpType.DEC:
            m.add_dec(item["reg"], item["nonzero"], item["zero"])
        elif op == OpType.JUMP:
            m.add_jump(item["target"])
        elif op == OpType.HALT:
            m.add_halt()
    return m


def run_program(
    session: Session,
    program: Program,
    initial_registers: list[int],
) -> Run:
    """Запустить программу и сохранить результат в runs."""
    machine = _build_machine(program)
    started = datetime.now(timezone.utc)

    success = True
    error_message = None
    output = None

    try:
        output = machine.run(initial_registers)
    except RuntimeError as exc:
        success = False
        error_message = str(exc)
        output = machine.registers.copy()

    finished = datetime.now(timezone.utc)

    return crud.create_run(
        session,
        program_id=program.id,
        input_registers=list(initial_registers),
        output_registers=output,
        steps=machine.steps,
        success=success,
        error_message=error_message,
        started_at=started,
        finished_at=finished,
    )