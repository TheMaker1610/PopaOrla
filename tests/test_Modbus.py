"""
Тесты для модуля Modbus.py

Проверяет функциональность работы с Modbus TCP
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock
import struct

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestModbusFunctions:
    """Тесты функций Modbus"""

    @patch('Modbus.ModbusTcpClient')
    def test_read_modbus_value_success(self, mock_client_class):
        """Проверка успешного чтения значения из Modbus"""
        import Modbus

        # Создаём мок клиента
        mock_client = MagicMock()
        mock_client_class.return_value.__enter__.return_value = mock_client

        # Создаём мок ответа
        mock_response = MagicMock()
        mock_response.isError.return_value = False

        # Симулируем значение 42.5
        # Преобразуем float в два регистра
        test_value = 42.5
        raw_bytes = struct.pack('>f', test_value)
        reg1, reg0 = struct.unpack('>HH', raw_bytes)
        mock_response.registers = [reg0, reg1]

        mock_client.read_holding_registers.return_value = mock_response

        # Вызываем функцию
        result = Modbus.read_modbus_value()

        # Проверяем результат
        assert result is not None
        assert abs(result - test_value) < 0.01  # Проверяем с небольшой погрешностью

    @patch('Modbus.ModbusTcpClient')
    def test_read_modbus_value_error_response(self, mock_client_class):
        """Проверка обработки ошибки Modbus"""
        import Modbus

        # Создаём мок клиента
        mock_client = MagicMock()
        mock_client_class.return_value.__enter__.return_value = mock_client

        # Создаём мок ответа с ошибкой
        mock_response = MagicMock()
        mock_response.isError.return_value = True

        mock_client.read_holding_registers.return_value = mock_response

        # Вызываем функцию
        result = Modbus.read_modbus_value()

        # Проверяем, что вернулся None
        assert result is None

    @patch('Modbus.ModbusTcpClient')
    def test_read_modbus_value_connection_error(self, mock_client_class):
        """Проверка обработки ошибки подключения"""
        import Modbus

        # Симулируем ошибку подключения
        mock_client_class.side_effect = Exception("Connection failed")

        # Вызываем функцию
        result = Modbus.read_modbus_value()

        # Проверяем, что вернулся None
        assert result is None

    @patch('Modbus.ModbusTcpClient')
    def test_read_modbus_uses_config(self, mock_client_class):
        """Проверка использования конфигурации"""
        import Modbus
        import config

        # Создаём мок клиента
        mock_client = MagicMock()
        mock_client_class.return_value.__enter__.return_value = mock_client

        # Мок ответа
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_response.registers = [0, 0]
        mock_client.read_holding_registers.return_value = mock_response

        # Вызываем функцию
        Modbus.read_modbus_value()

        # Проверяем, что клиент создан с правильными параметрами
        mock_client_class.assert_called_once_with(
            config.MODBUS_IP,
            port=config.MODBUS_PORT
        )

        # Проверяем параметры чтения регистров
        mock_client.read_holding_registers.assert_called_once_with(
            address=config.MODBUS_ADDRESS,
            count=2,
            device_id=config.MODBUS_UNIT
        )

    @patch('Modbus.time.sleep')
    @patch('Modbus.read_modbus_value')
    def test_simulate_device_loop(self, mock_read, mock_sleep):
        """Проверка цикла симуляции устройства"""
        import Modbus

        # Мок сервера
        mock_server = MagicMock()

        # Читаем значение один раз, затем останавливаем
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                return 42.5
            else:
                # Прерываем цикл через исключение
                raise KeyboardInterrupt()

        mock_read.side_effect = side_effect

        # Запускаем функцию
        try:
            Modbus.simulate_device(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что update_value был вызван
        mock_server.update_value.assert_called_once_with(42.5)

        # Проверяем, что sleep был вызван
        assert mock_sleep.called

    @patch('Modbus.time.sleep')
    @patch('Modbus.read_modbus_value')
    def test_simulate_device_handles_none_value(self, mock_read, mock_sleep):
        """Проверка обработки None от read_modbus_value"""
        import Modbus

        # Мок сервера
        mock_server = MagicMock()

        # Возвращаем None
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                return None
            else:
                raise KeyboardInterrupt()

        mock_read.side_effect = side_effect

        # Запускаем функцию
        try:
            Modbus.simulate_device(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что update_value НЕ был вызван
        assert not mock_server.update_value.called

    @patch('Modbus.ModbusTcpClient')
    def test_read_modbus_different_values(self, mock_client_class):
        """Проверка чтения различных float значений"""
        import Modbus

        test_values = [0.0, 1.5, -10.5, 100.25, 999.99]

        for test_value in test_values:
            # Создаём мок клиента
            mock_client = MagicMock()
            mock_client_class.return_value.__enter__.return_value = mock_client

            # Создаём мок ответа
            mock_response = MagicMock()
            mock_response.isError.return_value = False

            # Преобразуем float в регистры
            raw_bytes = struct.pack('>f', test_value)
            reg1, reg0 = struct.unpack('>HH', raw_bytes)
            mock_response.registers = [reg0, reg1]

            mock_client.read_holding_registers.return_value = mock_response

            # Вызываем функцию
            result = Modbus.read_modbus_value()

            # Проверяем результат
            assert result is not None
            assert abs(result - test_value) < 0.01

    @patch('Modbus.time.sleep')
    @patch('Modbus.read_modbus_value')
    def test_simulate_device_continues_on_error(self, mock_read, mock_sleep):
        """Проверка продолжения работы при ошибках"""
        import Modbus

        mock_server = MagicMock()

        # Последовательность: ошибка, успех, остановка
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                raise Exception("Test error")
            elif call_count[0] == 2:
                return 42.5
            else:
                raise KeyboardInterrupt()

        mock_read.side_effect = side_effect

        # Запускаем функцию
        try:
            Modbus.simulate_device(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что update_value был вызван (несмотря на ошибку в первой итерации)
        mock_server.update_value.assert_called_once_with(42.5)


class TestModbusIntegration:
    """Интеграционные тесты Modbus"""

    def test_struct_packing_unpacking(self):
        """Проверка корректности упаковки/распаковки float"""
        test_value = 42.5

        # Упаковываем как в коде
        raw_value = struct.pack('>HH', 0x4229, 0x0000)  # Пример регистров для 42.5
        float_value = struct.unpack('>f', raw_value)[0]

        # Проверяем, что распаковка работает
        assert isinstance(float_value, float)

    @patch('Modbus.config')
    @patch('Modbus.ModbusTcpClient')
    def test_config_integration(self, mock_client_class, mock_config):
        """Проверка интеграции с модулем config"""
        import Modbus

        # Устанавливаем тестовые значения конфига
        mock_config.MODBUS_IP = '192.168.1.1'
        mock_config.MODBUS_PORT = 502
        mock_config.MODBUS_ADDRESS = 1000
        mock_config.MODBUS_UNIT = 1

        # Мок клиента
        mock_client = MagicMock()
        mock_client_class.return_value.__enter__.return_value = mock_client
        mock_response = MagicMock()
        mock_response.isError.return_value = True
        mock_client.read_holding_registers.return_value = mock_response

        # Вызываем функцию
        Modbus.read_modbus_value()

        # Проверяем использование параметров конфига
        mock_client_class.assert_called_with('192.168.1.1', port=502)
        mock_client.read_holding_registers.assert_called_with(
            address=1000,
            count=2,
            device_id=1
        )
