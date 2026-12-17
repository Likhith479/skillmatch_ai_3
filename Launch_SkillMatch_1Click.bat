@echo off
title SkillMatch AI 3.0 - One-Click Launcher
cd /d "%~dp0"
echo Starting SkillMatch AI 3.0 on http://127.0.0.1:5050 ...
powershell -NoProfile -Command "$up = $false; try { $c = New-Object System.Net.Sockets.TcpClient('127.0.0.1', 5050); $c.Close(); $up = $true } catch {}; if (-not $up) { Start-Process -FilePath '%~dp0venv\Scripts\python.exe' -ArgumentList 'run.py' -WorkingDirectory '%~dp0' -WindowStyle Minimized }"
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:5050/"
echo Done! Opened http://127.0.0.1:5050/ in your default browser.
