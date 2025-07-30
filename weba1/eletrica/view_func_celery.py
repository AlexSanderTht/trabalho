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

