@echo off
setlocal
set "PSModulePath="
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0diagnostics.ps1" %*
set "diagnosticsExit=%errorlevel%"
if "%~1"=="" pause
exit /b %diagnosticsExit%
