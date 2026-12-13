@echo off
cd /d "%~dp0"
rem Optional: change the port (default 5000)
set PORT=5000
rem Open the browser shortly after the server starts
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process ('http://127.0.0.1:' + $env:PORT)"
".venv\Scripts\python.exe" app.py
