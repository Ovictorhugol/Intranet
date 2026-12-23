@echo off
cd /d "%~dp0"
echo Acesso editorial ao carrossel da previa da porta 8052. Uso unico.
"%LOCALAPPDATA%\IntranetNova\venv\Scripts\python.exe" previa.py codigo_editor
pause
cls
