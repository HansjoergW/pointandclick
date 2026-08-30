$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$ScriptDir\demo_game"
poetry run python src/game/main.py @args
