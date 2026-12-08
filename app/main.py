"""FastAPI: список программ, страница программы, запуск, история."""
from __future__ import annotations
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .db import get_session, init_db
from .db.models import Program, Run
from . import crud, service


BASE_DIR = Path(__file__).parent

app = FastAPI(title="Minsky Machine Simulator")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


# ----------------------------- HTML -----------------------------

@app.get("/", response_class=HTMLResponse)
def index(request: Request, session: Session = Depends(get_session)):
    programs = crud.list_programs(session)
    runs = crud.list_runs(session, limit=10)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"programs": programs, "runs": runs},
    )


@app.get("/programs/{program_id}", response_class=HTMLResponse)
def program_page(
    program_id: int, request: Request, session: Session = Depends(get_session)
):
    program = crud.get_program(session, program_id)
    if not program:
        raise HTTPException(404, "Program not found")
    runs = crud.list_runs(session, program_id=program_id, limit=20)
    return templates.TemplateResponse(
        request=request,
        name="program.html",
        context={"program": program, "runs": runs},
    )


@app.post("/programs/{program_id}/run")
def run_program_form(
    program_id: int,
    session: Session = Depends(get_session),
    registers: str = Form(...),
):
    program = crud.get_program(session, program_id)
    if not program:
        raise HTTPException(404, "Program not found")
    try:
        initial = [int(x.strip()) for x in registers.split(",") if x.strip()]
    except ValueError:
        raise HTTPException(400, "Регистры должны быть числами через запятую")
    service.run_program(session, program, initial)
    session.commit()
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


# ----------------------------- JSON API -----------------------------

@app.get("/api/programs")
def api_list_programs(session: Session = Depends(get_session)):
    return [
        {"id": p.id, "name": p.name, "description": p.description,
         "num_registers": p.num_registers, "instructions": p.instructions}
        for p in crud.list_programs(session)
    ]


@app.post("/api/programs/{program_id}/run")
def api_run_program(
    program_id: int,
    initial_registers: list[int],
    session: Session = Depends(get_session),
):
    program = crud.get_program(session, program_id)
    if not program:
        raise HTTPException(404, "Program not found")
    run = service.run_program(session, program, initial_registers)
    session.commit()
    return {
        "id": run.id,
        "input_registers": run.input_registers,
        "output_registers": run.output_registers,
        "steps": run.steps,
        "success": run.success,
        "error_message": run.error_message,
    }