@echo off
setlocal
title Adaptive Hearing Aid Dashboard

cd /d "%~dp0"

echo ==============================================
echo     Adaptive Hearing Aid Dashboard
echo ==============================================
echo.
echo Project folder:
echo %CD%
echo.

if not exist "app.py" (
    echo ERROR: app.py was not found in this folder.
    pause
    exit /b 1
)

REM Streamlit stores first-run credentials under the Windows user profile.
REM Redirect its Python home lookup to this project folder, where .streamlit exists.
set "USERPROFILE=%CD%"
set "HOME=%CD%"
set "STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"

if not exist ".streamlit" mkdir ".streamlit"

echo Using project-local Streamlit settings...
echo.

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m streamlit run app.py
) else (
    echo ERROR: Project virtual environment was not found.
    echo Expected: .venv\Scripts\python.exe
)

echo.
echo ==============================================
echo The dashboard process has stopped.
echo Read any error message above this line.
echo ==============================================
pause
endlocal
