@echo off
cd /d "%~dp0"
echo Previa isolada em http://127.0.0.1:8052/links/ - Ctrl+C para encerrar
"%LOCALAPPDATA%\IntranetNova\venv\Scripts\python.exe" previa.py runserver 127.0.0.1:8052 --noreload
if errorlevel 1 pause
