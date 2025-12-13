"""
Тесты для модуля DB.py

Проверяет функциональность работы с базой данных
"""

import pytest
import os
import sys
import sqlite3
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestDatabaseFunctions:
    """Тесты функций базы данных"""

    @patch('DB.sqlite3.connect')
    def test_setup_DB_creates_table(self, mock_connect):
        """Проверка создания таблицы в БД"""
        import DB

        # Мок соединения и курсора
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        DB.setup_DB()

        # Проверяем, что execute был вызван с CREATE TABLE
        assert mock_cursor.execute.called
        call_args = str(mock_cursor.execute.call_args)
        assert 'CREATE TABLE' in call_args

        # Проверяем, что коммит и закрытие были вызваны
        assert mock_conn.commit.called
        assert mock_conn.close.called

    @patch('DB.sqlite3.connect')
    def test_save_to_DB(self, mock_connect):
        """Проверка сохранения данных в БД"""
        import DB

        # Мок соединения и курсора
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        test_value = 42.5
        DB.save_to_DB(test_value)

        # Проверяем, что execute был вызван с INSERT
        assert mock_cursor.execute.called
        call_args = str(mock_cursor.execute.call_args)
        assert 'INSERT' in call_args
        assert str(test_value) in call_args

        # Проверяем коммит и закрытие
        assert mock_conn.commit.called
        assert mock_conn.close.called

    def test_save_to_DB_with_real_db(self, temp_db):
        """Тест сохранения в реальную БД"""
        import DB

        with patch('DB.sqlite3.connect') as mock_connect:
            # Используем реальное соединение с временной БД
            mock_connect.return_value = sqlite3.connect(temp_db)

            # Сохраняем значение
            DB.save_to_DB(25.5)

            # Проверяем, что данные сохранились
            conn = sqlite3.connect(temp_db)
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM test")
            result = cursor.fetchone()
            conn.close()

            assert result is not None
            assert result[0] == 25.5

    def test_load_data_empty_database(self, temp_db):
        """Проверка загрузки из пустой БД"""
        import DB

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            data = DB.load_data()
            assert data == []

    def test_load_data_with_records(self, temp_db):
        """Проверка загрузки данных с записями"""
        import DB

        # Добавляем тестовые данные
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        test_data = [
            (datetime.now(), 20.0, 'Test.AI1', 'modbus'),
            (datetime.now(), 21.5, 'Test.AI1', 'modbus'),
        ]
        cursor.executemany(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            test_data
        )
        conn.commit()
        conn.close()

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            data = DB.load_data()
            assert len(data) == 2
            assert data[0][1] == 20.0
            assert data[1][1] == 21.5

    def test_get_all_devices_empty(self, temp_db):
        """Проверка получения устройств из пустой БД"""
        import DB

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            devices = DB.get_all_devices()
            assert devices == []

    def test_get_all_devices_with_data(self, temp_db):
        """Проверка получения списка устройств"""
        import DB

        # Добавляем данные для разных устройств
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        test_data = [
            (datetime.now(), 20.0, 'Device1.AI1', 'modbus'),
            (datetime.now(), 21.5, 'Device2.AI1', 'modbus'),
            (datetime.now(), 22.0, 'Device1.AI1', 'modbus'),
        ]
        cursor.executemany(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            test_data
        )
        conn.commit()
        conn.close()

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            devices = DB.get_all_devices()
            assert len(devices) == 2
            assert 'Device1.AI1' in devices
            assert 'Device2.AI1' in devices

    def test_load_data_by_device(self, temp_db):
        """Проверка загрузки данных для конкретного устройства"""
        import DB

        # Добавляем данные
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        test_data = [
            (datetime.now(), 20.0, 'Device1.AI1', 'modbus'),
            (datetime.now(), 21.5, 'Device2.AI1', 'modbus'),
            (datetime.now(), 22.0, 'Device1.AI1', 'modbus'),
        ]
        cursor.executemany(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            test_data
        )
        conn.commit()
        conn.close()

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            data = DB.load_data_by_device('Device1.AI1')
            assert len(data) == 2
            assert all(row[1] in [20.0, 22.0] for row in data)

    def test_load_data_multiple_devices(self, temp_db):
        """Проверка загрузки данных для нескольких устройств"""
        import DB

        # Добавляем данные
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        test_data = [
            (datetime.now(), 20.0, 'Device1.AI1', 'modbus'),
            (datetime.now(), 21.5, 'Device2.AI1', 'modbus'),
            (datetime.now(), 22.0, 'Device3.AI1', 'modbus'),
        ]
        cursor.executemany(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            test_data
        )
        conn.commit()
        conn.close()

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            result = DB.load_data_multiple_devices(['Device1.AI1', 'Device2.AI1'])
            assert len(result) == 2
            assert 'Device1.AI1' in result
            assert 'Device2.AI1' in result
            assert len(result['Device1.AI1']) == 1
            assert len(result['Device2.AI1']) == 1

    def test_load_data_multiple_devices_empty_list(self, temp_db):
        """Проверка с пустым списком устройств"""
        import DB

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            result = DB.load_data_multiple_devices([])
            assert result == {}

    def test_load_data_by_time_range(self, temp_db):
        """Проверка загрузки данных по временному диапазону"""
        import DB

        # Добавляем данные с разным временем
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        base_time = datetime.now()
        test_data = [
            ((base_time - timedelta(hours=2)).isoformat(), 20.0, 'Device1.AI1', 'modbus'),
            ((base_time - timedelta(hours=1)).isoformat(), 21.5, 'Device1.AI1', 'modbus'),
            (base_time.isoformat(), 22.0, 'Device1.AI1', 'modbus'),
        ]
        cursor.executemany(
            "INSERT INTO test (timestamp, value, tag_name, source) VALUES (?, ?, ?, ?)",
            test_data
        )
        conn.commit()
        conn.close()

        with patch('DB.sqlite3.connect') as mock_connect:
            mock_connect.return_value = sqlite3.connect(temp_db)

            # Загружаем данные за последний час
            start_time = base_time - timedelta(hours=1, minutes=30)
            data = DB.load_data_by_time_range(start_time=start_time)

            # Должны получить 2 последние записи
            assert len(data) >= 2

    @patch('DB.sqlite3.connect')
    def test_database_error_handling(self, mock_connect):
        """Проверка обработки ошибок БД"""
        import DB

        # Симулируем ошибку подключения
        mock_connect.side_effect = Exception("Database error")

        # Функция не должна падать, а обработать исключение
        try:
            DB.setup_DB()
        except:
            # Если исключение пробросилось, тест провален
            pytest.fail("setup_DB должна обрабатывать исключения")
