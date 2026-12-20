@echo off
setlocal
cd /d "%~dp0"

rem Review Intelligence dashboard: one-click launcher for Windows.
rem First run creates .venv and installs the requirements (a few minutes); later runs start in seconds.

set "PYCMD="
for %%V in (3.13 3.12) do (
  if not defined PYCMD (
    py -%%V -c "import sys" >nul 2>&1 && set "PYCMD=py -%%V"
  )
)
if not defined PYCMD (
  python -c "import sys; sys.exit(0 if sys.version_info[:2] in ((3,12),(3,13)) else 1)" >nul 2>&1 && set "PYCMD=python"
)
if not defined PYCMD (
  echo Python 3.12 or 3.13 was not found.
  echo Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then double-click this file again.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating the virtual environment...
  %PYCMD% -m venv .venv
  if errorlevel 1 ( echo Could not create .venv & pause & exit /b 1 )
)

echo Installing requirements ^(first run only takes a few minutes^)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 ( echo Installing the requirements failed. See the message above. & pause & exit /b 1 )

".venv\Scripts\python.exe" check_setup.py
if errorlevel 1 ( pause & exit /b 1 )

echo.
echo Starting the dashboard. It opens in your browser at http://localhost:8501
echo ^(localhost means this computer only; to share, send the live demo link in README.md^).
echo Press Ctrl+C in this window to stop it.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
