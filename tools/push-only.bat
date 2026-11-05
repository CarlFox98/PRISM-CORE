@echo off
REM ============================================================
REM  PRISM -> push already-committed work to GitHub
REM  Unlike commit-and-push.bat this stages NOTHING. Use it when
REM  the commit already exists and the working tree still holds
REM  unrelated work in progress that must not be swept into it.
REM ============================================================
title PRISM - push only
cd /d "%~dp0.."

echo Local HEAD:
git log --oneline -1
echo.
echo Working tree is left untouched; nothing is staged.
echo.

echo Pushing main... (if a GitHub login window appears, complete it yourself)
git push origin main
if errorlevel 1 goto fail

echo.
git status -sb
echo.
echo [OK] main is on GitHub.
echo.
pause
exit /b 0

:fail
echo.
echo [!] Stopped - see the message above. Nothing was force-pushed.
echo.
pause
exit /b 1
