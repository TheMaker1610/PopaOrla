"""
Тесты для модуля config.py

Проверяет корректность загрузки конфигурации из setup.ini
"""

import pytest
import configparser
import os
import sys

# Добавляем путь к модулям проекта
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestConfig:
    """Тесты модуля конфигурации"""

    def test_config_file_exists(self):
        """Проверка существования файла конфигурации"""
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'setup.ini'
        )
        assert os.path.exists(config_path), "Файл setup.ini не найден"

    def test_config_sections(self):
        """Проверка наличия всех необходимых секций"""
        config = configparser.ConfigParser()
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'setup.ini'
        )
        config.read(config_path)

        required_sections = ['OPC_UA', 'MODBUS', 'SQLITE', 'LOGGING']
        for section in required_sections:
            assert section in config.sections(), f"Секция {section} не найдена в конфигурации"

    def test_opc_ua_config(self):
        """Проверка параметров OPC UA"""
        config = configparser.ConfigParser()
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'setup.ini'
        )
        config.read(config_path)

        assert 'SERVER_PORT' in config['OPC_UA']
        assert 'NODE_NAME' in config['OPC_UA']

        port = config['OPC_UA']['SERVER_PORT']
        assert port.isdigit(), "SERVER_PORT должен быть числом"
        assert 1 <= int(port) <= 65535, "SERVER_PORT должен быть в диапазоне 1-65535"

    def test_modbus_config(self):
        """Проверка параметров Modbus"""
        config = configparser.ConfigParser()
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'setup.ini'
        )
        config.read(config_path)

        assert 'IP' in config['MODBUS']
        assert 'PORT' in config['MODBUS']
        assert 'ADDRESS' in config['MODBUS']
        assert 'UNIT' in config['MODBUS']

        # Проверка, что порт - число
        port = config['MODBUS']['PORT']
        assert port.isdigit(), "MODBUS PORT должен быть числом"

    def test_logging_config(self):
        """Проверка параметров логирования"""
        config = configparser.ConfigParser()
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'setup.ini'
        )
        config.read(config_path)

        assert 'ENABLED' in config['LOGGING']
        assert 'LEVEL' in config['LOGGING']
        assert 'LOG_FILE' in config['LOGGING']
        assert 'LOG_TO_CONSOLE' in config['LOGGING']

        # Проверка допустимых уровней логирования
        level = config['LOGGING']['LEVEL']
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        assert level in valid_levels, f"Уровень логирования должен быть одним из {valid_levels}"

    def test_import_config_module(self):
        """Проверка возможности импорта модуля config"""
        try:
            import config
            assert hasattr(config, 'OPC_SERVER_PORT')
            assert hasattr(config, 'MODBUS_IP')
            assert hasattr(config, 'LOGGING_ENABLED')
        except ImportError as e:
            pytest.fail(f"Не удалось импортировать модуль config: {e}")

    def test_config_values_types(self):
        """Проверка типов значений в конфигурации"""
        import config

        # Проверка OPC UA
        assert isinstance(config.OPC_SERVER_PORT, str)
        assert isinstance(config.OPC_SERVER_URL, str)
        assert isinstance(config.OPC_NODE_NAME, str)

        # Проверка Modbus
        assert isinstance(config.MODBUS_IP, str)
        assert isinstance(config.MODBUS_PORT, int)
        assert isinstance(config.MODBUS_ADDRESS, int)
        assert isinstance(config.MODBUS_UNIT, int)

        # Проверка логирования
        assert isinstance(config.LOGGING_ENABLED, bool)
        assert isinstance(config.LOG_LEVEL, str)
        assert isinstance(config.LOG_FILE, str)
        assert isinstance(config.LOG_TO_CONSOLE, bool)
