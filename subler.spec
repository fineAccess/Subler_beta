# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_data_files

datas = []
binaries = []
hiddenimports = []

# Собираем все данные и зависимости для PySide6
tmp = collect_all('PySide6')
datas += tmp[0]
binaries += tmp[1]
hiddenimports += tmp[2]

# Собираем faster-whisper (включая VAD-модель silero_vad.onnx)
tmp = collect_all('faster_whisper')
datas += tmp[0]
binaries += tmp[1]
hiddenimports += tmp[2]

# Собираем silero-vad (включая модель .onnx и скрытые модули)
tmp = collect_all('silero_vad')
datas += tmp[0]
binaries += tmp[1]
hiddenimports += tmp[2]
# Принудительно добавляем скрытые импорты, которые PyInstaller не видит
hiddenimports += ['silero_vad', 'silero_vad.data', 'importlib_resources', 'onnxruntime']

# Добавляем sounddevice и остальное
hiddenimports += ['sounddevice', 'langdetect', 'miniupnpc']

# Собираем CTranslate2 (движок инференса)
tmp = collect_all('ctranslate2')
datas += tmp[0]
binaries += tmp[1]
hiddenimports += tmp[2]

# Собираем Argos Translate (пакеты языков, словари)
tmp = collect_all('argostranslate')
datas += tmp[0]
binaries += tmp[1]
hiddenimports += tmp[2]

# Добавляем sounddevice и silero-vad
hiddenimports += ['sounddevice', 'silero_vad', 'langdetect', 'miniupnpc']

# Добавляем файлы данных для argostranslate
datas += collect_data_files('argostranslate')

a = Analysis(
    ['src/main.py'], # Точка входа в ваше приложение
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Subler_beta',
    icon='app.ico',  # <--- ДОБАВИТЬ ВОТ ЭТУ СТРОКУ
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False, 
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Subler_beta',
)
