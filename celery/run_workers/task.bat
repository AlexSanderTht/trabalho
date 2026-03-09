@echo off
setlocal

REM pasta onde está este task.bat (e os run_worker_*.cmd)
set RUN_DIR=%~dp0

REM ajuste se necessário
set VENV=C:\EIA1Project\venv
set PROJ=C:\EIA1Project\htdocs\eia1ferramentas\weba1
set LOGDIR=C:\EIA1Project\logs

if not exist "%LOGDIR%" mkdir "%LOGDIR%"

REM Cada janela precisa ativar a venv (processos separados)
start "worker_light"  cmd /k "cd /d %PROJ% && call %VENV%\Scripts\activate.bat && call %RUN_DIR%run_worker_light.cmd"
start "worker_heavy"  cmd /k "cd /d %PROJ% && call %VENV%\Scripts\activate.bat && call %RUN_DIR%run_worker_heavy.cmd"
start "worker_dotnet" cmd /k "cd /d %PROJ% && call %VENV%\Scripts\activate.bat && call %RUN_DIR%run_worker_dotnet.cmd"

endlocal