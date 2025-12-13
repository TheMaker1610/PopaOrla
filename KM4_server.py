#!/usr/bin/env python3
"""
KM4 Server Application

Серверное приложение для системы мониторинга.
Запускает OPC UA сервер, подключается к Modbus устройству
и организует сбор данных в базу данных.

Использование:
    python KM4_server.py

Конфигурация:
    Редактируйте файл setup.ini для настройки параметров
"""

import sys
import time
import signal
from threading import Thread
import DB
import Modbus
import opc
from logger import get_logger

# Глобальные переменные для управления сервером
server_running = True
opc_server = None

logger = get_logger()


def signal_handler(sig, frame):
    """Обработчик сигналов для корректного завершения"""
    global server_running, opc_server

    print("\n" + "="*80)
    print("Получен сигнал завершения. Останавливаем сервер...")
    print("="*80)

    server_running = False

    if opc_server:
        try:
            opc_server.stop()
            logger.info("OPC UA сервер остановлен")
        except Exception as e:
            logger.error(f"Ошибка при остановке OPC UA сервера: {e}")

    print("Сервер остановлен. Выход из программы.")
    sys.exit(0)


def print_banner():
    """Вывод информационного баннера"""
    banner = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                            KM4 SERVER APPLICATION                              ║
║                         Система мониторинга устройств                          ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_status(message, status="INFO"):
    """Вывод статусного сообщения"""
    symbols = {
        "INFO": "ℹ",
        "OK": "✓",
        "ERROR": "✗",
        "WARN": "⚠"
    }
    symbol = symbols.get(status, "•")
    print(f"  {symbol} {message}")


def initialize_database():
    """Инициализация базы данных"""
    print("\n" + "-"*80)
    print("ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ")
    print("-"*80)

    try:
        DB.setup_DB()
        print_status("База данных инициализирована успешно", "OK")
        logger.info("База данных инициализирована")
        return True
    except Exception as e:
        print_status(f"Ошибка инициализации БД: {e}", "ERROR")
        logger.error(f"Ошибка инициализации БД: {e}")
        return False


def start_opc_server():
    """Запуск OPC UA сервера"""
    global opc_server

    print("\n" + "-"*80)
    print("ЗАПУСК OPC UA СЕРВЕРА")
    print("-"*80)

    try:
        opc_server = opc.OpcuaServer()
        opc_server.start()
        print_status(f"OPC UA сервер запущен", "OK")
        print_status(f"Адрес: {opc_server.server.endpoint}", "INFO")
        print_status(f"NodeID: {opc_server.node_id}", "INFO")
        logger.info(f"OPC UA сервер запущен на {opc_server.server.endpoint}")
        return opc_server
    except Exception as e:
        print_status(f"Ошибка запуска OPC UA сервера: {e}", "ERROR")
        logger.error(f"Ошибка запуска OPC UA сервера: {e}")
        return None


def start_modbus_reader(opc_server):
    """Запуск потока чтения Modbus"""
    print("\n" + "-"*80)
    print("ЗАПУСК MODBUS КЛИЕНТА")
    print("-"*80)

    try:
        import config
        print_status(f"Адрес устройства: {config.MODBUS_IP}:{config.MODBUS_PORT}", "INFO")
        print_status(f"Регистр: {config.MODBUS_ADDRESS}", "INFO")
        print_status(f"Unit ID: {config.MODBUS_UNIT}", "INFO")

        modbus_thread = Thread(target=Modbus.simulate_device, args=(opc_server,))
        modbus_thread.daemon = True
        modbus_thread.start()

        print_status("Modbus клиент запущен", "OK")
        logger.info("Modbus клиент запущен")
        return modbus_thread
    except Exception as e:
        print_status(f"Ошибка запуска Modbus клиента: {e}", "ERROR")
        logger.error(f"Ошибка запуска Modbus клиента: {e}")
        return None


def start_data_collector(opc_server):
    """Запуск потока сбора данных в БД"""
    print("\n" + "-"*80)
    print("ЗАПУСК СБОРЩИКА ДАННЫХ")
    print("-"*80)

    try:
        collector_thread = Thread(target=opc.opcua_client_worker, args=(opc_server,))
        collector_thread.daemon = True
        collector_thread.start()

        print_status("Сборщик данных запущен", "OK")
        print_status("Данные сохраняются в БД каждые 2 секунды", "INFO")
        logger.info("Сборщик данных запущен")
        return collector_thread
    except Exception as e:
        print_status(f"Ошибка запуска сборщика данных: {e}", "ERROR")
        logger.error(f"Ошибка запуска сборщика данных: {e}")
        return None


def print_runtime_info():
    """Вывод информации о работе сервера"""
    print("\n" + "="*80)
    print("СЕРВЕР ЗАПУЩЕН И РАБОТАЕТ")
    print("="*80)
    print("\nДля остановки сервера нажмите Ctrl+C\n")
    print("Логи записываются в файл: app.log")
    print("Конфигурация: setup.ini")
    print("\n" + "="*80 + "\n")


def monitor_server():
    """Мониторинг работы сервера"""
    global server_running

    try:
        last_status_time = time.time()

        while server_running:
            time.sleep(1)

            # Периодически выводим статус (каждые 60 секунд)
            current_time = time.time()
            if current_time - last_status_time >= 60:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Сервер работает...")
                logger.info("Сервер работает")
                last_status_time = current_time

    except KeyboardInterrupt:
        signal_handler(None, None)


def main():
    """Главная функция запуска сервера"""
    global server_running

    # Устанавливаем обработчик сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Вывод баннера
    print_banner()

    print("Запуск сервера...")
    print(f"Время запуска: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Инициализация БД
    if not initialize_database():
        print_status("Не удалось инициализировать БД. Выход.", "ERROR")
        return 1

    # Даём БД время на инициализацию
    time.sleep(0.5)

    # Запуск OPC UA сервера
    opc_server = start_opc_server()
    if not opc_server:
        print_status("Не удалось запустить OPC UA сервер. Выход.", "ERROR")
        return 1

    # Даём серверу время на инициализацию
    time.sleep(2)

    # Запуск Modbus клиента
    modbus_thread = start_modbus_reader(opc_server)
    if not modbus_thread:
        print_status("Предупреждение: Modbus клиент не запущен", "WARN")
        logger.warning("Modbus клиент не запущен")

    # Даём Modbus клиенту время на первое чтение
    time.sleep(1)

    # Запуск сборщика данных
    collector_thread = start_data_collector(opc_server)
    if not collector_thread:
        print_status("Предупреждение: Сборщик данных не запущен", "WARN")
        logger.warning("Сборщик данных не запущен")

    # Вывод информации о работе
    print_runtime_info()

    # Запуск мониторинга
    try:
        monitor_server()
    except Exception as e:
        print_status(f"Ошибка в процессе работы: {e}", "ERROR")
        logger.error(f"Ошибка в процессе работы: {e}")
        return 1

    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print_status(f"Критическая ошибка: {e}", "ERROR")
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
