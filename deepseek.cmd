@echo off
setlocal
if exist "%~dp0runtime\python.exe" (
  "%~dp0runtime\python.exe" -X utf8 "%~dp0deepseek.py"
) else (
  where py >nul 2>&1
  if errorlevel 1 (
    python -X utf8 "%~dp0deepseek.py"
  ) else (
    py -3 -X utf8 "%~dp0deepseek.py"
  )
)
if errorlevel 1 (
  echo Check Python 3 or extract the entire portable ZIP.
  pause
  exit /b 1
)
