#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тесты для симулятора счётчиковой машины Минского
Курсовая работа: «Реализация алгоритма на Счётчиковой машине Минского»

Запуск:
    pytest test_minsky_machine.py -v
    pytest test_minsky_machine.py -v --tb=short
"""

import pytest
from minsky_machine import (
    MinskyMachine,
    OpType,
    Instruction,
    build_addition,
    build_subtraction,
    build_multiplication,
    build_factorial,
)


# ======================================================================
# Фикстуры
# ======================================================================

@pytest.fixture
def empty_machine():
    """Пустая машина с 3 регистрами."""
    return MinskyMachine(num_registers=3, name="test")


@pytest.fixture
def addition_machine():
    return build_addition()


@pytest.fixture
def subtraction_machine():
    return build_subtraction()


@pytest.fixture
def multiplication_machine():
    return build_multiplication()


@pytest.fixture
def factorial_machine():
    return build_factorial()


# ======================================================================
# Тесты базового класса MinskyMachine
# ======================================================================

class TestMinskyMachineBasics:
    """Тесты создания и базовых операций машины."""

    def test_init_default(self):
        m = MinskyMachine()
        assert len(m.registers) == 3
        assert m.pc == 0
        assert m.steps == 0
        assert not m.halted
        assert m.program == []

    def test_init_custom_registers(self):
        m = MinskyMachine(num_registers=5)
        assert len(m.registers) == 5
        assert all(r == 0 for r in m.registers)

    def test_add_inc(self, empty_machine):
        label = empty_machine.add_inc(0, 1)
        assert label == 0
        assert len(empty_machine.program) == 1
        instr = empty_machine.program[0]
        assert instr.op == OpType.INC
        assert instr.reg == 0
        assert instr.next_label == 1

    def test_add_dec(self, empty_machine):
        label = empty_machine.add_dec(1, 2, 3)
        assert label == 0
        instr = empty_machine.program[0]
        assert instr.op == OpType.DEC
        assert instr.reg == 1
        assert instr.next_label == 2
        assert instr.zero_label == 3

    def test_add_jump(self, empty_machine):
        label = empty_machine.add_jump(5)
        assert label == 0
        instr = empty_machine.program[0]
        assert instr.op == OpType.JUMP
        assert instr.next_label == 5

    def test_add_halt(self, empty_machine):
        label = empty_machine.add_halt()
        assert label == 0
        assert empty_machine.program[0].op == OpType.HALT

    def test_reset(self, empty_machine):
        empty_machine.registers = [5, 10, 15]
        empty_machine.pc = 3
        empty_machine.steps = 100
        empty_machine.halted = True

        empty_machine.reset()
        assert empty_machine.registers == [0, 0, 0]
        assert empty_machine.pc == 0
        assert empty_machine.steps == 0
        assert not empty_machine.halted

    def test_reset_with_initial(self, empty_machine):
        empty_machine.reset([7, 3])
        assert empty_machine.registers == [7, 3, 0]

    def test_reset_with_more_registers(self, empty_machine):
        empty_machine.reset([1, 2, 3, 4, 5])
        assert empty_machine.registers == [1, 2, 3, 4, 5]


class TestInstructionExecution:
    """Тесты выполнения отдельных инструкций."""

    def test_inc_execution(self):
        m = MinskyMachine(num_registers=2)
        m.add_inc(0, 1)
        m.add_halt()
        m.reset([5, 0])
        m.step()
        assert m.registers[0] == 6
        assert m.pc == 1

    def test_dec_nonzero(self):
        m = MinskyMachine(num_registers=2)
        m.add_dec(0, 1, 2)  # nonzero → 1, zero → 2
        m.add_halt()
        m.add_halt()
        m.reset([3, 0])
        m.step()
        assert m.registers[0] == 2
        assert m.pc == 1

    def test_dec_zero(self):
        m = MinskyMachine(num_registers=2)
        m.add_dec(0, 1, 2)
        m.add_halt()
        m.add_halt()
        m.reset([0, 0])
        m.step()
        assert m.registers[0] == 0
        assert m.pc == 2

    def test_jump(self):
        m = MinskyMachine(num_registers=1)
        m.add_jump(2)
        m.add_halt()
        m.add_halt()
        m.reset()
        m.step()
        assert m.pc == 2

    def test_halt(self):
        m = MinskyMachine(num_registers=1)
        m.add_halt()
        m.reset()
        result = m.step()
        assert result is False
        assert m.halted is True

    def test_run_simple_inc_loop(self):
        """Простой цикл: увеличить r0 три раза."""
        m = MinskyMachine(num_registers=1)
        # 0: INC r0 → 1
        m.add_inc(0, 1)
        # 1: INC r0 → 2
        m.add_inc(0, 2)
        # 2: INC r0 → 3
        m.add_inc(0, 3)
        # 3: HALT
        m.add_halt()
        result = m.run([0])
        assert result[0] == 3
        assert m.halted


class TestMaxStepsProtection:
    """Защита от бесконечных циклов."""

    def test_infinite_loop_raises(self):
        m = MinskyMachine(num_registers=1, max_steps=100)
        m.add_jump(0)  # бесконечный цикл
        with pytest.raises(RuntimeError, match="Превышено максимальное число шагов"):
            m.run()


class TestDumpAndState:
    """Вспомогательные методы."""

    def test_dump_program(self, addition_machine):
        dump = addition_machine.dump_program()
        assert "Сложение" in dump
        assert "INC" in dump or "DEC" in dump
        assert "HALT" in dump

    def test_get_state(self, empty_machine):
        empty_machine.reset([1, 2, 3])
        empty_machine.pc = 5
        empty_machine.steps = 10
        state = empty_machine.get_state()
        assert state["pc"] == 5
        assert state["registers"] == [1, 2, 3]
        assert state["steps"] == 10
        assert state["halted"] is False

    def test_instruction_str(self):
        inc = Instruction(OpType.INC, reg=0, next_label=1)
        assert "INC" in str(inc)
        assert "r0" in str(inc)

        dec = Instruction(OpType.DEC, reg=1, next_label=2, zero_label=3)
        assert "DEC" in str(dec)

        jump = Instruction(OpType.JUMP, next_label=5)
        assert "JUMP" in str(jump)

        halt = Instruction(OpType.HALT)
        assert str(halt) == "HALT"


# ======================================================================
# Тесты алгоритмов
# ======================================================================

class TestAddition:
    """Тесты сложения."""

    @pytest.mark.parametrize("a,b,expected", [
        (0, 0, 0),
        (5, 0, 5),
        (0, 7, 7),
        (3, 4, 7),
        (10, 15, 25),
        (100, 200, 300),
    ])
    def test_addition(self, addition_machine, a, b, expected):
        result = addition_machine.run([a, b])
        assert result[0] == expected
        assert result[1] == 0  # r1 обнуляется

    def test_addition_trace(self, addition_machine):
        result = addition_machine.run([2, 3], trace=False)
        assert result[0] == 5
        assert addition_machine.halted
        assert addition_machine.steps > 0


class TestSubtraction:
    """Тесты вычитания."""

    @pytest.mark.parametrize("a,b,expected", [
        (0, 0, 0),
        (5, 0, 5),
        (5, 3, 2),
        (10, 10, 0),
        (3, 7, 0),   # не уходит в отрицательные
        (100, 40, 60),
    ])
    def test_subtraction(self, subtraction_machine, a, b, expected):
        result = subtraction_machine.run([a, b])
        assert result[0] == expected


class TestMultiplication:
    """Тесты умножения."""

    @pytest.mark.parametrize("a,b,expected", [
        (0, 0, 0),
        (5, 0, 0),
        (0, 5, 0),
        (1, 1, 1),
        (3, 4, 12),
        (6, 7, 42),
        (10, 10, 100),
        (12, 8, 96),
    ])
    def test_multiplication(self, multiplication_machine, a, b, expected):
        result = multiplication_machine.run([a, b])
        assert result[0] == expected

    def test_multiplication_registers_cleared(self, multiplication_machine):
        result = multiplication_machine.run([5, 3])
        # r1, r2, r3 должны быть 0 после завершения
        assert result[1] == 0
        assert result[2] == 0
        assert result[3] == 0


class TestFactorial:
    """Тесты факториала."""

    @pytest.mark.parametrize("n,expected", [
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 6),
        (4, 24),
        (5, 120),
        (6, 720),
        (7, 5040),
    ])
    def test_factorial(self, factorial_machine, n, expected):
        result = factorial_machine.run([n])
        assert result[0] == expected


# ======================================================================
# Интеграционные / краевые тесты
# ======================================================================

class TestEdgeCases:
    """Краевые случаи."""

    def test_empty_program_halts_immediately(self):
        m = MinskyMachine(num_registers=1)
        # нет инструкций → сразу halt
        result = m.run([5])
        assert m.halted
        assert result[0] == 5

    def test_history_is_recorded(self, addition_machine):
        addition_machine.run([2, 2])
        assert len(addition_machine.history) > 0
        # каждая запись — (pc, registers)
        pc, regs = addition_machine.history[0]
        assert isinstance(pc, int)
        assert isinstance(regs, list)

    def test_multiple_runs_independent(self, addition_machine):
        r1 = addition_machine.run([3, 4])
        r2 = addition_machine.run([10, 20])
        assert r1[0] == 7
        assert r2[0] == 30

    def test_ensure_reg_extends(self):
        m = MinskyMachine(num_registers=1)
        m.add_inc(5, 1)  # обращаемся к r5
        m.add_halt()
        result = m.run([0])
        assert len(m.registers) >= 6
        assert result[5] == 1


class TestProgramStructure:
    """Проверка структуры готовых программ."""

    def test_addition_has_halt(self, addition_machine):
        ops = [instr.op for instr in addition_machine.program]
        assert OpType.HALT in ops

    def test_multiplication_uses_four_registers(self, multiplication_machine):
        # программа должна обращаться к r0..r3
        regs_used = set()
        for instr in multiplication_machine.program:
            if instr.reg is not None:
                regs_used.add(instr.reg)
        assert 0 in regs_used
        assert 1 in regs_used
        assert 2 in regs_used or 3 in regs_used

    def test_all_builders_return_machine(self):
        assert isinstance(build_addition(), MinskyMachine)
        assert isinstance(build_subtraction(), MinskyMachine)
        assert isinstance(build_multiplication(), MinskyMachine)
        assert isinstance(build_factorial(), MinskyMachine)


# ======================================================================
# Запуск через pytest
# ======================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
