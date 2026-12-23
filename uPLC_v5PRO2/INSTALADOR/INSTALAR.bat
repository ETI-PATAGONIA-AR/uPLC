@echo off
chcp 65001 >nul
title Instalador Python 3.10 + Dependencias ETI Patagonia

echo.
echo ==========================================
echo INICIANDO INSTALADOR...
echo ==========================================
echo.

pause

:: ================================
:: Forzar modo administrador
:: ================================
net session >nul 2>&1
if %errorlevel% neq 0 (
echo Reintentando como administrador...
powershell -Command "Start-Process '%~f0' -Verb runAs"
exit
)

echo.
echo ==========================================
echo PASO 1 - Instalando Python
echo ==========================================
echo.

cd /d "%~dp0DEPENDENCIAS"

start /wait python-3.10.11-amd64.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

echo.
echo Python instalado (o ya existente).
echo.

:: ================================
:: BUSCAR PYTHON (sin depender del PATH)
:: ================================
echo Buscando Python instalado...

set PYTHON_EXE=

if exist "C:\Program Files\Python310\python.exe" set PYTHON_EXE=C:\Program Files\Python310\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python310\python.exe

if "%PYTHON_EXE%"=="" (
echo ERROR: No se encontro Python instalado.
echo.
pause
exit
)

echo Python encontrado en:
echo %PYTHON_EXE%
echo.

pause

:: ================================
:: PASO 2 - Instalar dependencias
:: ================================
echo ==========================================
echo PASO 2 - Instalando dependencias
echo ==========================================
echo.

"%PYTHON_EXE%" -m pip install --upgrade pip

"%PYTHON_EXE%" -m pip install PyQt5==5.15.10
"%PYTHON_EXE%" -m pip install Pillow==10.3.0
"%PYTHON_EXE%" -m pip install pyserial==3.5

echo.
echo ==========================================
echo VALIDANDO INSTALACION
echo ==========================================
echo.

"%PYTHON_EXE%" -c "import PyQt5, PIL, serial"
if %errorlevel% neq 0 (
echo ERROR: Fallo la instalacion de dependencias.
pause
exit
)

echo.
echo ==========================================
echo TODO LISTO ✔
echo ==========================================
echo.

pause
