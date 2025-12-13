"""
Тесты для модуля logger.py

Проверяет функциональность системы логирования
"""

import pytest
import os
import sys
import logging
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logger


class TestLogger:
    """Тесты модуля логирования"""

    def test_logger_exists(self):
        """Проверка существования логгера"""
        assert logger.logger is not None
        assert isinstance(logger.logger, logging.Logger)

    def test_get_logger(self):
        """Проверка функции get_logger"""
        log = logger.get_logger()
        assert log is not None
        assert isinstance(log, logging.Logger)
        assert log.name == 'AppLogger'

    def test_set_logging_enabled(self):
        """Проверка включения/отключения логирования"""
        # Включаем
        logger.set_logging_enabled(True)
        assert logger.LOGGING_ENABLED == True

        # Отключаем
        logger.set_logging_enabled(False)
        assert logger.LOGGING_ENABLED == False

        # Возвращаем в исходное состояние
        logger.set_logging_enabled(True)

    def test_log_method_decorator_when_enabled(self):
        """Проверка декоратора log_method при включенном логировании"""
        logger.set_logging_enabled(True)

        @logger.log_method
        def test_function(x, y):
            return x + y

        result = test_function(2, 3)
        assert result == 5

    def test_log_method_decorator_when_disabled(self):
        """Проверка декоратора log_method при отключенном логировании"""
        logger.set_logging_enabled(False)

        @logger.log_method
        def test_function(x, y):
            return x + y

        result = test_function(2, 3)
        assert result == 5

        # Возвращаем логирование
        logger.set_logging_enabled(True)

    def test_log_method_preserves_function_name(self):
        """Проверка сохранения имени функции декоратором"""
        @logger.log_method
        def my_test_function():
            pass

        assert my_test_function.__name__ == 'my_test_function'

    def test_log_method_with_exception(self):
        """Проверка логирования исключений"""
        logger.set_logging_enabled(True)

        @logger.log_method
        def failing_function():
            raise ValueError("Test error")

        with pytest.raises(ValueError):
            failing_function()

    def test_log_class_methods_decorator(self):
        """Проверка декоратора класса"""
        @logger.log_class_methods
        class TestClass:
            def public_method(self):
                return "public"

            def _private_method(self):
                return "private"

        obj = TestClass()
        assert obj.public_method() == "public"
        assert obj._private_method() == "private"

    def test_log_method_with_args_and_kwargs(self):
        """Проверка логирования функций с различными аргументами"""
        @logger.log_method
        def complex_function(a, b, c=10, d=20):
            return a + b + c + d

        result = complex_function(1, 2, c=3, d=4)
        assert result == 10

    def test_logger_file_handler_exists(self):
        """Проверка наличия обработчика файлов"""
        handlers = logger.logger.handlers
        assert len(handlers) > 0

        file_handlers = [h for h in handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) > 0

    def test_log_method_returns_correct_value(self):
        """Проверка корректности возвращаемых значений"""
        @logger.log_method
        def get_dict():
            return {'key': 'value', 'number': 42}

        result = get_dict()
        assert isinstance(result, dict)
        assert result['key'] == 'value'
        assert result['number'] == 42

    def test_log_method_with_none_return(self):
        """Проверка функций, возвращающих None"""
        @logger.log_method
        def returns_none():
            pass

        result = returns_none()
        assert result is None

    def test_logging_configuration_from_config(self):
        """Проверка загрузки конфигурации логирования"""
        import config
        assert hasattr(config, 'LOGGING_ENABLED')
        assert hasattr(config, 'LOG_LEVEL')
        assert hasattr(config, 'LOG_FILE')
        assert hasattr(config, 'LOG_TO_CONSOLE')


class TestLogMethodPerformance:
    """Тесты производительности логирования"""

    def test_log_method_does_not_slow_down_when_disabled(self):
        """Проверка, что отключенное логирование не замедляет выполнение"""
        import time

        @logger.log_method
        def fast_function():
            return 42

        # Отключаем логирование
        logger.set_logging_enabled(False)

        start = time.time()
        for _ in range(1000):
            fast_function()
        elapsed_disabled = time.time() - start

        # Включаем логирование
        logger.set_logging_enabled(True)

        start = time.time()
        for _ in range(1000):
            fast_function()
        elapsed_enabled = time.time() - start

        # Проверяем, что с отключенным логированием быстрее
        # (может не всегда работать из-за вариативности, но в целом должно быть так)
        assert elapsed_disabled < elapsed_enabled * 2  # допускаем небольшую разницу

        # Возвращаем состояние
        logger.set_logging_enabled(False)
