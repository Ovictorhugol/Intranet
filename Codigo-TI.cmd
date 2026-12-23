@echo off
cd /d "%~dp0"
echo Codigo de uso unico da TI para testar a previa local. Valido por 5 minutos.
"%LOCALAPPDATA%\IntranetNova\venv\Scripts\python.exe" previa.py codigo_ti
if errorlevel 1 pause
echo Use em http://127.0.0.1:8052/ti/links/ e feche esta janela.
pause
cls
