from datetime import datetime
# import psycopg2
import config
import sqlite3
from logger import log_method

@log_method
def setup_DB():
    # Создает таблицу в БД если ее нет
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test (
                id,
                timestamp,
                value,
                tag_name,
                source 
            )""")
        conn.commit()
      
    except Exception as e:
        print(f"Ошибка создания таблицы в БД: {e}")
    finally:
        conn.close()

@log_method
def save_to_DB(value):
    # Сохраняет значение в базу данных
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            (datetime.now(), value, config.OPC_NODE_NAME, "modbus")
        )
        conn.commit()
    except Exception as e:
        print(f"Ошибка записи в БД: {e}")
    finally:
        conn.close()

@log_method
def load_data():
    # Подключаемся к БД
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    # Получаем данные из таблицы test
    cursor.execute("SELECT timestamp, value FROM test ORDER BY timestamp")
    data = cursor.fetchall()
    # Закрываем соединение
    cursor.close()
    conn.close()
    return data

@log_method
def get_all_devices():
    """Получить список всех уникальных устройств из БД"""
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT tag_name FROM test ORDER BY tag_name")
    devices = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return devices

@log_method
def load_data_by_device(tag_name):
    """Загрузить данные для конкретного устройства"""
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT timestamp, value FROM test WHERE tag_name = ? ORDER BY timestamp",
        (tag_name,)
    )
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data

@log_method
def load_data_multiple_devices(tag_names):
    """Загрузить данные для нескольких устройств
    Возвращает словарь: {tag_name: [(timestamp, value), ...]}
    """
    if not tag_names:
        return {}

    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()
    result = {}

    for tag_name in tag_names:
        cursor.execute(
            "SELECT timestamp, value FROM test WHERE tag_name = ? ORDER BY timestamp",
            (tag_name,)
        )
        result[tag_name] = cursor.fetchall()

    cursor.close()
    conn.close()
    return result

@log_method
def load_data_by_time_range(start_time=None, end_time=None, tag_names=None):
    """Загрузить данные за указанный промежуток времени

    Args:
        start_time: начало периода (datetime или строка)
        end_time: конец периода (datetime или строка)
        tag_names: список устройств (если None - все устройства)

    Returns:
        list: [(timestamp, value, tag_name, source), ...]
    """
    conn = sqlite3.connect('Student_test3.db')
    cursor = conn.cursor()

    query = "SELECT timestamp, value, tag_name, source FROM test WHERE 1=1"
    params = []

    if start_time:
        query += " AND timestamp >= ?"
        params.append(str(start_time))

    if end_time:
        query += " AND timestamp <= ?"
        params.append(str(end_time))

    if tag_names:
        placeholders = ','.join('?' * len(tag_names))
        query += f" AND tag_name IN ({placeholders})"
        params.extend(tag_names)

    query += " ORDER BY timestamp"

    cursor.execute(query, params)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data