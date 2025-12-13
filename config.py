import sys
import configparser

# Получение значений
config = configparser.ConfigParser()
config.read('setup.ini')
# Конфигурация

OPC_SERVER_PORT = config['OPC_UA']['SERVER_PORT']
OPC_SERVER_URL = f"opc.tcp://localhost:{OPC_SERVER_PORT}"
OPC_NODE_NAME = "MV210-101.AI1"
# Настройки Modbus

MODBUS_IP = config['MODBUS']['IP']
MODBUS_PORT = int(config['MODBUS']['PORT'])
MODBUS_ADDRESS = int(config['MODBUS']['ADDRESS'])
MODBUS_UNIT = int(config['MODBUS']['UNIT'])
# # Настройки БД

DB_CONFIG = {
    "host": config['SQLITE']['HOST'],
    "database": config['SQLITE']['DATABASE'],
    "user": config['SQLITE']['USER'],
    "password": config['SQLITE']['PASSWORD']
    }

# Настройки логирования
LOGGING_ENABLED = config.getboolean('LOGGING', 'ENABLED', fallback=True)
LOG_LEVEL = config.get('LOGGING', 'LEVEL', fallback='INFO')
LOG_FILE = config.get('LOGGING', 'LOG_FILE', fallback='app.log')
LOG_TO_CONSOLE = config.getboolean('LOGGING', 'LOG_TO_CONSOLE', fallback=True)