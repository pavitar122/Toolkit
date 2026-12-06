@echo off
rem installs every dockit skill (skill\<name>\SKILL.md) for Claude Code and Google Antigravity.
rem Antigravity gets the same files plus the dockit Antigravity note (antigravity_note.md next to this file)
rem appended to SKILL.md. {KIT} in every installed .md is replaced by this folder's path (like shortkit install),
rem so the skill works wherever the toolkit lives.
rem Run again after editing a skill in skill\ or moving the toolkit (never edit the installed copies).
setlocal
for %%K in ("%~dp0.") do set "KIT=%%~fK"
rem the music tracks are not in git: download the missing ones (assets\music, brands\music) from incompetech.com
python "%~dp0fetch_music.py" "%~dp0."
set "CC=%USERPROFILE%\.claude\skills"
set "AG=%USERPROFILE%\.gemini\config\skills"
set "NOTE=%~dp0antigravity_note.md"
rem the four per-theme skills were merged into jigyasa-documentary: remove their old installed copies
for %%O in (jigyasa-itihaas-documentary jigyasa-archive-explainer jigyasa-expedition-journal jigyasa-cinematic-noir) do (
  if exist "%CC%\%%O" rmdir /S /Q "%CC%\%%O" && echo Claude Code: removed old skill %%O
  if exist "%AG%\%%O" rmdir /S /Q "%AG%\%%O" && echo Antigravity: removed old skill %%O
)
for /d %%S in ("%~dp0skill\*") do (
  if exist "%%S\SKILL.md" (
    xcopy /E /I /Y /Q "%%S" "%CC%\%%~nxS" >nul
    call :fill "%CC%\%%~nxS"
    echo Claude Code: installed skill %%~nxS
    if exist "%USERPROFILE%\.gemini\config" (
      if exist "%AG%\%%~nxS" rmdir /S /Q "%AG%\%%~nxS"
      xcopy /E /I /Y /Q "%%S" "%AG%\%%~nxS" >nul
      if exist "%NOTE%" type "%NOTE%" >> "%AG%\%%~nxS\SKILL.md"
      call :fill "%AG%\%%~nxS"
      echo Antigravity: installed skill %%~nxS
    ) else (
      echo Antigravity: not installed ^(%USERPROFILE%\.gemini\config missing^), skipped %%~nxS
    )
  )
)
endlocal
goto :eof

:fill
rem %1 = an installed skill folder: {KIT} -> this toolkit folder in every .md
python -c "import pathlib, sys; k = sys.argv[2].encode('utf-8'); [p.write_bytes(p.read_bytes().replace(b'{KIT}', k)) for p in pathlib.Path(sys.argv[1]).rglob('*.md')]" "%~1" "%KIT%"
goto :eof
