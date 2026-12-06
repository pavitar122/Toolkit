@echo off
rem shortkit setup: check the tools, then install the kit's skills for Claude Code and Antigravity.
rem Run again whenever you move this folder.
cd /d "%~dp0"
python fetch_music.py
echo.
python shortkit.py doctor
echo.
python shortkit.py install
echo.
pause
