@echo off
rem installs every dockit skill (skill\<name>\SKILL.md) for Claude Code and Google Antigravity.
rem Antigravity gets the same files plus the dockit Antigravity note (antigravity_note.md next to this file; the
rem shared ..\antigravity_note.md only if that one is missing) appended to SKILL.md.
rem Run again after editing a skill in skill\ (never edit the installed copies).
setlocal
set "CC=%USERPROFILE%\.claude\skills"
set "AG=%USERPROFILE%\.gemini\config\skills"
set "NOTE=%~dp0antigravity_note.md"
if not exist "%NOTE%" set "NOTE=%~dp0..\antigravity_note.md"
for /d %%S in ("%~dp0skill\*") do (
  if exist "%%S\SKILL.md" (
    xcopy /E /I /Y /Q "%%S" "%CC%\%%~nxS" >nul && echo Claude Code: installed skill %%~nxS
    if exist "%USERPROFILE%\.gemini\config" (
      if exist "%AG%\%%~nxS" rmdir /S /Q "%AG%\%%~nxS"
      xcopy /E /I /Y /Q "%%S" "%AG%\%%~nxS" >nul
      if exist "%NOTE%" type "%NOTE%" >> "%AG%\%%~nxS\SKILL.md"
      echo Antigravity: installed skill %%~nxS
    ) else (
      echo Antigravity: not installed ^(%USERPROFILE%\.gemini\config missing^), skipped %%~nxS
    )
  )
)
endlocal
