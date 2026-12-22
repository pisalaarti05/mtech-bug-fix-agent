@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\..\.venv-repowise\Scripts\python.exe"
set "DOCKER=%USERPROFILE%\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe"
set "DOCKER_CONTEXT=desktop-linux"
"%DOCKER%" info --format "{{.ServerVersion}}" || goto failed
"%DOCKER%" image inspect python:3.12.10-slim --format "{{.Id}}" >nul
if errorlevel 1 (
  choice /M "Download the free official python:3.12.10-slim image for this test"
  if errorlevel 2 goto failed
  "%DOCKER%" pull python:3.12.10-slim || goto failed
)
"%PY%" -B verify_shop.py --approve-copy --docker "%DOCKER%" --save-controls || goto failed
pause
exit /b 0
:failed
echo Verification incomplete. Keep the error message for review.
pause
exit /b 1
