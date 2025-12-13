"""
Общие фикстуры для pytest

Этот файл содержит переиспользуемые фикстуры для всех тестов.
"""

import pytest
import os
import sys
import tempfile
import sqlite3
from pathlib import Path

# Добавляем корневую директорию проекта в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def temp_db():
    """Создаёт временную тестовую базу данных"""
    # Создаём временный файл для БД
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db')
    temp_file.close()

    db_path = temp_file.name

    # Создаём таблицу
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            value REAL,
            tag_name TEXT,
            source TEXT
        )
    """)
    conn.commit()
    conn.close()

    yield db_path

    # Удаляем временный файл после теста
    try:
        os.unlink(db_path)
    except:
        pass


@pytest.fixture
def temp_config_file():
    """Создаёт временный конфигурационный файл"""
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.ini')
    temp_file.write("""[OPC_UA]
SERVER_PORT = 4840
SERVER_URL = opc.tcp://localhost:4840
NODE_NAME = MV210-101.AI1

[MODBUS]
IP=127.0.0.1
PORT=502
ADDRESS=4000
UNIT=1

[SQLITE]
HOST = localhost
DATABASE = test_db
USER = test_user
PASSWORD = test_password

[LOGGING]
ENABLED = True
LEVEL = INFO
LOG_FILE = test.log
LOG_TO_CONSOLE = False
""")
    temp_file.close()

    yield temp_file.name

    # Удаляем временный файл
    try:
        os.unlink(temp_file.name)
    except:
        pass


@pytest.fixture
def temp_log_file():
    """Создаёт временный файл для логов"""
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log')
    temp_file.close()

    yield temp_file.name

    # Удаляем временный файл
    try:
        os.unlink(temp_file.name)
    except:
        pass


@pytest.fixture
def sample_data():
    """Возвращает тестовые данные для БД"""
    from datetime import datetime, timedelta

    base_time = datetime.now()
    data = []

    for i in range(10):
        data.append({
            'timestamp': (base_time + timedelta(seconds=i)).isoformat(),
            'value': 20.0 + i * 0.5,
            'tag_name': 'MV210-101.AI1',
            'source': 'modbus'
        })

    return data


@pytest.fixture(autouse=True)
def disable_logging():
    """Автоматически отключает логирование для всех тестов"""
    import logger
    original_state = logger.LOGGING_ENABLED
    logger.set_logging_enabled(False)
    yield
    logger.set_logging_enabled(original_state)
