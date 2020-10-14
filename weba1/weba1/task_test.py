from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .celery_setup import app
from time import sleep, time
import win32api
from os import path as ospath, listdir, remove, access, F_OK, R_OK, W_OK, X_OK
from shutil import rmtree, copytree, copyfile
from datetime import datetime
from requests import get
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs

import pythoncom
from win32com.client import Dispatch, DispatchEx

from .a1ferramentas_a1robodoc import check_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra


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


@shared_task(bind=True)
def dwg_task(self):
    # Para todas as tarefas.
    app.control.revoke(None)
    app.control.purge()
    #Progresso
    progress = ProgressRecorder(self)
    #Abre o draftsight
    progress.set_progress(0, 3, 'Abrindo o draftsight')
    pythoncom.CoInitialize()
    dsapp = Dispatch('Draftsight.application')
    #Faz uma copia do arquivo para a pasta de temporários.
    progress.set_progress(1, 3, 'Copiando o arquivo')
    base_dir = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
    file = ospath.join(base_dir, 'media', 'files', 'arquivo.dwg')
    file = copyfile(file, ospath.join(create_path(), ospath.basename(file)))
    #Abre e fecha o documento.
    progress.set_progress(2, 3, 'Abrindo o documento')
    dsdoc = dsapp.OpenDocument2(file, 0, 0)  # Default, Default.
    progress.set_progress(3, 3, 'Fechando o documento')
    dsapp.CloseDocument(dsdoc.GetPathName(), True)
    return 'Done'


@shared_task(bind=True)
def xlsx_task(self):
    # Para todas as tarefas.
    app.control.revoke(None)
    app.control.purge()
    #Progresso
    progress = ProgressRecorder(self)
    #Abre o draftsight
    progress.set_progress(0, 3, 'Abrindo o excel')
    pythoncom.CoInitialize()
    excel = Dispatch("Excel.Application")
    #Faz uma copia do arquivo para a pasta de temporários.
    progress.set_progress(1, 3, 'Copiando o arquivo')
    base_dir = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
    file = ospath.join(base_dir, 'media', 'files', 'template.xlsx')
    file = copyfile(file, ospath.join(create_path(), ospath.basename(file)))
    #Abre e fecha o documento.
    progress.set_progress(2, 3, 'Abrindo o documento')
    wb = excel.Workbooks.open(file)
    progress.set_progress(3, 3, 'Fechando o documento')
    wb.Close()
    return 'Done'


def test_tools():
    #Para todas as tarefas.
    app.control.revoke(None)
    app.control.purge()
    #pasta onde estão os arquivos de teste
    base_dir = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
    path = ospath.join(base_dir, 'media')
    path = copytree(path, create_path(make_dir=False))
    tasks = {}
    #Robodoc 1xTask
    fpath = ospath.join(path, 'robodoc')
    #tasks.update({'robodoc':(check_files.delay(30024, False, ospath.join(fpath, 'input'), False),
    #                        ospath.join(fpath, 'output'))})
    check_files.delay(30024, False, ospath.join(fpath, 'input'))
    #A1MatListas 5xTask
    for func, basename in ((lst_pri, 'primarios'),
                        (mat_sec, 'materiais_secundarios'),
                        (lst_sec, 'lista_secundarios'),
                        (lst_iso, 'isolamento'),
                        (mat_lst, 'lista_e_materiais_secundarios')):
        fpath = ospath.join(path, 'a1matlistas', basename)
        path2 = ospath.join(fpath, 'input')
        template = ospath.join(path2, 'template.xlsx')
        if basename == 'isolamento':
            path2 = ospath.join(path2, 'query.xlsx')
        tasks.update({basename:(func.delay(path2, template, 1), ospath.join(fpath, 'output'))})
    #A1Rev 1xTask
    fpath = ospath.join(path, 'a1rev')
    path2 = ospath.join(fpath, 'input')
    tasks.update({'a1rev':(rev_xlsx.delay(ospath.join(path2, 'rev_anterior.xlsx'), ospath.join(path2, 'rev_atual.xlsx'), 'A'),
                           ospath.join(fpath, 'output'))})
    #A1RevPDF 1xTask
    fpath = ospath.join(path, 'a1revpdf')
    path2 = ospath.join(fpath, 'input')
    tasks.update({'a1revpdf':(compare_path.delay(ospath.join(path2, 'rev_anterior'), ospath.join(path2, 'rev_atual')),
                 ospath.join(fpath, 'output'))})
    #A1Tip 1xTask
    fpath = ospath.join(path, 'a1tip')
    tasks.update({'a1tip':(tip.delay(ospath.join(fpath, 'input', 'dwg'), 0, ext1=True, ext2=True),
                           ospath.join(fpath, 'output'))})
    #A1Listas 4xTask
    for basename in ('compras', 'instrumentos', 'linhas', 'valvulas'):
        fpath = ospath.join(path, 'a1listas', basename)
        path2 = ospath.join(fpath, 'input')
        template = ospath.join(path2, 'template.xlsx')
        query = ospath.join(path2, 'query.xls')
        if basename == 'compras':
            tasks.update({basename:(verificar_lista_compra.delay(template, query),
                                    ospath.join(fpath, 'output'))})
        else:
            tasks.update({basename:(gerar_lista.delay(template, query, basename, 1),
                                    ospath.join(fpath, 'output'))})
    while True:
        done = True
        for task, p in tasks.values():
            if type(task.result) != str:
                done = False
        if done:
            a = lambda x: ospath.splitext(x)[0]
            b = lambda x: ospath.getsize(ospath.join(a(x), listdir(a(x))[0]))
            c = lambda x, y: abs(b(x) - b(y))
            result = {key:c(values[0].result, values[1]) for key, values in tasks.items()}
            break
    return result
