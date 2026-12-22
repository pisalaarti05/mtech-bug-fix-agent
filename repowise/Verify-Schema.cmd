@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\..\.venv-repowise\Scripts\python.exe"
set "DOCKER_CONTEXT=desktop-linux"
"%PY%" -B -m study.schema_trials "%USERPROFILE%\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe"
if errorlevel 1 (
 echo HOLD - keep the error for review.
 pause
 exit /b 1
)
pause
