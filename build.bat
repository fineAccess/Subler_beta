@echo off
chcp 65001 >nul
echo ===================================================
echo   СБОРКА SUBLER_BETA И СОЗДАНИЕ УСТАНОВЩИКА
echo ===================================================
echo.

if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "Subler_beta.zip" del /q "Subler_beta.zip"

echo [1/4] Сборка через PyInstaller...
call .venv\Scripts\activate
pyinstaller subler.spec --noconfirm --clean

if not exist "dist\Subler_beta\Subler_beta.exe" (
    echo [ОШИБКА] Сборка не удалась!
    pause
    exit /b
)

echo [2/4] Генерация файла установки (install.bat)...
(
echo @echo off
echo chcp 65001 ^>nul
echo echo Установка Subler_beta...
echo set TARGET_DIR=%%LOCALAPPDATA%%\Subler_beta
echo.
echo if exist "%%TARGET_DIR%%" rmdir /s /q "%%TARGET_DIR%%"
echo mkdir "%%TARGET_DIR%%"
echo xcopy /s /e /i /y * "%%TARGET_DIR%%" ^>nul
echo.
echo echo Создание ярлыка на рабочем столе...
:: Используем .NET метод для получения РЕАЛЬНОГО пути к рабочему столу (OneDrive и т.д.)
echo powershell -NoProfile -Command "$ws = New-Object -ComObject WScript.Shell; $desktop = [Environment]::GetFolderPath('Desktop'); $s = $ws.CreateShortcut($desktop + '\Subler beta.lnk'); $s.TargetPath = '%%TARGET_DIR%%\Subler_beta.exe'; $s.WorkingDirectory = '%%TARGET_DIR%%'; $s.Save()"
echo.
echo echo ==========================================
echo echo ГОТОВО! Ярлык "Subler beta" создан на рабочем столе.
echo echo ==========================================
echo pause
) > "dist\Subler_beta\install.bat"

echo [3/4] Упаковка в ZIP архив...
powershell -command "Compress-Archive -Path 'dist\Subler_beta' -DestinationPath 'Subler_beta.zip'"

echo.
echo ===================================================
echo   ГОТОВО! Файл Subler_beta.zip создан.
echo ===================================================
pause