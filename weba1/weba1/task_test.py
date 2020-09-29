from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .celery_setup import app
from time import sleep
from os import path as ospath, listdir, remove
from shutil import rmtree, copytree
from datetime import datetime

from .a1ferramentas_a1robodoc import check_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra


@shared_task(bind=True)
def go_to_sleep(self):
    progress = ProgressRecorder(self)
    for i in range(self.lena):
        print(i)
        progress.set_progress(i, self.lena, f'Aguarde {self.duration * (self.lena - i)} segundos')
        sleep(self.duration)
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


def test_tools():
    #Para todas as tarefas.
    app.control.revoke(None)
    app.control.purge()
    #pasta onde estão os arquivos de teste
    base_dir = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
    path = ospath.join(base_dir, 'media')
    path = copytree(path, create_path(make_dir=False))
    #Robodoc 1xTask
    check_files.delay(30024, False, ospath.join(path, 'robodoc'), False)
    #A1MatListas 5xTask
    for func, path2 in ((lst_pri, 'primarios'),
                        (mat_sec, 'materiais_secundarios'),
                        (lst_sec, 'lista_secundarios'),
                        (lst_iso, 'isolamento'),
                        (mat_lst, 'lista_e_materiais_secundarios')):
        template = ospath.join(path, 'a1matlistas', path2, 'template.xlsx')
        if path2 == 'isolamento':
            path2 = ospath.join(path, 'a1matlistas', path2, 'query.xlsx')
        else:
            path2 = ospath.join(path, 'a1matlistas', path2)
        func.delay(path2, template, 1)
    #A1Rev 1xTask
    rev_xlsx.delay(ospath.join(path, 'a1rev', 'rev_anterior.xlsx'), ospath.join(path, 'a1rev', 'rev_atual.xlsx'),
                   'A')
    #A1RevPDF 1xTask
    compare_path.delay(ospath.join(path, 'a1revpdf', 'rev_anterior'), ospath.join(path, 'a1revpdf', 'rev_atual'))
    #A1Tip 1xTask
    tip.delay(ospath.join(path, 'a1tip', 'dwg'), 0, ext1=True, ext2=True)
    #A1Listas 4xTask
    for path2 in ('compras', 'instrumentos', 'linhas', 'valvulas'):
        template = ospath.join(path, 'a1listas', path2, 'template.xlsx')
        query = ospath.join(path, 'a1listas', path2, 'query.xls')
        if path2 == 'compras':
            verificar_lista_compra.delay(template, query)
        else:
            gerar_lista.delay(template, query, path2, 1)
