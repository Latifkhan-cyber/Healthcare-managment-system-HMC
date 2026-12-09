@echo off
setlocal
cd /d "%~dp0"

set "PORT=8001"
set "HOST=127.0.0.1"

if not "%~1"=="" set "PORT=%~1"
if not "%~2"=="" set "HOST=%~2"

:: Find Python — check venv first, then known install paths, then fall back to PATH
set "PYTHON_EXE="

if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
    goto :found
)
if exist "%~dp0venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0venv\Scripts\python.exe"
    goto :found
)
if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    goto :found
)
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    goto :found
)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto :found
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto :found
)
if exist "C:\Python312\python.exe" (
    set "PYTHON_EXE=C:\Python312\python.exe"
    goto :found
)
if exist "C:\Python311\python.exe" (
    set "PYTHON_EXE=C:\Python311\python.exe"
    goto :found
)

:: Last resort — use py launcher if available
where py >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON_EXE=py"
    goto :found
)

echo ERROR: Python not found. Please install Python from https://python.org
pause
exit /b 1

:found
echo ============================================
echo  Healthcare Management System
echo ============================================
echo  Python : %PYTHON_EXE%
echo  URL    : http://%HOST%:%PORT%/
echo ============================================
echo.

:: Run migrations silently
"%PYTHON_EXE%" backend\manage.py migrate --run-syncdb >nul 2>&1

:: Start the server in a new window
start "Django Server - Healthcare" "%PYTHON_EXE%" backend\manage.py runserver %HOST%:%PORT%

:: Wait for server to start
ping 127.0.0.1 -n 4 >nul

:: Open browser
start "" "http://%HOST%:%PORT%/"

echo Server started! Opening browser...
echo.
echo To stop the server, close the "Django Server - Healthcare" window.
echo.
endlocal
