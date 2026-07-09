@echo off
REM Script de acceso rápido al sistema de tests
REM Uso: Ejecutar este archivo desde cualquier lugar

echo.
echo ========================================
echo   SISTEMA DE TESTS - OPTIMIZACION
echo ========================================
echo.

cd /d "%~dp0"
python tester_script.py

pause
