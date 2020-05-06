# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse
from django.shortcuts import render
from tempfile import NamedTemporaryFile
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))+'\\weba1\\templates'
from django.core.files.storage import FileSystemStorage
from a1ferramentas_a1robodoc import check_files
from a1ferramentas_a1rev import carregar_excel, revisar_excel
from a1ferramentas_a1mat_sec import soma_mat_sec, imprimir_mat_sec
from a1ferramentas_a1lst_sec import soma_lst_sec, imprimir_lst_sec
from a1ferramentas_a1lst_pri import soma_lst_pri, imprimir_lst_pri
from a1ferramentas_a1lst_iso import soma_lst_iso, imprimir_lst_iso

def upload(path):
    """
    Realiza o upload dos arquivos para a pasta de media, ao final retorna uma lista com os caminhos dos arquivos.
    """
    if type(path) == str:
        path = [path]
    elif type(path) != list:
        raise Exception('Erro ao realizar upload.')
    elif not path:
        return None
    tmp = NamedTemporaryFile().name
    fs = FileSystemStorage(location=tmp)
    list_files = []
    for file in path:
        fs.save(file.name, file)
        list_files.append(tmp+'/'+file.name)
    return list_files


#Só acessa elementos com o atributo name.
def home(requests):
    return render(requests, 'index.html')


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    if requests.method == 'POST':
        path = upload(requests.FILES.getlist('path'))
        tipo_item = int(requests.POST.get('tipo_item'))
        #check_files(extensions)
    return render(requests, 'robodoc.html', {'tipo_item':[30083, 30024]})



def a1mat_list(requests):
    #upload de multiplos arquivos e download de arquivos.
    if requests.method == 'POST':
        tipo_lista = requests.POST.get('options')
        eng = requests.POST.get('english')
        path = upload(requests.FILES.getlist('path'))
        file = requests.FILES.get('file1')
        rev = requests.POST.get('revision')
        if tipo_lista == "mat_sec":
            func1, func2, key1, key2, dict_keys = soma_mat_sec, imprimir_mat_sec, "A", "B", {0:[1,1], 1:[1,1], 2:[1,2]}
        elif tipo_lista == "lst_sec":
            func1, func2, key1, key2, dict_keys = soma_lst_sec, imprimir_lst_sec, "A", None, None
        elif tipo_lista == "lst_pri":
            func1, func2, key1, key2, dict_keys = soma_lst_pri, imprimir_lst_pri, "A", None, {0:[37,37], 1:[18,18], 2:[11,11], 3:[9,9]}
        elif tipo_lista == "lst_iso":
            func1, func2, key1, key2, dict_keys = soma_lst_iso, imprimir_lst_iso, "A", None, {0:[13,13], 1:[1,1], 2:[2,2]}
        tip, tip2 = func1(path, label=None, eng=eng)
        pyxl_wb, pd_wb, title_list = func2(file, tip, rev, tipo_lista, label=None, df2=tip2, eng=eng) #Gera um workbook e um dataframe.
        pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, eng=eng, dict_keys=dict_keys, linha_inicial=12, title_list=title_list, tipo_lista=tipo_lista) #Verifica as mudanças no workbook.
        #Salva como arquivo temporário.
        tmp = NamedTemporaryFile().name+'.xlsx'
        pyxl_wb.save(tmp)
        return FileResponse(open(tmp, 'rb'), content_type='application/xlsx')
    return render(requests, 'a1mat_list.html', {'range': range(10)})


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')
