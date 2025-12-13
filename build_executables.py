#!/usr/bin/env python3
"""
Скрипт для сборки исполняемых файлов KM4_server.exe и KM4_client.exe

Использование:
    python build_executables.py              - собрать оба файла
    python build_executables.py --server     - собрать только сервер
    python build_executables.py --client     - собрать только клиент
    python build_executables.py --clean      - очистить временные файлы

Требования:
    pip install pyinstaller
"""

import subprocess
import sys
import os
import shutil
import argparse


def print_banner():
    """Вывод баннера"""
    banner = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                         KM4 EXECUTABLE BUILDER                                 ║
║                     Сборка исполняемых файлов проекта                          ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_step(message):
    """Вывод информации о шаге"""
    print(f"\n{'='*80}")
    print(f"  {message}")
    print('='*80)


def build_server():
    """Сборка серверного приложения"""
    print_step("СБОРКА KM4_SERVER.EXE")

    try:
        print("Запуск PyInstaller...")
        result = subprocess.run(
            ['pyinstaller', 'build_server.spec', '--clean'],
            check=True,
            capture_output=True,
            text=True
        )

        print("✓ KM4_server.exe успешно собран")
        print(f"  Расположение: dist/KM4_server.exe")
        return True

    except subprocess.CalledProcessError as e:
        print(f"✗ Ошибка при сборке сервера:")
        print(e.stderr)
        return False
    except FileNotFoundError:
        print("✗ PyInstaller не найден. Установите его:")
        print("  pip install pyinstaller")
        return False


def build_client():
    """Сборка клиентского приложения"""
    print_step("СБОРКА KM4_CLIENT.EXE")

    try:
        print("Запуск PyInstaller...")
        result = subprocess.run(
            ['pyinstaller', 'build_client.spec', '--clean'],
            check=True,
            capture_output=True,
            text=True
        )

        print("✓ KM4_client.exe успешно собран")
        print(f"  Расположение: dist/KM4_client.exe")
        return True

    except subprocess.CalledProcessError as e:
        print(f"✗ Ошибка при сборке клиента:")
        print(e.stderr)
        return False
    except FileNotFoundError:
        print("✗ PyInstaller не найден. Установите его:")
        print("  pip install pyinstaller")
        return False


def clean_build_files():
    """Очистка временных файлов сборки"""
    print_step("ОЧИСТКА ВРЕМЕННЫХ ФАЙЛОВ")

    dirs_to_remove = ['build', '__pycache__']
    files_to_remove = []

    for directory in dirs_to_remove:
        if os.path.exists(directory):
            try:
                shutil.rmtree(directory)
                print(f"✓ Удалена директория: {directory}")
            except Exception as e:
                print(f"✗ Ошибка при удалении {directory}: {e}")

    for file in files_to_remove:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"✓ Удалён файл: {file}")
            except Exception as e:
                print(f"✗ Ошибка при удалении {file}: {e}")

    print("\nВременные файлы очищены")


def check_requirements():
    """Проверка наличия необходимых файлов"""
    print_step("ПРОВЕРКА ТРЕБОВАНИЙ")

    required_files = [
        'KM4_server.py',
        'KM4_client.py',
        'build_server.spec',
        'build_client.spec',
        'setup.ini',
        'DB.py',
        'Modbus.py',
        'opc.py',
        'config.py',
        'logger.py',
        'intefrace.py',
    ]

    missing_files = []

    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - НЕ НАЙДЕН")
            missing_files.append(file)

    if missing_files:
        print(f"\n✗ Отсутствуют необходимые файлы: {', '.join(missing_files)}")
        return False

    print("\n✓ Все необходимые файлы найдены")
    return True


def create_distribution_package():
    """Создание пакета для распространения"""
    print_step("СОЗДАНИЕ ДИСТРИБУТИВА")

    dist_dir = "KM4_Distribution"

    # Создаём директорию дистрибутива
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)

    os.makedirs(dist_dir)

    # Копируем исполняемые файлы
    files_to_copy = [
        ('dist/KM4_server.exe', f'{dist_dir}/KM4_server.exe'),
        ('dist/KM4_client.exe', f'{dist_dir}/KM4_client.exe'),
        ('setup.ini', f'{dist_dir}/setup.ini'),
    ]

    for src, dst in files_to_copy:
        if os.path.exists(src):
            try:
                if os.path.isfile(src):
                    shutil.copy2(src, dst)
                else:
                    shutil.copytree(src, dst)
                print(f"✓ Скопирован: {src} -> {dst}")
            except Exception as e:
                print(f"✗ Ошибка при копировании {src}: {e}")

    # Создаём README
    readme_content = """
# KM4 System - Дистрибутив

## Файлы

- KM4_server.exe - Серверное приложение
- KM4_client.exe - Клиентское приложение (GUI)
- setup.ini - Конфигурационный файл

## Использование

### 1. Настройка

Отредактируйте setup.ini для настройки параметров:
- OPC UA сервер (порт, адрес)
- Modbus устройство (IP, порт, адрес регистра)
- База данных
- Логирование

### 2. Запуск сервера

Запустите KM4_server.exe в терминале:
```
KM4_server.exe
```

Сервер начнёт:
- Подключение к Modbus устройству
- Сбор данных в базу данных
- Предоставление данных через OPC UA

### 3. Запуск клиента

Запустите KM4_client.exe для открытия графического интерфейса.

Клиент позволяет:
- Просмотр данных в реальном времени
- Построение графиков
- Экспорт данных
- Управление логированием

## Остановка

Для остановки сервера нажмите Ctrl+C в терминале.
Для остановки клиента закройте окно приложения.
    """

    with open(f'{dist_dir}/README.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)

    print(f"\n✓ Дистрибутив создан в директории: {dist_dir}")


def main():
    """Главная функция"""
    parser = argparse.ArgumentParser(
        description='Сборка исполняемых файлов KM4',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--server', action='store_true', help='Собрать только сервер')
    parser.add_argument('--client', action='store_true', help='Собрать только клиент')
    parser.add_argument('--clean', action='store_true', help='Очистить временные файлы')
    parser.add_argument('--no-dist', action='store_true', help='Не создавать дистрибутив')

    args = parser.parse_args()

    print_banner()

    # Только очистка
    if args.clean:
        clean_build_files()
        return 0

    # Проверка требований
    if not check_requirements():
        return 1

    # Определяем, что собирать
    build_both = not (args.server or args.client)

    success = True

    # Сборка сервера
    if args.server or build_both:
        if not build_server():
            success = False

    # Сборка клиента
    if args.client or build_both:
        if not build_client():
            success = False

    # Создание дистрибутива
    if success and build_both and not args.no_dist:
        create_distribution_package()

    # Итоги
    print_step("ИТОГИ")
    if success:
        print("✓ Сборка завершена успешно!")
        print("\nИсполняемые файлы находятся в директории: dist/")
        if build_both and not args.no_dist:
            print("Пакет для распространения: KM4_Distribution/")
    else:
        print("✗ Сборка завершена с ошибками")
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
