from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep
from os import path as ospath, listdir, remove
from shutil import rmtree
from datetime import datetime


@shared_task(bind=True)
def go_to_sleep(self, lena, duration):
    progress = ProgressRecorder(self)
    for i in range(lena):
        print(i)
        progress.set_progress(i, lena, f'Aguarde {duration * (lena - i)} segundos')
        sleep(duration)
    return 'Done'


@shared_task(bind=True)
def clear_temp(self, size, days):
    progress = ProgressRecorder(self)
    progress.set_progress(0, 1, 'Limpando pasta Temp')
    # busca todas as pastas.
    base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
    path = ospath.join(base_dir, 'Temp')
    i = 0
    list_path = [(path, 0, ospath.getmtime(path))]
    while i < len(list_path):
        dirname, size, time = list_path[i]
        if ospath.isdir(dirname):
            tam = 0
            for basename in listdir(dirname):
                file = ospath.join(dirname, basename)
                if ospath.isdir(file):
                    list_path.append((file, 0, ospath.getmtime(file)))
                else:
                    value = ospath.getsize(file)
                    if i == 0:
                        list_path.append((file, value, ospath.getmtime(file)))
                    tam += value  # Tamanho em bytes
            list_path[i] = (dirname, tam, time)
        i += 1
    # Atualiza o tamanho
    filt = lambda name, data: [data.index(x) for x in data if x[0] == name][0]
    for i in range(len(list_path) - 1, 0, -1):
        sub_path_1, size_1, time_1 = list_path[i]  # Filho
        dirname = ospath.dirname(sub_path_1)  # Pai
        idx = filt(dirname, list_path)  # ID do pai
        sub_path_0, size_0, time_0 = list_path[idx]  # Info do pai
        list_path[idx] = (sub_path_0, size_0 + size_1, time_0)
    # Verifica se a pasta Temp tem mais de 10GB.
    if list_path[0][1] > size:
        for sub_path, size, time in list_path[:0:-1]:
            dtime = datetime.now() - datetime.fromtimestamp(time)
            # Apaga o contéudo de pasta se estiver a mais de dois dias.
            if dtime.days >= days:
                if ospath.isdir(sub_path):
                    rmtree(sub_path)
                else:
                    remove(sub_path)
    progress.set_progress(1, 1, 'Limpeza concluída')
    return 'Done'
