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
    base = BASE_DIR.replace('templates', 'media\\')
    fs = FileSystemStorage()
    if type(path) != list:
        path = [path]
    list_files = []
    for file in path:
        fs.save(file.name, file)
        list_files.append(base+file.name)
    return list_files


#Só acessa elementos com o atributo name.
def home(requests):
    return render(requests, 'index.html')


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    if requests.method == 'POST':
        extensions = []
        if 'type1' in requests.POST:
            extensions.append(requests.POST['type1'])
        if 'type2' in requests.POST:
            extensions.append(requests.POST['type2'])
        if 'type3' in requests.POST:
            extensions.append(requests.POST['type3'])
        print(extensions)
        #check_files(extensions)
    return render(requests, 'robodoc.html')


def a1rev(requests):
    if requests.method == 'POST':
        key1, key2 = requests.POST.get('key1'), requests.POST.get('key2')
        tipo_lista = requests.POST.get('options')
        seq = requests.POST.get('sequence')
        #print(key1, key2, tipo_lista)    
        file1, file2 = requests.FILES.get('file1'), requests.FILES.get('file2')
        pyxl_wb, pd_wb = carregar_excel(file1, file2)
        #print(type(pyxl_wb), type(pd_wb))
        pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, 2, seq=seq, tipo_lista=tipo_lista)
        #Salva como arquivo temporário.
        tmp = NamedTemporaryFile().name+'.xlsx'
        pyxl_wb.save(tmp)
        return FileResponse(open(tmp, 'rb'), content_type='application/xlsx')
    return render(requests, 'A1Rev.html')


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
