"""
Тесты для модуля opc.py

Проверяет функциональность OPC UA сервера и клиента
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock, PropertyMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestOpcuaServer:
    """Тесты класса OpcuaServer"""

    @patch('opc.Server')
    @patch('opc.config')
    def test_opcua_server_initialization(self, mock_config, mock_server_class):
        """Проверка инициализации сервера"""
        from opc import OpcuaServer

        # Настройка моков
        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server

        # Мок для namespace
        mock_server.register_namespace.return_value = 1

        # Мок для objects
        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        # Мок для device
        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        # Мок для variable
        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём сервер
        server = OpcuaServer()

        # Проверки
        assert server.server == mock_server
        mock_server.set_endpoint.assert_called_once_with("opc.tcp://localhost:4840")
        assert server.idx == 1
        assert server.node_id == "ns=1;i=2"

    @patch('opc.Server')
    @patch('opc.config')
    def test_opcua_server_start(self, mock_config, mock_server_class):
        """Проверка запуска сервера"""
        from opc import OpcuaServer

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        mock_server.register_namespace.return_value = 1

        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём и запускаем сервер
        server = OpcuaServer()
        server.start()

        # Проверяем, что start был вызван
        mock_server.start.assert_called_once()

    @patch('opc.Server')
    @patch('opc.config')
    def test_opcua_server_stop(self, mock_config, mock_server_class):
        """Проверка остановки сервера"""
        from opc import OpcuaServer

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        mock_server.register_namespace.return_value = 1

        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём и останавливаем сервер
        server = OpcuaServer()
        server.stop()

        # Проверяем, что stop был вызван
        mock_server.stop.assert_called_once()

    @patch('opc.Server')
    @patch('opc.config')
    def test_opcua_server_update_value(self, mock_config, mock_server_class):
        """Проверка обновления значения"""
        from opc import OpcuaServer

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        mock_server.register_namespace.return_value = 1

        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём сервер
        server = OpcuaServer()

        # Обновляем значение
        test_value = 42.5
        server.update_value(test_value)

        # Проверяем, что set_value был вызван с правильным значением
        mock_variable.set_value.assert_called_once_with(test_value)

    @patch('opc.Server')
    @patch('opc.config')
    def test_opcua_server_variable_writable(self, mock_config, mock_server_class):
        """Проверка, что переменная устанавливается как записываемая"""
        from opc import OpcuaServer

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        mock_server.register_namespace.return_value = 1

        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём сервер
        server = OpcuaServer()

        # Проверяем, что set_writable был вызван
        mock_variable.set_writable.assert_called_once()


class TestOpcuaClient:
    """Тесты OPC UA клиента"""

    @patch('opc.time.sleep')
    @patch('opc.DB.save_to_DB')
    @patch('opc.Client')
    @patch('opc.config')
    def test_opcua_client_worker_connects(self, mock_config, mock_client_class, mock_save_db, mock_sleep):
        """Проверка подключения клиента"""
        from opc import opcua_client_worker

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"

        # Мок сервера для получения node_id
        mock_server = MagicMock()
        mock_server.node_id = "ns=1;i=2"

        # Мок клиента
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        # Мок узла
        mock_node = MagicMock()
        mock_client.get_node.return_value = mock_node

        # Возвращаем значение один раз, потом исключение для выхода
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                return 42.5
            else:
                raise KeyboardInterrupt()

        mock_node.get_value.side_effect = side_effect

        # Запускаем клиент
        try:
            opcua_client_worker(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем подключение
        mock_client.connect.assert_called_once()
        mock_client.disconnect.assert_called_once()

    @patch('opc.time.sleep')
    @patch('opc.DB.save_to_DB')
    @patch('opc.Client')
    @patch('opc.config')
    def test_opcua_client_worker_reads_values(self, mock_config, mock_client_class, mock_save_db, mock_sleep):
        """Проверка чтения значений клиентом"""
        from opc import opcua_client_worker

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"

        mock_server = MagicMock()
        mock_server.node_id = "ns=1;i=2"

        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        mock_node = MagicMock()
        mock_client.get_node.return_value = mock_node

        # Читаем значение один раз
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                return 42.5
            else:
                raise KeyboardInterrupt()

        mock_node.get_value.side_effect = side_effect

        # Запускаем клиент
        try:
            opcua_client_worker(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что значение было прочитано и сохранено
        mock_node.get_value.assert_called()
        mock_save_db.assert_called_once_with(42.5)

    @patch('opc.time.sleep')
    @patch('opc.DB.save_to_DB')
    @patch('opc.Client')
    @patch('opc.config')
    def test_opcua_client_worker_handles_read_error(self, mock_config, mock_client_class, mock_save_db, mock_sleep):
        """Проверка обработки ошибок чтения"""
        from opc import opcua_client_worker

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"

        mock_server = MagicMock()
        mock_server.node_id = "ns=1;i=2"

        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        mock_node = MagicMock()
        mock_client.get_node.return_value = mock_node

        # Симулируем ошибку чтения
        call_count = [0]

        def side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                raise Exception("Read error")
            else:
                raise KeyboardInterrupt()

        mock_node.get_value.side_effect = side_effect

        # Запускаем клиент
        try:
            opcua_client_worker(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что save_to_DB не был вызван из-за ошибки
        assert not mock_save_db.called

        # Но disconnect должен быть вызван
        mock_client.disconnect.assert_called_once()

    @patch('opc.time.sleep')
    @patch('opc.DB.save_to_DB')
    @patch('opc.Client')
    @patch('opc.config')
    def test_opcua_client_worker_uses_correct_node_id(self, mock_config, mock_client_class, mock_save_db, mock_sleep):
        """Проверка использования правильного NodeID"""
        from opc import opcua_client_worker

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"

        mock_server = MagicMock()
        mock_server.node_id = "ns=1;i=123"

        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        mock_node = MagicMock()
        mock_client.get_node.return_value = mock_node

        # Читаем один раз
        mock_node.get_value.side_effect = [42.5, KeyboardInterrupt()]

        # Запускаем клиент
        try:
            opcua_client_worker(mock_server)
        except KeyboardInterrupt:
            pass

        # Проверяем, что get_node был вызван с правильным node_id
        mock_client.get_node.assert_called_once_with("ns=1;i=123")

    @patch('opc.Client')
    @patch('opc.config')
    def test_opcua_client_worker_handles_connection_error(self, mock_config, mock_client_class):
        """Проверка обработки ошибки подключения"""
        from opc import opcua_client_worker

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"

        mock_server = MagicMock()
        mock_server.node_id = "ns=1;i=2"

        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        # Симулируем ошибку подключения
        mock_client.connect.side_effect = Exception("Connection failed")

        # Запускаем клиент - не должно быть необработанных исключений
        try:
            opcua_client_worker(mock_server)
        except Exception as e:
            # Исключения должны обрабатываться внутри функции
            if not isinstance(e, KeyboardInterrupt):
                pytest.fail(f"Неожиданное исключение: {e}")

        # disconnect всё равно должен быть вызван в finally
        mock_client.disconnect.assert_called_once()


class TestOpcIntegration:
    """Интеграционные тесты OPC модуля"""

    @patch('opc.Server')
    @patch('opc.config')
    def test_server_creates_correct_namespace(self, mock_config, mock_server_class):
        """Проверка создания правильного namespace"""
        from opc import OpcuaServer

        mock_config.OPC_SERVER_URL = "opc.tcp://localhost:4840"
        mock_config.OPC_NODE_NAME = "MV210-101.AI1"

        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        mock_server.register_namespace.return_value = 1

        mock_objects = MagicMock()
        mock_server.get_objects_node.return_value = mock_objects

        mock_device = MagicMock()
        mock_objects.add_object.return_value = mock_device

        mock_variable = MagicMock()
        mock_variable.nodeid.to_string.return_value = "ns=1;i=2"
        mock_device.add_variable.return_value = mock_variable

        # Создаём сервер
        server = OpcuaServer()

        # Проверяем создание namespace
        mock_server.register_namespace.assert_called_once_with("Digital Twin")
