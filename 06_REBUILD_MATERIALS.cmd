@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run 01_SETUP_WINDOWS.cmd first in this project folder.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m relay materials --folder runs\v3_4_assessment
if errorlevel 1 (
  echo Materials could not be generated. Read the error above.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m relay collect
if errorlevel 1 (
  echo Report materials were written, but the review bundle could not be collected.
  echo Read the error above, then run 07_COLLECT_RESULTS.cmd.
  pause
  exit /b 1
)
start "" "reports\v3_4_submission\index.html"
echo Materials regenerated from saved traces. No model calls were made.
pause
