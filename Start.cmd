@echo off
cd /d "%~dp0"
where uv >nul 2>&1 || (echo Install uv first. & pause & exit /b 1)
if not exist ".venv\Scripts\streamlit.exe" (
  uv sync --offline --frozen || (echo Check the setup instructions in README.md. & pause & exit /b 1)
)
echo Open the local URL printed below. Press Ctrl+C to stop.
uv run --offline --frozen --no-sync python -B -m streamlit run app.py --server.address=127.0.0.1 --browser.serverAddress=127.0.0.1 --browser.gatherUsageStats=false --server.maxUploadSize=20 --server.fileWatcherType=none
pause
