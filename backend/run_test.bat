@echo off
echo Running TTS Backend Test...
cd /d %~dp0
python test_client.py
pause
