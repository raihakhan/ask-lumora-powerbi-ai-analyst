@echo off
rem Starts the Ask Lumora chat page. Open pbip\LumoraHome_Public.pbip in Power BI Desktop first.
cd /d "%~dp0"
echo Starting... then open http://localhost:8010
.venv\Scripts\python.exe -m uvicorn web.server:app --port 8010
