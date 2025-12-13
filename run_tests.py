#!/usr/bin/env python3
"""
Скрипт для запуска тестов проекта

Использование:
    python run_tests.py              - запустить все тесты
    python run_tests.py --coverage   - запустить с отчётом о покрытии
    python run_tests.py --module DB  - запустить тесты конкретного модуля
    python run_tests.py --verbose    - подробный вывод
"""

import sys
import subprocess
import argparse


def run_tests(args):
    """Запуск тестов с указанными параметрами"""

    # Базовая команда pytest
    cmd = ['pytest']

    # Добавляем путь к тестам
    if args.module:
        # Запуск тестов конкретного модуля
        cmd.append(f'tests/test_{args.module}.py')
    else:
        # Запуск всех тестов
        cmd.append('tests/')

    # Опции вывода
    if args.verbose:
        cmd.append('-vv')
    else:
        cmd.append('-v')

    # Покрытие кода
    if args.coverage:
        cmd.extend([
            '--cov=.',
            '--cov-report=html',
            '--cov-report=term',
            '--cov-config=.coveragerc'
        ])

    # Показывать медленные тесты
    if args.slow:
        cmd.append('--durations=10')

    # Остановиться на первой ошибке
    if args.failfast:
        cmd.append('-x')

    # Запуск только неудавшихся тестов
    if args.failed:
        cmd.append('--lf')

    # Цветной вывод
    cmd.append('--color=yes')

    print(f"Запуск команды: {' '.join(cmd)}")
    print("-" * 80)

    # Выполняем команду
    result = subprocess.run(cmd)

    return result.returncode


def main():
    parser = argparse.ArgumentParser(
        description='Запуск тестов проекта zhopaorla',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python run_tests.py                          # Все тесты
  python run_tests.py --coverage               # С отчётом о покрытии
  python run_tests.py --module DB              # Только тесты DB.py
  python run_tests.py --module logger          # Только тесты logger.py
  python run_tests.py --verbose --slow         # Подробно + медленные тесты
  python run_tests.py --failfast               # Остановиться на первой ошибке
  python run_tests.py --failed                 # Только неудавшиеся тесты

Доступные модули для тестирования:
  - config
  - logger
  - DB
  - Modbus
  - opc
        """
    )

    parser.add_argument(
        '--module', '-m',
        help='Запустить тесты конкретного модуля (config, logger, DB, Modbus, opc)'
    )

    parser.add_argument(
        '--coverage', '-c',
        action='store_true',
        help='Создать отчёт о покрытии кода тестами'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Подробный вывод'
    )

    parser.add_argument(
        '--slow', '-s',
        action='store_true',
        help='Показать 10 самых медленных тестов'
    )

    parser.add_argument(
        '--failfast', '-f',
        action='store_true',
        help='Остановиться на первой ошибке'
    )

    parser.add_argument(
        '--failed', '-l',
        action='store_true',
        help='Запустить только неудавшиеся тесты'
    )

    args = parser.parse_args()

    # Проверяем валидность модуля
    valid_modules = ['config', 'logger', 'DB', 'Modbus', 'opc']
    if args.module and args.module not in valid_modules:
        print(f"Ошибка: неизвестный модуль '{args.module}'")
        print(f"Доступные модули: {', '.join(valid_modules)}")
        return 1

    # Запускаем тесты
    return run_tests(args)


if __name__ == '__main__':
    sys.exit(main())
