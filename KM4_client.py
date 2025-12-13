#!/usr/bin/env python3
"""
KM4 Client Application

Клиентское приложение с графическим интерфейсом для системы мониторинга.
Подключается к OPC UA серверу и отображает данные в реальном времени.

Использование:
    python KM4_client.py

Конфигурация:
    Редактируйте файл setup.ini для настройки адреса сервера
"""

import sys
from PyQt5.QtWidgets import QApplication
import intefrace
from logger import get_logger

logger = get_logger()


def print_banner():
    """Вывод информационного баннера"""
    banner = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                            KM4 CLIENT APPLICATION                              ║
║                         Графический интерфейс мониторинга                      ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    """Главная функция запуска клиента"""
    print_banner()
    print("Запуск клиентского приложения...")
    logger.info("Запуск KM4 Client")

    try:
        # Создаём приложение Qt
        app = QApplication(sys.argv)

        # Создаём главное окно
        print("Инициализация графического интерфейса...")
        main_window = intefrace.MainWindow()

        # Показываем окно
        main_window.show()
        logger.info("Графический интерфейс запущен")

        print("Графический интерфейс запущен успешно!")
        print("\nДля выхода закройте окно приложения\n")

        # Запускаем цикл обработки событий Qt
        exit_code = app.exec_()

        logger.info("Клиентское приложение завершено")
        return exit_code

    except Exception as e:
        print(f"✗ Ошибка при запуске клиента: {e}")
        logger.error(f"Ошибка при запуске клиента: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"✗ Критическая ошибка: {e}")
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
