# Быстрый старт тестирования

## Установка

1. Установите зависимости для тестирования:

```bash
pip install -r requirements-test.txt
```

## Запуск тестов

### Все тесты

```bash
python run_tests.py
```

или просто:

```bash
pytest
```

### Конкретный модуль

```bash
python run_tests.py --module DB
python run_tests.py --module logger
python run_tests.py --module Modbus
python run_tests.py --module opc
python run_tests.py --module config
```

### С отчётом о покрытии

```bash
python run_tests.py --coverage
```

После выполнения откройте `htmlcov/index.html` для просмотра отчёта.

## Структура тестов

```
tests/
├── test_config.py    # Тесты конфигурации (7 тестов)
├── test_logger.py    # Тесты логирования (13 тестов)
├── test_DB.py        # Тесты БД (11 тестов)
├── test_Modbus.py    # Тесты Modbus (10 тестов)
└── test_opc.py       # Тесты OPC UA (10 тестов)

Всего: ~51 тест
```

## Что покрывают тесты

✅ **config.py** - валидация конфигурации
✅ **logger.py** - система логирования
✅ **DB.py** - работа с базой данных
✅ **Modbus.py** - чтение данных по Modbus TCP
✅ **opc.py** - OPC UA сервер и клиент

## Особенности

- 🔒 **Изолированные тесты** - используют временные БД и моки
- 🚀 **Быстрые** - логирование автоматически отключено
- 📊 **Покрытие кода** - измерение процента покрытия
- 🎯 **Детальные** - проверка граничных случаев и ошибок

## Полезные команды

```bash
# Подробный вывод
python run_tests.py --verbose

# Остановиться на первой ошибке
python run_tests.py --failfast

# Показать медленные тесты
python run_tests.py --slow

# Только неудавшиеся тесты
python run_tests.py --failed
```

## Помощь

Для полной документации см. `TESTING_README.md`

Для списка всех опций:

```bash
python run_tests.py --help
```
