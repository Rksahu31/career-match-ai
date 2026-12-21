@echo off
setlocal
set "PROJECT_ROOT=%~dp0.."
set "NODE_ROOT=%PROJECT_ROOT%\.tools\node\node-v26.15.1-win-x64"
if not exist "%NODE_ROOT%\npm.cmd" (
  echo Project-local Node.js is missing from .tools.
  exit /b 1
)
set "PATH=%NODE_ROOT%;%PATH%"
call "%NODE_ROOT%\npm.cmd" run build --prefix "%PROJECT_ROOT%\frontend"
exit /b %ERRORLEVEL%
