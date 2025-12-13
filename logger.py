import logging
import functools
import time
from typing import Callable, Any
import configparser

# Читаем конфигурацию
config = configparser.ConfigParser()
config.read('setup.ini')

# Получаем настройки логирования
LOGGING_ENABLED = config.getboolean('LOGGING', 'ENABLED', fallback=True)
LOG_LEVEL = config.get('LOGGING', 'LEVEL', fallback='INFO')
LOG_FILE = config.get('LOGGING', 'LOG_FILE', fallback='app.log')
LOG_TO_CONSOLE = config.getboolean('LOGGING', 'LOG_TO_CONSOLE', fallback=True)

# Настройка логгера
logger = logging.getLogger('AppLogger')
logger.setLevel(getattr(logging, LOG_LEVEL.upper()))

# Формат логов
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Обработчик для файла
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Обработчик для консоли
if LOG_TO_CONSOLE:
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)


def log_method(func: Callable) -> Callable:
    """
    Декоратор для логирования вызовов методов/функций

    Логирует:
    - Имя функции
    - Переданные аргументы
    - Время выполнения
    - Результат или исключение
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        # Проверяем, включено ли логирование
        if not LOGGING_ENABLED:
            return func(*args, **kwargs)

        # Формируем информацию об аргументах
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{k}={v!r}" for k, v in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)

        # Логируем начало выполнения
        logger.info(f"Вызов функции {func.__name__}({signature})")

        start_time = time.time()
        try:
            # Выполняем функцию
            result = func(*args, **kwargs)

            # Логируем успешное завершение
            elapsed_time = time.time() - start_time
            logger.info(
                f"Функция {func.__name__} завершена успешно за {elapsed_time:.4f}с. "
                f"Результат: {result!r}"
            )
            return result

        except Exception as e:
            # Логируем исключение
            elapsed_time = time.time() - start_time
            logger.error(
                f"Ошибка в функции {func.__name__} после {elapsed_time:.4f}с: "
                f"{type(e).__name__}: {str(e)}",
                exc_info=True
            )
            raise

    return wrapper


def log_class_methods(cls):
    """
    Декоратор класса для логирования всех его методов
    """
    if not LOGGING_ENABLED:
        return cls

    for attr_name in dir(cls):
        # Пропускаем приватные и магические методы
        if attr_name.startswith('_'):
            continue

        attr = getattr(cls, attr_name)

        # Применяем декоратор только к методам
        if callable(attr):
            setattr(cls, attr_name, log_method(attr))

    return cls


def set_logging_enabled(enabled: bool):
    """
    Динамическое включение/отключение логирования
    """
    global LOGGING_ENABLED
    LOGGING_ENABLED = enabled
    logger.info(f"Логирование {'включено' if enabled else 'отключено'}")


def get_logger():
    """
    Получить экземпляр логгера для ручного логирования
    """
    return logger
