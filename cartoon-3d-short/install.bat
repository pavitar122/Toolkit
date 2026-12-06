@echo off
rem Install cartoon-3d-short for Claude Code and Google Antigravity fresh.
rem The music tracks are not in git: the missing ones are downloaded from incompetech.com first.
setlocal
cd /d "%~dp0"
python english\voice\scripts\fetch_music.py english\voice
python -c "import os, shutil; SRC = os.getcwd(); TARGETS = [os.path.expanduser('~/.claude/skills/cartoon-3d-short'), os.path.expanduser('~/.gemini/config/skills/cartoon-3d-short')]; EXCLUDE = {'out', '__pycache__', '.git', 'install.bat', 'node_modules'}; IGN = shutil.ignore_patterns('__pycache__', '*.pyc', 'node_modules', 'out', '_work'); [((shutil.rmtree(dst, ignore_errors=True), os.makedirs(dst, exist_ok=True), [shutil.copytree(os.path.join(SRC, i), os.path.join(dst, i), ignore=IGN) if os.path.isdir(os.path.join(SRC, i)) else shutil.copy2(os.path.join(SRC, i), os.path.join(dst, i)) for i in os.listdir(SRC) if i not in EXCLUDE], print(f'Installed -> {dst}')) if os.path.exists(os.path.dirname(dst)) else None) for dst in TARGETS]; print('Done!')"
pause
