@echo off
setlocal
cd /d "%~dp0demo_game"
poetry run python src/game/main.py %*
endlocal
