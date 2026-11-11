@echo off
rem installs the Python + Remotion packages, then every dockit skill for Claude Code and Google Antigravity
rem (install_skills.bat). Run install_skills.bat again after editing a skill in skill\.
python -m pip install numpy faster-whisper
cd /d "%~dp0remotion" && npm install --no-audit --no-fund
python "%~dp0dockit.py" doctor
call "%~dp0install_skills.bat"
pause
