@echo off
cd /d "%~dp0"
where python >nul 2>&1
if not errorlevel 1 (
    python hotel_demo.py booking-listings.csv --open-browser
) else (
    py -3 hotel_demo.py booking-listings.csv --open-browser
)
if errorlevel 1 pause
