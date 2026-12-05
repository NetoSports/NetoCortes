@echo off
rem Neto Cortes: abre o estudio no navegador. Deixe esta janela aberta enquanto usa.
cd /d "%~dp0"
py estudio.py %*
if errorlevel 1 pause
