@echo off
setlocal
chcp 65001 >nul
where.exe py.exe >nul 2>nul
if not errorlevel 1 (
    py.exe -3 -I -B -X utf8 "%~dp0tools\studio.py" restore
    goto result
)
where.exe python.exe >nul 2>nul
if not errorlevel 1 (
    python.exe -I -B -X utf8 "%~dp0tools\studio.py" restore
    goto result
)
echo Python 3.12 or newer is required. No changes made.
pause
exit /b 1
:result
set "STUDIO_RESULT=%ERRORLEVEL%"
pause
exit /b %STUDIO_RESULT%
