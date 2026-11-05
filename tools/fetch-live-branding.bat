@echo off
REM ============================================================
REM  PRISM -> snapshot the branding that is live right now
REM  Downloads the current Twitch + YouTube channel art into
REM  branding\_live-snapshot-<date>\ so it can be compared
REM  against the branding sources in the repo.
REM  Read-only: nothing is uploaded or changed on either channel.
REM ============================================================
title PRISM - fetch live branding
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fetch-live-branding.ps1"
echo.
pause
