import win32com.client
from time import sleep
from django.db.models import Q
from materials.models import TbMaterial
from .models import *
from .defines import *
import pythoncom
from a1hub.utils import create_path, zip_path
import shutil
import pandas as pd
from .tipicos import insert_datas_doc_in_dwgs
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .tipicos import CadControl


def create_list_materials(list_files_com_tampa, list_files_sem_tampa, num_os, tipo_material, band_ele):
    list_files_com_tampa = [list_files_com_tampa]
    list_files_sem_tampa = [list_files_sem_tampa]
    obj_tipo_material = TbLstMatTipoMateriais.objects.get(tb_lst_mat_tipo_mater_id=tipo_material)

    obj_os = TbOsProjeto.objects.get(tb_os_p_num=num_os)

    dict_materiais = dict()
    for file_tampa in list_files_com_tampa:
        df_com_tampa = pd.read_excel(file_tampa, index_col=None, header=0, usecols=['QTD', 'COMPR.', 'COMPR.TOTAL', 'MATCODE'])
        for index, row in df_com_tampa.iterrows():
            if row['MATCODE'] in dict_materiais:
                ... #material_aux =

    for file_sem_tampa in list_files_sem_tampa:
        df_com_tampa = pd.read_excel(file_sem_tampa, index_col=None, header=0, usecols=['QTD', 'COMPR.', 'COMPR.TOTAL', 'MATCODE'])

