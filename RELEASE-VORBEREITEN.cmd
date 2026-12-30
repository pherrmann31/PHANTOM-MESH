@echo off
setlocal
cd /d "%~dp0"
echo PHANTOM MESH - Update vorbereiten (ein normaler Release)
echo Der private Schluessel bleibt ausschliesslich auf Deinem Computer.
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import cryptography" >nul 2>nul
if not errorlevel 1 goto launchpy
py -3 -m pip install cryptography
if errorlevel 1 goto failure
:launchpy
py -3 tools\prepare_test.py
if errorlevel 1 goto failure
goto done
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python -c "import cryptography" >nul 2>nul
if not errorlevel 1 goto launchpython
python -m pip install cryptography
if errorlevel 1 goto failure
:launchpython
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
