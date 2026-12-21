@echo off
setlocal
cd /d "%~dp0"
python -X utf8 research\v2\windows_replay.py
if errorlevel 1 echo Replay stopped. Keep the error message for review.
pause
