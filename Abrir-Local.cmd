@echo off
cd /d "%~dp0"
echo Abra http://127.0.0.1:8051/ no navegador. Use Ctrl+C para encerrar.
"%LOCALAPPDATA%\IntranetNova\venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8051 --noreload
if errorlevel 1 pause
