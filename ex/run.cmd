@echo off
cd /d %~dp0
:a
if exist STOP goto e
py\Scripts\python.exe src\ex\svc.py "%~dp0." >> svc.out.txt 2>&1
ping -n 4 127.0.0.1 >nul
goto a
:e
