@echo off
setlocal
cd /d "%~dp0"
echo PHANTOM MESH - einmalige GitHub-Einrichtung
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import cryptography" >nul 2>nul
if errorlevel 1 py -3 -m pip install cryptography
py -3 tools\setup_github_key.py
goto done
:python
python -c "import cryptography" >nul 2>nul
if errorlevel 1 python -m pip install cryptography
python tools\setup_github_key.py
:done
if errorlevel 1 echo Einrichtung nicht abgeschlossen. Bitte Meldung pruefen.
pause
