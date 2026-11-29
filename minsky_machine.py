#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Симулятор счётчиковой машины Минского (Minsky Counter Machine)

Курсовая работа: «Реализация алгоритма на Счётчиковой машине Минского»

Модель: машина с произвольным количеством счётчиков (регистров).
Инструкции:
    INC  r next          — увеличить счётчик r на 1, перейти на next
    DEC  r nonzero zero  — если r > 0: уменьшить на 1 и перейти на nonzero
                           иначе перейти на zero
    JUMP label           — безусловный переход
    HALT                 — остановка

Конфигурация: (program_counter, registers)
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from enum import Enum, auto


class OpType(Enum):
    INC = auto()
    DEC = auto()
    JUMP = auto()
    HALT = auto()


@dataclass
class Instruction:
    """Одна инструкция машины Минского."""
    op: OpType
    reg: Optional[int] = None
    next_label: Optional[int] = None
    zero_label: Optional[int] = None

    def __str__(self) -> str:
        if self.op == OpType.INC:
            return f"INC  r{self.reg} → {self.next_label}"
        if self.op == OpType.DEC:
            return f"DEC  r{self.reg} → {self.next_label} / {self.zero_label}"
        if self.op == OpType.JUMP:
            return f"JUMP → {self.next_label}"
        return "HALT"


class MinskyMachine:
    """
    Счётчиковая машина Минского.

    Атрибуты
    ----------
    program : list[Instruction]
        Список инструкций (индекс = метка).
    registers : list[int]
        Текущие значения счётчиков.
    pc : int
        Program Counter (текущая метка).
    history : list
        История конфигураций (для трассировки).
    max_steps : int
        Защита от бесконечных циклов.
    """

    def __init__(
        self,
        num_registers: int = 3,
        max_steps: int = 2_000_000,
        name: str = "MinskyMachine",
    ):
        self.program: List[Instruction] = []
        self.registers: List[int] = [0] * num_registers
        self.pc: int = 0
        self.history: List[Tuple[int, List[int]]] = []
        self.max_steps = max_steps
        self.steps = 0
        self.halted = False
        self.name = name

    def reset(self, initial_registers: Optional[List[int]] = None) -> None:
        """Сброс машины. Можно задать начальные значения счётчиков."""
        n = len(self.registers)
        if initial_registers is not None:
            if len(initial_registers) > n:
                self.registers = list(initial_registers)
            else:
                self.registers = list(initial_registers) + [0] * (n - len(initial_registers))
        else:
            self.registers = [0] * n
        self.pc = 0
        self.history.clear()
        self.steps = 0
        self.halted = False

    # ------------------------------------------------------------------
    # Добавление инструкций
    # ------------------------------------------------------------------
    def add_inc(self, reg: int, next_label: int) -> int:
        label = len(self.program)
        self.program.append(Instruction(OpType.INC, reg=reg, next_label=next_label))
        return label

    def add_dec(self, reg: int, nonzero: int, zero: int) -> int:
        label = len(self.program)
        self.program.append(
            Instruction(OpType.DEC, reg=reg, next_label=nonzero, zero_label=zero)
        )
        return label

    def add_jump(self, target: int) -> int:
        label = len(self.program)
        self.program.append(Instruction(OpType.JUMP, next_label=target))
        return label

    def add_halt(self) -> int:
        label = len(self.program)
        self.program.append(Instruction(OpType.HALT))
        return label

    # ------------------------------------------------------------------
    # Выполнение
    # ------------------------------------------------------------------
    def step(self) -> bool:
        """Выполнить одну инструкцию. True — машина ещё работает."""
        if self.halted or self.pc < 0 or self.pc >= len(self.program):
            self.halted = True
            return False

        if self.steps >= self.max_steps:
            raise RuntimeError(
                f"Превышено максимальное число шагов ({self.max_steps}). "
                "Возможен бесконечный цикл."
            )

        self.history.append((self.pc, self.registers.copy()))
        instr = self.program[self.pc]
        self.steps += 1

        if instr.op == OpType.INC:
            self._ensure_reg(instr.reg)
            self.registers[instr.reg] += 1
            self.pc = instr.next_label

        elif instr.op == OpType.DEC:
            self._ensure_reg(instr.reg)
            if self.registers[instr.reg] > 0:
                self.registers[instr.reg] -= 1
                self.pc = instr.next_label
            else:
                self.pc = instr.zero_label

        elif instr.op == OpType.JUMP:
            self.pc = instr.next_label

        elif instr.op == OpType.HALT:
            self.halted = True
            return False

        return True

    def run(
        self,
        initial_registers: Optional[List[int]] = None,
        trace: bool = False,
        max_print_steps: int = 40,
    ) -> List[int]:
        """Запустить машину до остановки. Возвращает финальные регистры."""
        self.reset(initial_registers)

        if trace:
            print(f"=== Запуск «{self.name}» ===")
            print(f"Начальные регистры: {self.registers}")
            print("-" * 60)

        while self.step():
            if trace and self.steps <= max_print_steps:
                prev_pc = self.history[-1][0]
                instr = self.program[prev_pc]
                print(
                    f"шаг {self.steps:4d} | pc={prev_pc:3d} | "
                    f"{str(instr):32s} | regs={self.registers}"
                )

        if trace:
            if self.steps > max_print_steps:
                print(f"... (пропущено {self.steps - max_print_steps} шагов)")
            print("-" * 60)
            print(f"Остановлено после {self.steps} шагов")
            print(f"Финальные регистры: {self.registers}")
            print()

        return self.registers.copy()

    def _ensure_reg(self, idx: int) -> None:
        while len(self.registers) <= idx:
            self.registers.append(0)

    def dump_program(self) -> str:
        lines = [f"Программа «{self.name}» ({len(self.program)} инструкций):"]
        for i, instr in enumerate(self.program):
            lines.append(f"  {i:3d}: {instr}")
        return "\n".join(lines)

    def get_state(self) -> Dict[str, Any]:
        return {
            "pc": self.pc,
            "registers": self.registers.copy(),
            "steps": self.steps,
            "halted": self.halted,
        }


