@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run 01_SETUP_WINDOWS.cmd first in this folder.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m relay finish --live-smoke
if errorlevel 1 (
  echo CHECKS STOPPED. Read reports\v3_4_local_checks\latest.json.
  echo Run 07_COLLECT_RESULTS.cmd to collect the current error and logs.
  echo Then send RELAY_REVIEW_BUNDLE.zip for review.
  pause
  exit /b 1
)
echo Software checks and the live regression preflight passed.
echo Next: 05_COMPLETE_PROJECT.cmd
pause
