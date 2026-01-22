@echo off
echo Starting TTS Backend Server...
cd /d %~dp0
uvicorn app.main:app --reload --port 8000
