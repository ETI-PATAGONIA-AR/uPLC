@echo off
REM ==============================================================
REM uPLC_v6\run_uPLCv6.bat - ETI Patagonia - prof.martintorres@educ.ar
REM https://eti-patagonia-ar.github.io/ETI-Patagonia-ARG/index.html
REM ==============================================================
echo(
echo(   ##########  ############# ####
echo(   ##########  ############  ####
echo(   ####            ####      ####
echo(   ##########      ####      ####
echo(   ####            ####      ####
echo(   #### #   #      ####      ####
echo(   ###########     ####      ####
echo(
echo(   #########                                                              ###
echo(   ####  ####            ###                                              ###
echo(   ###    ###  #######  ####### #######   #########  ########  #########  ###  ########
echo(   #########       ####  ###        #### ###   ###  ###    ### ###   ###  ###     # ###
echo(   ###        #### ####  ###    ### ####  #######   ##     ### ###    ##  ###  ###  ###
echo(   ###        ###  ####  ##### #### ####  ######    #########  ###   ###  ### ####  ####
echo(   ###          ### ##     ###   ###  #  ##########    ####    ##     ##   #    #### ##
echo(                                         #########
echo(
echo(
echo(

cd /d %~dp0

echo Iniciando uPLC v6 "ETI Patagonia" -  prof.martintorres@educ.ar...
echo Edicion Especial para "Educadores"
echo(
echo web: https://eti-patagonia-ar.github.io/ETI-Patagonia-ARG/index.html
echo(
echo Puedes colaborar con un cafecito al Alias BANCARIO: ETI-Patagonia-Torres
echo Tu colaboracion, ayuda a que sigamos trabajando para darte mas y mejores recursos
echo(
echo(
echo Si es la primera vez, instalando dependencias...
pip install PyQtWebEngine --quiet
echo.
python main.py
pause
