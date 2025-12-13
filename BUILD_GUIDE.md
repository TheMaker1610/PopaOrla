# Руководство по сборке исполняемых файлов KM4

## Обзор

Проект разделён на два независимых исполняемых файла:

1. **KM4_server.exe** - Серверное приложение (консольное)
   - Подключение к Modbus устройству
   - OPC UA сервер
   - Сбор данных в базу данных
   - Логирование

2. **KM4_client.exe** - Клиентское приложение (GUI)
   - Графический интерфейс
   - Подключение к OPC UA серверу
   - Визуализация данных
   - Экспорт данных

## Требования для сборки

### Установленное ПО

- Python 3.8 или выше
- pip (менеджер пакетов Python)

### Зависимости Python

Установите все необходимые пакеты:

```bash
pip install pyinstaller
pip install opcua
pip install pymodbus
pip install PyQt5
pip install matplotlib
```

Или используйте файл requirements.txt (если есть):

```bash
pip install -r requirements.txt
```

## Сборка исполняемых файлов

### Метод 1: Автоматическая сборка (Рекомендуется)

Используйте скрипт `build_executables.py`:

```bash
# Собрать оба файла
python build_executables.py

# Собрать только сервер
python build_executables.py --server

# Собрать только клиент
python build_executables.py --client

# Очистить временные файлы
python build_executables.py --clean
```

### Метод 2: Ручная сборка

#### Сборка сервера

```bash
pyinstaller build_server.spec --clean
```

Результат: `dist/KM4_server.exe`

#### Сборка клиента

```bash
pyinstaller build_client.spec --clean
```

Результат: `dist/KM4_client.exe`

## Структура файлов после сборки

```
dist/
├── KM4_server.exe    # Серверное приложение
└── KM4_client.exe    # Клиентское приложение

KM4_Distribution/     # Пакет для распространения (если создан)
├── KM4_server.exe
├── KM4_client.exe
├── setup.ini
└── README.txt
```

## Настройка перед сборкой

### Включение конфигурационного файла

По умолчанию `setup.ini` включается в сборку. Для изменения отредактируйте `.spec` файлы:

```python
datas=[
    ('setup.ini', '.'),  # Включить setup.ini
    ('другой_файл.txt', '.'),  # Добавить другие файлы
],
```

### Добавление иконок

Для добавления иконок к exe файлам:

1. Создайте иконки `server_icon.ico` и `client_icon.ico`
2. Отредактируйте `.spec` файлы:

```python
icon='server_icon.ico',  # Для сервера
icon='client_icon.ico',  # Для клиента
```

### Скрытые импорты

Если при запуске exe возникают ошибки импорта, добавьте модули в `hiddenimports`:

```python
hiddenimports=[
    'opcua',
    'pymodbus',
    'модуль_который_не_найден',
],
```

## Тестирование собранных файлов

### Тест сервера

1. Скопируйте `setup.ini` в папку с `KM4_server.exe`
2. Запустите в терминале:

```bash
cd dist
KM4_server.exe
```

3. Проверьте вывод:
   - Инициализация БД
   - Запуск OPC UA сервера
   - Подключение к Modbus

### Тест клиента

1. Убедитесь, что сервер запущен
2. Скопируйте `setup.ini` в папку с `KM4_client.exe`
3. Запустите `KM4_client.exe`
4. Проверьте:
   - Открытие GUI
   - Подключение к OPC UA серверу
   - Отображение данных

## Оптимизация размера exe

### UPX сжатие

UPX уже включен в `.spec` файлы:

```python
upx=True,
```

Для отключения установите `upx=False`.

### Однофайловая сборка

По умолчанию используется однофайловая сборка (все в одном exe).

Для многофайловой сборки измените в `.spec`:

```python
exe = EXE(
    pyz,
    a.scripts,
    # Закомментируйте эти строки:
    # a.binaries,
    # a.zipfiles,
    # a.datas,
    ...
)

# И добавьте:
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    name='KM4_server'
)
```

## Устранение проблем

### Ошибка: "PyInstaller not found"

```bash
pip install pyinstaller
```

### Ошибка: "Module not found" при запуске exe

Добавьте модуль в `hiddenimports` в соответствующем `.spec` файле.

### Большой размер exe файла

1. Включите UPX сжатие
2. Исключите ненужные модули в `excludes`
3. Используйте многофайловую сборку

### Антивирус блокирует exe

Это нормальное поведение для только что собранных exe файлов.

Решения:
1. Добавьте exe в исключения антивируса
2. Подпишите exe цифровой подписью
3. Распространяйте через доверенные каналы

## Распространение

### Минимальный пакет

Для работы необходимо:
- `KM4_server.exe`
- `KM4_client.exe`
- `setup.ini`

### Полный пакет

Используйте `python build_executables.py` для создания `KM4_Distribution/`:

```
KM4_Distribution/
├── KM4_server.exe
├── KM4_client.exe
├── setup.ini
└── README.txt
```

Упакуйте в zip архив:

```bash
zip -r KM4_v1.0.zip KM4_Distribution/
```

## Версионирование

Для добавления версии в exe файлы создайте `version.txt`:

```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    ...
  ),
  ...
)
```

И добавьте в `.spec`:

```python
exe = EXE(
    ...
    version='version.txt',
)
```

## Автоматизация сборки

### GitHub Actions (пример)

```yaml
name: Build EXE

on: [push]

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pip install pyinstaller
      - run: python build_executables.py
      - uses: actions/upload-artifact@v2
        with:
          name: KM4_executables
          path: KM4_Distribution/
```

## Поддержка

При возникновении проблем:

1. Проверьте логи сборки PyInstaller
2. Убедитесь, что все зависимости установлены
3. Проверьте `setup.ini` на корректность
4. Просмотрите файл `app.log` для серверных ошибок

## Дополнительные ресурсы

- [Документация PyInstaller](https://pyinstaller.org/)
- [PyInstaller на GitHub](https://github.com/pyinstaller/pyinstaller)
- [FAQ PyInstaller](https://pyinstaller.org/en/stable/when-things-go-wrong.html)
