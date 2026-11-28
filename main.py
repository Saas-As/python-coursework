#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Точка входа для демонстрации курсовой работы
«Реализация алгоритма на Счётчиковой машине Минского»
"""

from minsky_machine import (
    build_addition,
    build_subtraction,
    build_multiplication,
    build_factorial,
    run_tests,
)


def interactive_menu():
    print("=" * 60)
    print("  СЧЁТЧИКОВАЯ МАШИНА МИНСКОГО — ДЕМОНСТРАЦИЯ")
    print("=" * 60)
    print()
    print("1. Сложение")
    print("2. Вычитание")
    print("3. Умножение")
    print("4. Факториал")
    print("5. Запустить все тесты")
    print("0. Выход")
    print()

    while True:
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            break
        elif choice == "1":
            a = int(input("  a = "))
            b = int(input("  b = "))
            m = build_addition()
            print(m.dump_program())
            res = m.run([a, b], trace=True)
            print(f"Результат: {a} + {b} = {res[0]}\n")
        elif choice == "2":
            a = int(input("  a = "))
            b = int(input("  b = "))
            m = build_subtraction()
            res = m.run([a, b], trace=True)
            print(f"Результат: {a} - {b} = {res[0]}\n")
        elif choice == "3":
            a = int(input("  a = "))
            b = int(input("  b = "))
            m = build_multiplication()
            print(m.dump_program())
            res = m.run([a, b], trace=True, max_print_steps=20)
            print(f"Результат: {a} * {b} = {res[0]}\n")
        elif choice == "4":
            n = int(input("  n = "))
            m = build_factorial()
            res = m.run([n], trace=True)
            print(f"Результат: {n}! = {res[0]}\n")
        elif choice == "5":
            run_tests()
        else:
            print("Неверный выбор")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_tests()
    else:
        interactive_menu()
