#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Графический интерфейс для счётчиковой машины Минского (PySide6).

Не изменяет minsky_machine.py — использует его публичный API.
Шаг назад реализован через собственный стек состояний в GUI.
"""

from __future__ import annotations

import sys
from typing import List, Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QColor, QBrush, QPalette
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QComboBox, QSpinBox, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QGroupBox, QListWidget,
    QListWidgetItem, QSplitter, QMessageBox, QAbstractItemView,
    QStatusBar, QFrame,
)

from minsky_machine import (
    MinskyMachine,
    build_addition,
    build_subtraction,
    build_multiplication,
    OpType,
)


# ----------------------------------------------------------------------
# Реестр алгоритмов: (название, фабрика, число регистров, имена регистров)
# ----------------------------------------------------------------------
# (название, фабрика, всего_регистров, имена_для_отображения, сколько_полей_ввода)
ALGORITHMS = [
    ("Сложение (r0 += r1)", build_addition, 2, ["r0 (a)", "r1 (b)"], 2),
    ("Вычитание (r0 -= r1)", build_subtraction, 2, ["r0 (a)", "r1 (b)"], 2),
    ("Умножение (r0 *= r1)", build_multiplication, 4,
     ["r0 (a)", "r1 (b)", "r2", "r3"], 2)
]


class MinskyWindow(QMainWindow):
    """Главное окно GUI."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Счётчиковая машина Минского — курсовая работа")
        self.resize(1200, 760)

        # --- Состояние ---
        self.machine: Optional[MinskyMachine] = None
        self.state_stack: List[dict] = []   # стек для шага назад
        self.timer = QTimer(self)
        self.timer.setInterval(60)          # мс между шагами в автозапуске
        self.timer.timeout.connect(self._auto_step)
        self.last_reg_count = 0

        self._build_ui()
        self._load_algorithm(0)

    # ==================================================================
    # Построение интерфейса
    # ==================================================================
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        # ---- Верхняя панель: выбор алгоритма ----
        top = QHBoxLayout()
        top.addWidget(QLabel("Алгоритм:"))
        self.combo_algo = QComboBox()
        for name, *_ in ALGORITHMS:
            self.combo_algo.addItem(name)
        self.combo_algo.currentIndexChanged.connect(self._load_algorithm)
        top.addWidget(self.combo_algo, 1)
        root.addLayout(top)

        # ---- Основная область: splitter ----
        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter, 1)

        # ============ ЛЕВАЯ ПАНЕЛЬ ============
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Входные регистры
        gb_input = QGroupBox("Начальные значения регистров")
        self.input_layout = QVBoxLayout(gb_input)
        self.register_inputs: List[QSpinBox] = []
        left_layout.addWidget(gb_input)

        # Кнопки загрузки/сброса
        btn_row = QHBoxLayout()
        self.btn_load = QPushButton("Загрузить")
        self.btn_load.clicked.connect(self._load_initial_registers)
        self.btn_reset = QPushButton("Сброс")
        self.btn_reset.clicked.connect(self._reset_machine)
        btn_row.addWidget(self.btn_load)
        btn_row.addWidget(self.btn_reset)
        left_layout.addLayout(btn_row)

        # Управление
        gb_ctrl = QGroupBox("Управление")
        ctrl_layout = QVBoxLayout(gb_ctrl)

        row1 = QHBoxLayout()
        self.btn_back = QPushButton("◀ Шаг назад")
        self.btn_back.clicked.connect(self._step_back)
        self.btn_step = QPushButton("Шаг ▶")
        self.btn_step.clicked.connect(self._step_forward)
        row1.addWidget(self.btn_back)
        row1.addWidget(self.btn_step)
        ctrl_layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.btn_run = QPushButton("▶▶ Выполнить")
        self.btn_run.clicked.connect(self._run_to_end)
        self.btn_pause = QPushButton("⏸ Пауза")
        self.btn_pause.clicked.connect(self._pause)
        self.btn_pause.setEnabled(False)
        row2.addWidget(self.btn_run)
        row2.addWidget(self.btn_pause)
        ctrl_layout.addLayout(row2)

        speed_row = QHBoxLayout()
        speed_row.addWidget(QLabel("Скорость:"))
        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(1, 500)
        self.speed_spin.setValue(60)
        self.speed_spin.setSuffix(" мс")
        self.speed_spin.valueChanged.connect(
            lambda v: self.timer.setInterval(v)
        )
        speed_row.addWidget(self.speed_spin, 1)
        ctrl_layout.addLayout(speed_row)

        left_layout.addWidget(gb_ctrl)

        # Текущие регистры
        gb_regs = QGroupBox("Текущие регистры")
        self.regs_layout = QVBoxLayout(gb_regs)
        self.reg_labels: List[QLabel] = []
        left_layout.addWidget(gb_regs)

        # Результат
        gb_result = QGroupBox("Результат")
        res_layout = QVBoxLayout(gb_result)
        self.result_label = QLabel("—")
        f = QFont("Consolas", 14, QFont.Bold)
        self.result_label.setFont(f)
        self.result_label.setAlignment(Qt.AlignCenter)
        res_layout.addWidget(self.result_label)
        left_layout.addWidget(gb_result)

        left_layout.addStretch(1)
        splitter.addWidget(left)

        # ============ ПРАВАЯ ПАНЕЛЬ ============
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Программа
        gb_prog = QGroupBox("Программа")
        prog_layout = QVBoxLayout(gb_prog)
        self.prog_list = QListWidget()
        self.prog_list.setFont(QFont("Consolas", 10))
        self.prog_list.setSelectionMode(QAbstractItemView.NoSelection)
        prog_layout.addWidget(self.prog_list)
        right_layout.addWidget(gb_prog, 1)

        # Трассировка
        gb_trace = QGroupBox("Трассировка (история шагов)")
        trace_layout = QVBoxLayout(gb_trace)
        self.trace_table = QTableWidget(0, 4)
        self.trace_table.setHorizontalHeaderLabels(
            ["Шаг", "PC", "Инструкция", "Регистры"]
        )
        self.trace_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents
        )
        self.trace_table.horizontalHeader().setStretchLastSection(True)
        self.trace_table.verticalHeader().setVisible(False)
        self.trace_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.trace_table.setFont(QFont("Consolas", 9))
        trace_layout.addWidget(self.trace_table)
        right_layout.addWidget(gb_trace, 2)

        splitter.addWidget(right)
        splitter.setSizes([380, 820])

        # ---- Статус-бар ----
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self._set_status("Готово")

    # ==================================================================
    # Загрузка алгоритма
    # ==================================================================
    def _load_algorithm(self, index: int):
        self.timer.stop()
        self.btn_pause.setEnabled(False)
        name, factory, nregs, reg_names, n_inputs = ALGORITHMS[index]
        self.machine = factory()
        self.state_stack.clear()
        self.trace_table.setRowCount(0)
        self.result_label.setText("—")

        # --- Поля ввода: только n_inputs штук ---
        self._clear_layout(self.input_layout)
        self.register_inputs.clear()
        for i in range(n_inputs):
            row = QHBoxLayout()
            lbl = QLabel(reg_names[i] if i < len(reg_names) else f"r{i}:")
            lbl.setMinimumWidth(90)
            spin = QSpinBox()
            spin.setRange(0, 1_000_000)
            spin.setValue(0)
            row.addWidget(lbl)
            row.addWidget(spin, 1)
            self.input_layout.addLayout(row)
            self.register_inputs.append(spin)

        # --- Метки текущих регистров: все nregs ---
        self._clear_layout(self.regs_layout)
        self.reg_labels.clear()
        for i in range(nregs):
            lbl = QLabel(f"r{i} = 0")
            lbl.setFont(QFont("Consolas", 12))
            self.regs_layout.addWidget(lbl)
            self.reg_labels.append(lbl)

        self.last_reg_count = nregs

        # --- Список программы ---
        self.prog_list.clear()
        for i, instr in enumerate(self.machine.program):
            item = QListWidgetItem(f"{i:3d}: {instr}")
            item.setFont(QFont("Consolas", 10))
            # Белый текст (см. п.2 ниже)
            item.setForeground(QBrush(QColor("#ffffff")))
            self.prog_list.addItem(item)

        self._refresh_view()
        self._set_status(f"Загружен алгоритм: {name}")

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            else:
                sub = item.layout()
                if sub is not None:
                    self._clear_layout(sub)

    # ==================================================================
    # Управление машиной
    # ==================================================================
    def _load_initial_registers(self):
        if self.machine is None:
            return
        vals = [s.value() for s in self.register_inputs]
        self.machine.reset(vals)
        self.state_stack.clear()
        self.trace_table.setRowCount(0)
        self.result_label.setText("—")
        self._refresh_view()
        self._set_status(f"Загружены регистры: {vals}")

    def _reset_machine(self):
        if self.machine is None:
            return
        self.timer.stop()
        self.btn_pause.setEnabled(False)
        self.machine.reset(None)
        self.state_stack.clear()
        self.trace_table.setRowCount(0)
        self.result_label.setText("—")
        self._refresh_view()
        self._set_status("Машина сброшена")

    def _snapshot(self) -> dict:
        m = self.machine
        return {
            "pc": m.pc,
            "registers": m.registers.copy(),
            "steps": m.steps,
            "halted": m.halted,
            "history_len": len(m.history),
        }

    def _restore(self, snap: dict):
        m = self.machine
        m.pc = snap["pc"]
        m.registers = snap["registers"].copy()
        m.steps = snap["steps"]
        m.halted = snap["halted"]
        # history обрезаем до сохранённой длины
        if len(m.history) > snap["history_len"]:
            del m.history[snap["history_len"]:]

    def _step_forward(self):
        if self.machine is None:
            return
        if self.machine.halted:
            self._set_status("Машина уже остановлена")
            return
        # Сохраняем состояние ДО шага
        self.state_stack.append(self._snapshot())
        try:
            still_running = self.machine.step()
        except RuntimeError as e:
            self.state_stack.pop()
            QMessageBox.critical(self, "Ошибка", str(e))
            self._set_status(f"Ошибка: {e}")
            return
        self._append_trace_row()
        self._refresh_view()
        if not still_running:
            self._on_halted()

    def _step_back(self):
        if self.machine is None or not self.state_stack:
            self._set_status("Шаг назад невозможен")
            return
        snap = self.state_stack.pop()
        self._restore(snap)
        if self.trace_table.rowCount() > 0:
            self.trace_table.removeRow(self.trace_table.rowCount() - 1)
        self.result_label.setText("—")
        self._refresh_view()
        self._set_status("Шаг назад")

    def _run_to_end(self):
        if self.machine is None or self.machine.halted:
            return
        self.timer.start()
        self.btn_run.setEnabled(False)
        self.btn_step.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self._set_status("Автозапуск...")

    def _auto_step(self):
        if self.machine is None or self.machine.halted:
            self._pause()
            return
        # За один тик — один шаг (можно увеличить для скорости)
        self.state_stack.append(self._snapshot())
        try:
            still_running = self.machine.step()
        except RuntimeError as e:
            self.state_stack.pop()
            self.timer.stop()
            self.btn_run.setEnabled(True)
            self.btn_step.setEnabled(True)
            self.btn_pause.setEnabled(False)
            QMessageBox.critical(self, "Ошибка", str(e))
            return
        self._append_trace_row()
        self._refresh_view()
        if not still_running:
            self._pause()
            self._on_halted()

    def _pause(self):
        self.timer.stop()
        self.btn_run.setEnabled(True)
        self.btn_step.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self._set_status("Пауза")

    def _on_halted(self):
        self.timer.stop()
        self.btn_run.setEnabled(True)
        self.btn_step.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self._set_status(f"Остановлено. Шагов: {self.machine.steps}")
        self._update_result()

    # ==================================================================
    # Обновление отображения
    # ==================================================================
    def _refresh_view(self):
        m = self.machine
        if m is None:
            return

        # Регистры
        # Если регистров стало больше — добавим метки
        while len(self.reg_labels) < len(m.registers):
            i = len(self.reg_labels)
            lbl = QLabel(f"r{i} = 0")
            lbl.setFont(QFont("Consolas", 12))
            self.regs_layout.addWidget(lbl)
            self.reg_labels.append(lbl)

        for i, lbl in enumerate(self.reg_labels):
            val = m.registers[i] if i < len(m.registers) else 0
            lbl.setText(f"r{i} = {val}")

        # Подсветка текущей инструкции в списке программы
        for i in range(self.prog_list.count()):
            item = self.prog_list.item(i)
            if i == m.pc and not m.halted:
                item.setBackground(QBrush(QColor("#fff3b0")))
                item.setForeground(QBrush(QColor("#000000")))
                self.prog_list.scrollToItem(item)
            else:
                item.setBackground(QBrush(Qt.transparent))
                item.setForeground(QBrush(QColor("#ffffff")))

        # Кнопки
        self.btn_back.setEnabled(bool(self.state_stack))
        self.btn_step.setEnabled(not m.halted)
        self.btn_run.setEnabled(not m.halted)

    def _append_trace_row(self):
        m = self.machine
        if not m.history:
            return
        pc, regs = m.history[-1]
        instr = m.program[pc] if 0 <= pc < len(m.program) else "?"
        step_no = len(m.history)

        row = self.trace_table.rowCount()
        self.trace_table.insertRow(row)
        self.trace_table.setItem(row, 0, QTableWidgetItem(str(step_no)))
        self.trace_table.setItem(row, 1, QTableWidgetItem(str(pc)))
        self.trace_table.setItem(row, 2, QTableWidgetItem(str(instr)))
        self.trace_table.setItem(
            row, 3, QTableWidgetItem(str(regs))
        )
        self.trace_table.scrollToBottom()

    def _update_result(self):
        m = self.machine
        if m is None:
            return
        name = self.combo_algo.currentText()
        # Пытаемся осмысленно назвать результат
        if "Сложение" in name:
            self.result_label.setText(f"r0 = {m.registers[0]}")
        elif "Вычитание" in name:
            self.result_label.setText(f"r0 = {m.registers[0]}")
        elif "Умножение" in name:
            self.result_label.setText(f"r0 = {m.registers[0]}")
        else:
            self.result_label.setText(str(m.registers))

    def _set_status(self, text: str):
        self.status.showMessage(text)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MinskyWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()