# ======================================================================
# Готовые алгоритмы
# ======================================================================

def build_addition() -> MinskyMachine:
    """
    Сложение: r0 := r0 + r1  (r1 обнуляется)

    Алгоритм:
        while r1 > 0:
            r1 -= 1
            r0 += 1
    """
    m = MinskyMachine(num_registers=2, name="Сложение (r0 += r1)")
    m.add_dec(1, 1, 3)      # 0: DEC r1 → 1 / 3
    m.add_inc(0, 2)         # 1: INC r0 → 2
    m.add_jump(0)           # 2: JUMP → 0
    m.add_halt()            # 3: HALT
    return m


def build_subtraction() -> MinskyMachine:
    """
    Вычитание: r0 := max(0, r0 - r1)  (r1 обнуляется)
    """
    m = MinskyMachine(num_registers=2, name="Вычитание (r0 -= r1)")
    m.add_dec(1, 1, 3)      # 0
    m.add_dec(0, 2, 2)      # 1: DEC r0 (если уже 0 — ничего)
    m.add_jump(0)           # 2
    m.add_halt()            # 3
    return m


def build_multiplication() -> MinskyMachine:
    """
    Умножение: r0 := r0 * r1

    Регистры:
        r0 — множимое / результат
        r1 — множитель
        r2 — временная копия множимого
        r3 — аккумулятор результата
    """
    m = MinskyMachine(num_registers=4, name="Умножение (r0 *= r1)")

    # 0: while r1 > 0
    m.add_dec(1, 1, 8)          # 0: r1 -= 1; if 0 → перенос результата

    # копируем r0 → r2
    m.add_dec(0, 2, 4)          # 1
    m.add_inc(2, 3)             # 2
    m.add_jump(1)               # 3

    # добавляем r2 к r3, восстанавливая r0
    m.add_dec(2, 5, 0)          # 4: когда r2 закончился — следующий цикл
    m.add_inc(3, 6)             # 5
    m.add_inc(0, 7)             # 6: восстановить r0
    m.add_jump(4)               # 7

    # перенос r3 → r0
    m.add_dec(0, 8, 9)          # 8: обнулить r0
    m.add_dec(3, 10, 12)        # 9
    m.add_inc(0, 11)            # 10
    m.add_jump(9)               # 11
    m.add_halt()                # 12
    return m


# ======================================================================
# Демонстрация и тесты
# ======================================================================

def run_tests():
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ СЧЁТЧИКОВОЙ МАШИНЫ МИНСКОГО")
    print("=" * 70)
    print()

    # 1. Сложение
    m = build_addition()
    print(m.dump_program())
    assert m.run([5, 7])[0] == 12
    assert m.run([0, 0])[0] == 0
    assert m.run([10, 0])[0] == 10
    print("✓ Сложение работает\n")

    # 2. Вычитание
    m = build_subtraction()
    print(m.dump_program())
    assert m.run([10, 4])[0] == 6
    assert m.run([3, 5])[0] == 0
    print("✓ Вычитание работает\n")

    # 3. Умножение
    m = build_multiplication()
    print(m.dump_program())
    assert m.run([6, 4])[0] == 24
    assert m.run([7, 0])[0] == 0
    assert m.run([0, 5])[0] == 0
    assert m.run([3, 5])[0] == 15
    print("✓ Умножение работает\n")

    print("=" * 70)
    print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО")
    print("=" * 70)


def demo_with_trace():
    print("\n" + "=" * 70)
    print("ДЕМОНСТРАЦИЯ С ТРАССИРОВКОЙ")
    print("=" * 70 + "\n")

    m = build_addition()
    m.run([3, 2], trace=True)

    m = build_multiplication()
    m.run([3, 2], trace=True, max_print_steps=25)


if __name__ == "__main__":
    run_tests()
    demo_with_trace()
