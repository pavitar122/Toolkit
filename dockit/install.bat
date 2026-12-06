@echo off
rem installs the Python packages, Remotion (globally: npm install -g, versions pinned in dockit.py, plus its Chrome)
rem and every dockit skill for Claude Code and Google Antigravity (install_skills.bat).
rem Run install_skills.bat again after editing a skill in skill\.
python -m pip install numpy torch torchaudio cactus-compute huggingface_hub
python "%~dp0dockit.py" doctor --install
call "%~dp0install_skills.bat"
pause
