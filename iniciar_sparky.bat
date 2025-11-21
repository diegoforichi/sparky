@echo off
echo ================================================
echo   Sparky - Asistente de Feria
echo ================================================
echo.
echo Iniciando servidor...
echo.

cd /d "%~dp0"

REM Agregar ffmpeg al PATH
set PATH=C:\Users\diego\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin;%PATH%

REM Activar entorno virtual y ejecutar
call venv\Scripts\activate.bat
python feria_bot.py

pause

