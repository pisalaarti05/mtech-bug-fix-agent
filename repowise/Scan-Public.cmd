@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\..\.venv-repowise\Scripts\python.exe"
"%PY%" -B -m public_scan
if errorlevel 1 echo Incomplete scan. Keep the error for review.
pause
