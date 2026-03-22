@echo off
setlocal EnableDelayedExpansion
title LB SYSTEM - Backup Manager v1.0
color 0A

pushd "%~dp0"

:: Verificar Python
python --version >nul 2>&1
if %errorLevel% NEQ 0 (
    py --version >nul 2>&1
    if %errorLevel% NEQ 0 (
        color 0C
        cls
        echo.
        echo   [ERROR] Python no esta instalado o no esta en el PATH.
        echo.
        echo   Solucion:
        echo     1. Descarga Python desde https://python.org/downloads
        echo     2. Durante la instalacion: marca "Add Python to PATH"
        echo     3. Volve a ejecutar este archivo.
        echo.
        pause & popd & exit /b 1
    )
    set "PY=py"
) else (
    set "PY=python"
)

:: Verificar que el .py este en la misma carpeta
if not exist "backup_manager.py" (
    color 0C
    cls
    echo.
    echo   [ERROR] No se encontro backup_manager.py
    echo   Carpeta actual: %cd%
    echo.
    pause & popd & exit /b 1
)

:: Ejecutar el script (el banner lo muestra Python)
!PY! backup_manager.py

if %errorLevel% NEQ 0 (
    color 0C
    echo.
    echo   [ERROR] El script termino con un error. Codigo: %errorLevel%
    echo   Revisa el mensaje de arriba.
    echo.
)

pause
popd
exit /b 0
