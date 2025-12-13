# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller spec файл для KM4_server.exe

Использование:
    pyinstaller build_server.spec
"""

block_cipher = None

a = Analysis(
    ['KM4_server.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('setup.ini', '.'),  # Включаем конфигурационный файл
    ],
    hiddenimports=[
        'opcua',
        'pymodbus',
        'pymodbus.client',
        'sqlite3',
        'configparser',
        'logging',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'PyQt5',  # Исключаем GUI библиотеки для сервера
        'matplotlib',
        'tkinter',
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
    name='KM4_server',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Консольное приложение
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Можно добавить иконку: icon='server_icon.ico'
)
