"""
Скрипт для компиляции Bybit Crypto Trader в исполняемый файл Windows (.exe)
"""
import subprocess
import sys
import os
from pathlib import Path

def install_pyinstaller():
    """Установить PyInstaller если его нет"""
    try:
        import PyInstaller
        print("✅ PyInstaller уже установлен")
    except ImportError:
        print("📦 Установка PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller установлен успешно")

def create_build_config():
    """Создать spec файл для PyInstaller"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['run_trader_gui.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('README.md', '.'),
        ('.env.example', '.'),
    ],
    hiddenimports=[
        'tkinter',
        'ttkbootstrap', 
        'matplotlib.backends.backend_tkagg',
        'PIL._tkinter_finder',
        'pybit',
        'requests',
        'schedule',
        'colorama',
        'pandas',
        'numpy'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['test', 'tests', 'testing'],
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
    name='BybitCryptoTrader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Окно консоли не показывать
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='trader_icon.ico' if os.path.exists('trader_icon.ico') else None,
    version='version_info.txt' if os.path.exists('version_info.txt') else None,
)
'''
    
    with open('bybit_trader.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Создан файл конфигурации bybit_trader.spec")

def create_version_info():
    """Создать информацию о версии"""
    version_info = '''# UTF-8
#
# For more details about fixed file info 'ffi' see:
# http://msdn.microsoft.com/en-us/library/ms646997.aspx
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(2,0,0,0),
    prodvers=(2,0,0,0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Bybit Crypto Trader'),
        StringStruct(u'FileDescription', u'Автоматический трейдер для Bybit'),
        StringStruct(u'FileVersion', u'2.0.0.0'),
        StringStruct(u'InternalName', u'BybitCryptoTrader'),
        StringStruct(u'LegalCopyright', u'Copyright © 2024'),
        StringStruct(u'OriginalFilename', u'BybitCryptoTrader.exe'),
        StringStruct(u'ProductName', u'Bybit Crypto Trader'),
        StringStruct(u'ProductVersion', u'2.0.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
    
    with open('version_info.txt', 'w', encoding='utf-8') as f:
        f.write(version_info)
    
    print("✅ Создана информация о версии version_info.txt")

def build_executable():
    """Собрать исполняемый файл"""
    print("🔨 Начало сборки исполняемого файла...")
    
    # Очищаем старые файлы сборки
    for folder in ['build', 'dist', '__pycache__']:
        if os.path.exists(folder):
            import shutil
            shutil.rmtree(folder)
            print(f"🗑️  Удалена папка {folder}")
    
    # Запускаем PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm", 
        "bybit_trader.spec"
    ]
    
    print("⚙️  Выполнение команды:", " ".join(cmd))
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Сборка завершена успешно!")
            
            exe_path = Path("dist/BybitCryptoTrader.exe")
            if exe_path.exists():
                size_mb = exe_path.stat().st_size / (1024 * 1024)
                print(f"📦 Исполняемый файл создан: {exe_path}")
                print(f"📊 Размер файла: {size_mb:.1f} MB")
                
                # Создаем папку для распространения
                dist_folder = Path("distribution")
                dist_folder.mkdir(exist_ok=True)
                
                # Копируем exe файл
                import shutil
                shutil.copy2(exe_path, dist_folder / "BybitCryptoTrader.exe")
                shutil.copy2("README.md", dist_folder / "README.md")
                shutil.copy2(".env.example", dist_folder / ".env.example")
                
                print(f"📁 Файлы для распространения созданы в папке: {dist_folder}")
                print("\n🎉 Готово! Теперь можно распространять BybitCryptoTrader.exe")
                
            else:
                print("❌ Файл .exe не найден после сборки")
        else:
            print("❌ Ошибка при сборке:")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            
    except Exception as e:
        print(f"❌ Критическая ошибка при сборке: {str(e)}")

def main():
    """Главная функция"""
    print("🚀 Bybit Crypto Trader - Сборка исполняемого файла")
    print("=" * 60)
    
    # Проверяем, что мы в правильной папке
    required_files = ['run_trader_gui.py', 'gui_main.py', 'bybit_crypto_trader.py']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Отсутствуют файлы: {', '.join(missing_files)}")
        print("Убедитесь, что запускаете скрипт в папке с исходным кодом")
        return
    
    try:
        # Шаг 1: Установка PyInstaller
        install_pyinstaller()
        
        # Шаг 2: Создание конфигурации
        create_build_config()
        create_version_info()
        
        # Шаг 3: Сборка
        build_executable()
        
    except KeyboardInterrupt:
        print("\n⏹️  Сборка прервана пользователем")
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {str(e)}")

if __name__ == "__main__":
    main()