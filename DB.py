from datetime import datetime
# import psycopg2
import config
import sqlite3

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