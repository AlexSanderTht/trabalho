# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, JsonResponse
from django.shortcuts import render, redirect
import os
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
from ldap3 import Server, Connection
from pyodbc import connect
from time import strftime
from django_celery_results.models import TaskResult
from celery import shared_task
from .celery_setup import app
from datetime import datetime
from json import dumps, loads
from pandas import DataFrame

from .task_test import go_to_sleep
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds #Importa a classe do list_doc
from .models import cons_tipos, update_task_worker, dashboards_data, get_history
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge
from .a1pro.query import Query


def upload(path):
    """
    Realiza o upload dos arquivos para a pasta temporária.

    Parameters
    ----------
    path: list
        Lista com django files.

    Returns
    -------
    tmp : str
        Caminho da pasta temporária, ou caminho do arquivo se só existir 1.

    """
    if not path:
        return None
    elif type(path) != list:
        path = [path]
    if len(path) == 1:
        is_file = True
    else:
        is_file = False
    #Cria a pasta temporária.
    tmp = create_path()
    fs = FileSystemStorage(location=tmp)
    #Salva os arquivos localmente.
    for file in path:
        fs.save(file.name, file)
        if is_file:
            tmp = os.path.join(tmp, file.name)
    return tmp


def verify_user(requests):
    #(fulano.tal, Fulano de Tal, geral)
    username = requests.session.get('username')
    password = requests.session.get('password')
    if username and password:
        server = Server('ad.a1.ind.br', 3268)
        conn = Connection(server, f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', password)
        if not conn.bind():
            conn.unbind()
            return None
        else:
            #user:a1ferramentas
            conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Jo2e5jhnzbgMzKSzN4rw')
            conn.bind()
            for group in ('sea', 'doc', 'geral'):
                if conn.search(
                    search_base='DC=ad,DC=a1,DC=ind,DC=br',
                    search_filter=f'(&(objectClass=user)(cn={username})(memberOf=CN={group},CN=Users,DC=ad,DC=a1,DC=ind,DC=br))',
                    attributes=['cn', 'displayName', 'memberOf']
                ):
                    break
            display_name = conn.entries[0].entry_attributes_as_dict['displayName'][0]
            user_info = (username, display_name, group)
            conn.unbind()
            return user_info
    return ''


def bar(requests):
    task = go_to_sleep.delay(5,2)
    requests.session['task_id'] = task.task_id
    return render(requests, 'bar.html', {'task_id': task.task_id})


def render_task(requests):
    #POST com ajax o render não funciona, tem q utilizar window.location.href = '/render_task/' dentro do javascript.
    task_id = requests.session.get('task_id')
    if task_id:
        return render(requests, 'bar.html', {'task_id': task_id})
    return HttpResponse('Nenhuma tarefa na sessão.')


def test(requests):
    if requests.method == 'POST':
        path = upload([file for key, file in requests.FILES.items()])
    return render(requests, 'test.html')


def download(requests):
    # Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        context = requests.session.get('context')
        if context:
            task_id = context.get('task_id')
        else:
            task_id = None
        url = requests.path.split('/')[2]
        if requests.method == 'POST' and task_id:
            #Ao final do progresso fornece o arquivo para download.
            file = os.path.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del requests.session['context']
            if os.path.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
        if not context:
            #Redireciona para a o próprio aplicativo.
            return redirect(f'/app/{url}')
        else:
            #Renderiza a barra de progresso.
            return render(requests, f'{url}.html', context)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


#Só acessa elementos com o atributo name.
def home(requests):
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        user_info = verify_user(requests)
        if user_info:
            return redirect('/app')
    else:
        if requests.session.get('username'):
            del requests.session['username']
        if requests.session.get('password'):
            del requests.session['password']
    return render(requests, 'login.html')

def app(requests):
    user_info = verify_user(requests)
    if user_info:
        return render(requests, 'index.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def manual(requests):
    user_info = verify_user(requests)
    if user_info:
        file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def robodoc(requests):
    #Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        if user_info[2] in ('sea', 'doc'):
            doc = True
        else:
            doc = False
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            path = upload([file for key, file in requests.FILES.items()])
            tipo_item = int(requests.POST.get('tipo_item'))
            button = requests.POST.get('button')
            observation = requests.POST.get('obs')
            if button == 'verify':
                task = task_check_files.delay(user_info, tipo_item=tipo_item, path=path)
            else:
                task = task_upload_files.delay(user_info, observation, tipo_item=tipo_item, path=path)
            requests.session['context'] = {'task_id':task.task_id, 'doc':doc}
        return render(requests, 'robodoc.html', {'doc':doc, 'task_id':None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1mat_list(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            template = upload(requests.FILES.get('file'))
            options = requests.POST.get('options')
            rev = int(requests.POST.get('revision'))
            eng = requests.POST.get('english')
            if options == 'lst_pri':
                task = lst_pri.delay(path, template, rev, eng=eng)
            elif options == 'mat_sec':
                task = mat_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_sec':
                task = lst_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_iso':
                task = lst_iso.delay(path, template, rev, eng=eng)
            elif options == 'mat_lst':
                task = mat_lst.delay(path, template, rev, eng=eng)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/a1mat_list/bar')
        return render(requests, 'a1mat_list.html', {'task_id': None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1rev(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            arq1 = upload(requests.FILES.get('anterior'))
            arq2 = upload(requests.FILES.get('atual'))
            key1 = requests.POST.get('key1')
            key2 = requests.POST.get('key2')
            tipo_lista = requests.POST.get('options')
            seq = requests.POST.get('sequence')
            task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/a1rev/bar')
        return render(requests, 'a1rev.html', {'task_id':None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1revpdf(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path1 = upload(requests.FILES.getlist('anterior'))
            path2 = upload(requests.FILES.getlist('atual'))
            task = compare_path.delay(path1, path2)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/a1revpdf/bar')
        return render(requests, 'a1revpdf.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1tip(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            template = upload(requests.FILES.get('file'))
            rev = int(requests.POST.get('options'))
            ext1 = requests.POST.get('ext1')
            ext2 = requests.POST.get('ext2')
            task = tip.delay(path, rev, ext1=ext1, ext2=ext2, template=template)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/a1tip/bar')
        return render(requests, 'a1tip.html', {'task_id': None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def listdoc(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        list_tipo = [(tipo.desc,tipo.num) for tipo in cons_tipos()][0:-1]
        list_os = [2121, 2123, 2140]
        if requests.method == 'POST':
            path = upload([file for key, file in requests.FILES.items()])
            button = requests.POST.get('button')
            num_os = requests.POST.get('num_os')
            tipo = requests.POST.get('tipo_item')
            user = requests.session.get('username')
            ambiente = 'greendocs.a1.ind.br'
            if button == 'gerar_ld':
                task = task_gera_ld.delay(num_os, tipo, path, ambiente, user, 'gera')
            elif button == 'upload_letra':
                task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'rev')
            elif button == 'upload_new':
                task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'comm')
            requests.session['context'] = {'task_id':task.task_id,'os':list_os,'tipo':list_tipo}
            return redirect('/app/listdoc/bar')

        dict_values = {'os':list_os, 'tipo':list_tipo, 'task_id':None}
        return render(requests, 'listdoc.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1verify(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        if requests.method == 'POST':
            path1 = upload(requests.FILES.getlist('fail_files'))
            path2 = upload(requests.FILES.getlist('cod_files'))
            if path1:
                pass
                #task = verify.delay(path1)
                #requests.session['task_id'] = task.task_id
                #return render(requests, 'bar.html', {'task_id': task.task_id})
            elif path2:
                pass
                #task = verify_cod.delay(path2)
                #requests.session['task_id'] = task.task_id
                #return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'a1verify.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1load(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        if requests.method == 'POST':
            file1 = upload(requests.FILES.get('file1'))
            file2 = upload(requests.FILES.get('file2'))
            # task = ler.delay(file1, file2)
            # requests.session['task_id'] = task.task_id
            # return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'a1load.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1list(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            file1 = upload(requests.FILES.get('template'))
            file2 = upload(requests.FILES.get('query'))
            tipo_lista = requests.POST.get('options')
            rev = int(requests.POST.get('revision'))
            if tipo_lista != 'Lista de Compras':
                task = gerar_lista.delay(file1, file2, tipo_lista, rev)
            else:
                task = verificar_lista_compra.delay(file1, file2)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/a1list/bar')
        return render(requests, 'a1list.html', {'task_id':None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')

def dash(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):

        dia_inicial, dia_final, os_d, user, function = None, None, None, None, None
        if requests.method == 'POST':
            dia_inicial = requests.POST.get('dia_inicial')
            dia_final = requests.POST.get('dia_final')
            os_d = requests.POST.get('os')
            
        agr = datetime.strftime(datetime.now(),'%H:%M:%S') #Tempo da atualização
        area_data, area_week, err_data, err_week, list_disc = dashboards_data(tool='A1_List_Doc', os_doc=os_d,description=function,
                                                                              data_inicial=dia_inicial,data_final=dia_final)
        
        dict_values = {'area_week': area_week, 'area_data': area_data, 'max_area': max(area_data), 'os':os_d,'time_now':agr,
                      'err_week':err_week, 'err_data':err_data, 'max_err':max(err_data), 'disc_data':list_disc}
        return render(requests, 'dashboards.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def robodoc_dash(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        dia_inicial, dia_final, os_doc, doc_disc, tipo_doc, description = None, None, None, None, None, None
        list_disc = ('A - Automação', 'B - Engenharia Básica', 'C - Civil/Estrutura Metálica', 'E - Elétrica',
                     'F - Fabricação', 'G - Geral Administrativo', 'G - Geral Técnico', 'G - Gerenciamento',
                     'I - Instrumentação', 'M - Mecânica', 'M - Montagem', 'M - Tubulação', 'P - Processo',
                     'Q - Qualidade', 'S - Suprimentos')
        list_tipo = [tipo.desc for tipo in cons_tipos()]

        if requests.method == 'POST':
            dia_inicial = requests.POST.get('dia_inicial')
            dia_final = requests.POST.get('dia_final')
            os_doc = requests.POST.get('os')
            doc_disc = requests.POST.get('disc')
            tipo_doc = requests.POST.get('tipo_doc')
            description = requests.POST.get('description')
        area_data, area_week, err_data, err_week, disciplinas, list_os = dashboards_data(tool='Robodoc', os_doc=os_doc,
                                                                              disciplina=doc_disc, tipo_doc=tipo_doc,
                                                                              description = description,
                                                                              data_inicial=dia_inicial,
                                                                              data_final=dia_final)
        bar_data_in, bar_data_out, bar_data_dif, bar_week = get_history(description, dia_inicial, dia_final)
        dict_values = {'list_os':list_os, 'list_disc':list_disc, 'area_week': area_week, 'area_data': area_data,
                       'max_area': max(area_data), 'err_week':err_week, 'err_data':err_data, 'max_err':max(err_data),
                       'disc_data':disciplinas, 'bar_data_in':bar_data_in, 'bar_data_out':bar_data_out,
                       'bar_data_dif':bar_data_dif, 'bar_week':bar_week, 'max_bar':max(bar_data_in),
                       'list_tipo':list_tipo}
        return render(requests, 'robodoc_dashboards.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1pro(requests):
    return render(requests, 'A1Pro.html')


def completa_tip(requests):
    """
    Recebe uma string com o típico incompleto e retorna as próximas opções de letras
    """
    material_code = requests.GET.get('text')
    con = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    cursor.execute(f"select material_code, material_long_desc from tb_material where material_code like '{material_code}%'")
    dict_codes = {x[0].replace(material_code, "")[0]: x[1] for x in cursor.fetchall()}
    return JsonResponse(dict_codes)


def convertdocs(requests):
    #Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            #Opção conforme a entrada do arquivo.
            options = requests.POST.get('options')
            if options == 'dxf':
                pass
                task = dxf_to_dwg.delay(path)
            elif options == 'dwg':
                pass
                task = dwg_to_pdf.delay(path)
            elif options == 'pdf':
                pass
                task = pdf_merge.delay(path)
            if task:
                requests.session['context'] = {'task_id':task.task_id}
                return redirect('/app/convertdocs/bar')
        return render(requests, 'convertdocs.html', {'task_id' : None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1pro_select_insert(requests):
    if requests.method == 'GET':
        con = requests.GET.get('con')
        query = requests.GET.get('query')
        data = Query(con).select(query)
        return JsonResponse({x:list(data[x]) for x in range(len(data))})
    elif requests.method == 'POST':
        con = requests.POST.get('con')
        data = loads(requests.POST.get('data'))
        table = requests.POST.get('table')
        status = Query(con).insert(table, data)
        return JsonResponse({'status':status})

def a1pro_export_exclude(requests):
    if requests.method == 'GET':
        con = requests.GET.get('con')
        query = requests.GET.get('query')
        data = Query(con).select(query)
        return JsonResponse({x: list(data[x]) for x in range(len(data))})
    elif requests.method == 'POST':
        con = requests.POST.get('con')
        data = loads(requests.POST.get('data'))
        table = requests.POST.get('table')
        table_id_column = requests.POST.get('table_id_column')
        table_son = requests.POST.get('table_son')
        status = Query(con).exclude(table, table_id_column, table_son, data)
        return JsonResponse({'status': status})


def a1pro_get_path(requests):
    if requests.method == 'GET':
        path = requests.GET.get('path')
        if os.path.isdir(path):
            data = [x for x in os.listdir(path)]
        else:
            data = []
        return JsonResponse({x: data[x] for x in range(len(data))})
    elif requests.method == 'POST':
        con = requests.POST.get('con')
        data = loads(requests.POST.get('data'))
        table = requests.POST.get('table')
        table_id_column = requests.POST.get('table_id_column')
        table_son = requests.POST.get('table_son')
        status = Query(con).exclude(table, table_id_column, table_son, data)
        return JsonResponse({'status': status})


def a1pro_export_data(requests):
    if requests.method == 'GET':
        con = requests.GET.get('con')
        query = requests.GET.get('query')
        data = Query(con).select(query)
        data = DataFrame({x:[y[x] for y in data] for x in range(len(data[0]))})
        tmp = create_path()
        file = os.path.join(tmp, 'query.xlsx')
        data.to_excel(file, index=False, header=False)
        file = open(file, 'rb')
        return FileResponse(file)


def a1pro(requests):
    #Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            pass   
        return render(requests, 'a1pro/a1pro.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def cadastra_os(requests):
    #Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            pass   
        return render(requests, 'a1pro/cadastra_os.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')

