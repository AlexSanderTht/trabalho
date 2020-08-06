from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep

class task_bar:
    @shared_task(bind=True)
    def go_to_sleep(self, lena, duration):
        progress = ProgressRecorder(self)
        for i in range(lena):
            progress.set_progress(i, 5, f'Aguarde {duration * (5 - i)} segundos')
            sleep(duration)
        return 'Done'