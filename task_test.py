from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep

class task_bar:
    def __init__(self, len, duration):
        self.len = len
        self.duration = duration

    def sleep_range(self, progress):
        for i in range(self.len):
            progress.set_progress(i, 5, f'Aguarde {self.duration * (5 - i)} segundos')
            sleep(self.duration)
        return 'Done'

    @shared_task(bind=True)
    def go_to_sleep(self):
        progress = ProgressRecorder(self)
        return self.sleep_range(progress)