#==================================================================
# ETI Patagonia - prof.martintorres@educ.ar
#==================================================================
@echo off
REM ==============================================================
REM uPLCv6_Blocks\instalar_dependencias.bat - ETI Patagonia
REM ==============================================================
cd /d %~dp0
echo.
echo ========================================
echo INSTALANDO DEPENDENCIAS
echo ========================================
echo.
pip install -r requirements.txt
echo.
echo ========================================
echo INSTALACION COMPLETADA
echo ========================================
echo.
pause