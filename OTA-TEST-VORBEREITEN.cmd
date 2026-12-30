@echo off
setlocal
cd /d "%~dp0"
echo PHANTOM MESH - lokaler OTA-Beta-Test
echo Der private Schluessel bleibt auf diesem Computer.
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -m pip install cryptography
if errorlevel 1 goto failure
py -3 tools\prepare_test.py
if errorlevel 1 goto failure
goto done
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python -m pip install cryptography
if errorlevel 1 goto failure
python tools\prepare_test.py
if errorlevel 1 goto failure
goto done
:missing
echo Python 3 fehlt. Installiere Python von https://www.python.org/downloads/ und starte erneut.
goto failure
:failure
echo Vorgang nicht abgeschlossen. Bitte Fehlermeldung pruefen.
pause
exit /b 1
:done
echo Vorgang erfolgreich. Nur die drei Release-Dateien hochladen, nie private.pem.
pause
exit /b 0
