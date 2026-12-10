@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Create the project environment first:
    echo   python -m venv .venv
    echo   .venv\Scripts\python.exe -m pip install -r requirements.txt
    popd
    exit /b 1
)
".venv\Scripts\python.exe" -m streamlit run dashboard/app.py %*
set "IPDA_EXIT=%ERRORLEVEL%"
popd
exit /b %IPDA_EXIT%
