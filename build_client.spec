# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller spec файл для KM4_client.exe

Использование:
    pyinstaller build_client.spec
"""

block_cipher = None

a = Analysis(
    ['KM4_client.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('setup.ini', '.'),  # Включаем конфигурационный файл
    ],
    hiddenimports=[
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtWidgets',
        'PyQt5.QtGui',
        'matplotlib',
        'matplotlib.backends.backend_qt5agg',
        'sqlite3',
        'configparser',
        'logging',
        'opcua',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'pymodbus',  # Исключаем Modbus для клиента (не нужен)
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='KM4_client',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUI приложение (без консоли)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Можно добавить иконку: icon='client_icon.ico'
)
