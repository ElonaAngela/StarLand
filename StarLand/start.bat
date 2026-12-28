@echo off
if not exist .venv\Scripts\python.exe (echo Lance install.bat d abord. & pause & exit /b 1)
.venv\Scripts\python.exe main.py
pause
