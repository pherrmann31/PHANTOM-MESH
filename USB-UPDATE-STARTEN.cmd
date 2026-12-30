@echo off
setlocal
cd /d "%~dp0"
echo PHANTOM MESH - einmaliges USB-Update
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -m pip install esptool==5.4.0
if errorlevel 1 goto error
py -3 tools\usb_migration.py
if errorlevel 1 goto error
goto done
:python
python -m pip install esptool==5.4.0
if errorlevel 1 goto error
python tools\usb_migration.py
if errorlevel 1 goto error
goto done
:error
echo Abbruch. Fehlermeldung pruefen. Backup behalten.
pause
exit /b 1
:done
pause
