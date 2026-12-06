@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run 01_SETUP_WINDOWS.cmd first in this folder.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m relay complete
if errorlevel 1 (
  echo COMPLETION STOPPED. Completed traces and failure reports were retained.
  echo Read the error above, then run 07_COLLECT_RESULTS.cmd.
  echo Send its RELAY_REVIEW_BUNDLE.zip for review.
  pause
  exit /b 1
)
start "" "reports\v3_4_submission\index.html"
echo Completed. Report, presentation, figures and demo notes are in reports\v3_4_submission.
echo Send RELAY_REVIEW_BUNDLE.zip for the final results review.
pause
