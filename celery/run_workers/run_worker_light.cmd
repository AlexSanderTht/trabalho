@echo off
celery -A weba1 purge -Q default --force

celery -A weba1 worker -Q default ^
  --loglevel=DEBUG ^
  --logfile=C:\EIA1Project\logs\celery_default_debug.log ^
  -n worker_default@%%h ^
  --concurrency 50 ^
  -P threads