"""Pydantic-схемы для API и валидации."""
from __future__ import annotations
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class InstructionSchema(BaseModel):
    op: str = Field(..., description="INC | DEC | JUMP | HALT")
    reg: Optional[int] = None
    next: Optional[int] = None
    nonzero: Optional[int] = None
    zero: Optional[int] = None
    target: Optional[int] = None


class ProgramCreate(BaseModel):
    name: str
    description: Optional[str] = None
    num_registers: int = 2
    instructions: list[InstructionSchema]


class ProgramOut(ProgramCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RunOut(BaseModel):
    id: int
    program_id: Optional[int]
    input_registers: list[int]
    output_registers: Optional[list[int]]
    steps: int
    success: bool
    error_message: Optional[str]
    started_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


class RunRequest(BaseModel):
    initial_registers: list[int]