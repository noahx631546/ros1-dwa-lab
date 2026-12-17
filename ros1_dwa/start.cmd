@echo off
cd /d "%~dp0"
wsl.exe -d Ubuntu-20.04 -- bash ./run.sh %*
pause

