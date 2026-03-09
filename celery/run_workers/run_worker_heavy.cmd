@echo off

REM Limpa SOMENTE a fila DWG (comportamento desejado quando reinicia)
celery -A weba1 purge -Q files_using_dwg --force

REM Worker serial para DWG (1 por vez)
celery -A weba1 worker -Q files_using_dwg ^
  --loglevel=DEBUG ^
  --logfile=C:\EIA1Project\logs\celery_files_dwg_debug.log ^
  -n worker_files_dwg@%%h ^
  --concurrency 1 ^
  -P solo ^
  -Ofair ^
  --prefetch-multiplier=1