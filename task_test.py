from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep

@shared_task(bind=True)
def go_to_sleep(self, duration):
    progress_recorder = ProgressRecorder(self)
    for i in range(5):
        progress_recorder.set_progress(i, 5, f'Aguarde {duration*(5-i)} segundos')
        sleep(duration)
    return 'Done'