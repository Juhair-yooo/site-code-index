@echo off
where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0show.py" %*
) else (
    py "%~dp0show.py" %*
)
