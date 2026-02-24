import redis
from celery import shared_task
from django.conf import settings
from .cad_control_saas import aux_api_materials_list

CAD_LOCK_KEY = "lock:cad:native"  # 1 lock global para QUALQUER DWG
CAD_LOCK_TTL = 60 * 60  # 1h (ajuste p/ seu pior caso)

redis_client = redis.Redis.from_url(settings.CELERY_BROKER_URL)

@shared_task(bind=True, name="eletrica.tasks_csharp.view_task_materials_list")
def view_task_materials_list(self, payload: dict):
    # 1) Exclusão mútua global (não concorre com tasks Python DWG)
    lock = redis_client.lock(CAD_LOCK_KEY, timeout=CAD_LOCK_TTL, blocking_timeout=0)

    if not lock.acquire(blocking=False):
        # não pegou lock -> tenta depois (re-enfileira)
        # retry manda nova mensagem e mantém o mesmo task-id, e tende a ir para a mesma fila. :contentReference[oaicite:2]{index=2}
        raise self.retry(countdown=5, max_retries=720)

    try:

        # 2) Chama a Minimal API
        # (aux_api_materials_list já monta URL via settings)
        return aux_api_materials_list(payload, celery_task_name=self.name, celery_task_id=self.request.id)

    finally:
        try:
            lock.release()
        except Exception as e:
            print(e)
            pass










































from .utils import *
from .utils_general import *


@shared_task(bind=True, name='eletrica.view_func_celery.viewfunc_create_txt_equip_id')
def viewfunc_create_txt_equip_id(self, str_os, debug=False):

    if not debug:
        progress = ProgressRecorder(viewfunc_create_txt_equip_id)
        progress.set_progress(1, 5, 'Verificando requisitos de geração...')
        sleep(1)

    dict_id_equip = search_all_id_equip_in_os(str_os)
    path_to_copy = create_path()
    create_txt_from_dict(dict_id_equip, path_to_copy, '\\lista_id_equipamentos.txt')
    zip_file = zip_path(path_to_copy)
    return zip_file

