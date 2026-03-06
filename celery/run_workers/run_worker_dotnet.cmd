@echo off
celery -A weba1 purge -Q files_using_dwg_csharp --force

celery -A weba1 worker -Q files_using_dwg_csharp ^
  --loglevel=DEBUG ^
  --logfile=C:\EIA1Project\logs\celery_files_dwg_csharp_debug.log ^
  -n worker_files_dwg_csharp@%%h ^
  --concurrency 1 ^
  -P solo