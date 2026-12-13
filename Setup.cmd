@echo off
setlocal
cd /d "%~dp0"
echo Setting up Jarvis for 64-bit Windows. Internet required.
if exist ".venv\Scripts\python.exe" goto deps
py -3.12 -m venv .venv
if not errorlevel 1 goto deps
python -c "import sys; assert sys.version_info[:2] in [(3,11),(3,12)]" && python -m venv .venv
if exist ".venv\Scripts\python.exe" goto deps
echo Installing Python 3.12 for your user account.
winget install --id Python.Python.3.12 -e --scope user
if errorlevel 1 goto failed
"%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv
if errorlevel 1 goto failed
:deps
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install --upgrade pip
"%PY%" -m pip install "faster-whisper>=1.1,<2" "sounddevice>=0.5,<1" numpy pywin32
if errorlevel 1 goto failed
"%PY%" -c "import tkinter, sounddevice, win32com.client; from faster_whisper import WhisperModel; WhisperModel('tiny.en',device='cpu',compute_type='int8'); WhisperModel('tiny.en',device='cpu',compute_type='int8',local_files_only=True)"
if errorlevel 1 goto failed
echo Speech setup complete.
call "Setup Chat.cmd"
:launch
call Start.cmd
exit /b
:failed
echo Setup stopped. See the error above. Check Python 3.12, internet and the README.
pause
exit /b 1
