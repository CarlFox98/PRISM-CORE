@echo off
REM ============================================================
REM  PRISM -> re-render the branding images from source
REM  Uses the repo's own Playwright (a devDependency), so there
REM  is nothing extra to install beyond `npm install` and the
REM  one-time `npx playwright install chromium`.
REM  Writes PNGs into branding\<set>\. Nothing is uploaded.
REM
REM      render-branding.bat            the live 2.1 set
REM      render-branding.bat 2.0        an older set
REM ============================================================
title PRISM - render branding
cd /d "%~dp0.."

set "SET_NAME=%~1"
if "%SET_NAME%"=="" set "SET_NAME=2.1"

echo PRISM - rendering branding set %SET_NAME%
echo.
node scripts\render-branding.mjs %SET_NAME%
if errorlevel 1 goto fail

echo.
pause
exit /b 0

:fail
echo.
echo [!] Render failed - see the message above.
echo     If it says a browser is missing, run:  npx playwright install chromium
echo.
pause
exit /b 1
