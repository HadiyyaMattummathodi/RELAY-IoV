@echo off
setlocal
cd /d "%~dp0"
if exist "reports\v3_4_submission\index.html" (
  start "" "reports\v3_4_submission\index.html"
  exit /b 0
)
if exist "reports\v3_4_submission_preview\index.html" (
  start "" "reports\v3_4_submission_preview\index.html"
  echo This is the earlier-source preview. Run 04_FINAL_CHECKS.cmd then 05_COMPLETE_PROJECT.cmd for new results.
  pause
  exit /b 0
)
echo Run 04_FINAL_CHECKS.cmd then 05_COMPLETE_PROJECT.cmd to generate the report and presentation.
pause
