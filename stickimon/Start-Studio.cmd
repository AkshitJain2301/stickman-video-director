@echo off
setlocal
cd /d "%~dp0"
where ffmpeg >nul 2>nul || goto missing
where ffprobe >nul 2>nul || goto missing
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || goto failed
)
.venv\Scripts\python.exe -c "import PIL, tkinter" 2>nul || (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
)
.venv\Scripts\python.exe editor.py || goto failed
exit /b 0
:missing
echo Install FFmpeg including ffprobe on PATH, then launch again.
pause
exit /b 1
:failed
echo Studio could not start. Check Python 3.10 or newer, Tk and Pillow above.
pause
exit /b 1
