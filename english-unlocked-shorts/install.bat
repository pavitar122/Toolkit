@echo off
rem Install english-unlocked-shorts for Claude Code and Google Antigravity fresh
setlocal
cd /d "%~dp0"
rem the music tracks are not in git: download the missing ones from incompetech.com before copying
python scripts\fetch_music.py
python -c "import os, shutil; SRC = os.getcwd(); TARGETS = [os.path.expanduser('~/.claude/skills/english-unlocked-shorts'), os.path.expanduser('~/.gemini/config/skills/english-unlocked-shorts')]; OLD = [os.path.expanduser(f'~/{b}/{n}') for b in ('.claude/skills', '.gemini/config/skills') for n in ('angrezi-adda-shorts', 'verbify-shorts')]; [shutil.rmtree(d, ignore_errors=True) for d in OLD]; EXCLUDE = {'out', '__pycache__', '.git', 'install.bat'}; [((shutil.rmtree(dst, ignore_errors=True), os.makedirs(dst, exist_ok=True), [shutil.copytree(os.path.join(SRC, i), os.path.join(dst, i), ignore=shutil.ignore_patterns('__pycache__', '*.pyc')) if os.path.isdir(os.path.join(SRC, i)) else shutil.copy2(os.path.join(SRC, i), os.path.join(dst, i)) for i in os.listdir(SRC) if i not in EXCLUDE], print(f'Installed -> {dst}')) if os.path.exists(os.path.dirname(dst)) else None) for dst in TARGETS]; print('Done!')"
pause
