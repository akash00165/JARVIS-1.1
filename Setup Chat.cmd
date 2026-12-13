@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" router.py
if errorlevel 1 pause
