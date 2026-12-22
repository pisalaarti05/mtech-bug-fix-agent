@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\..\.venv-repowise\Scripts\python.exe"
if not exist "%PY%" (
 echo Create the Python environment described in README.md.
 pause
 exit /b 1
)
"%PY%" -B desktop.py
if errorlevel 1 pause
