@echo off
cd /d "%~dp0"
echo Codigo exclusivo para a demonstracao local. Valido por 5 minutos.
"%LOCALAPPDATA%\IntranetNova\venv\Scripts\python.exe" manage.py codigo_editor
echo Use em http://127.0.0.1:8051/editor/ e feche esta janela.
pause
cls
