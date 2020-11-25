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
from .task_test import go_to_sleep
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds #Importa a classe do list_doc
from .models import cons_tipos, update_task_worker
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge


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
    #task = app.tasks['weba1.task_test.sleep'].delay(5,2)
    task_id = requests.session.get('task_id')
    return render(requests, 'bar2.html', {'task_id': task_id})


def test(requests):
    if requests.method == 'POST':
        path = upload([file for key, file in requests.FILES.items()])
    return render(requests, 'test.html')


def download(requests):
    task_id = requests.session.get('task_id')
    if requests.method == 'GET':
        if task_id:
            file = os.path.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del requests.session['task_id']
            if os.path.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
            elif file == 'Done':
                url = requests.GET.get('url')
                return redirect(f"app/{url}")
                #return HttpResponse('Done')
    token = f'time: {strftime("%Y-%m-%d %H:%M:%S")} 10:32:43 token: {task_id}'
    return HttpResponse(f'A server error occurred. Please contact the administrator. {token}')


#Só acessa elementos com o atributo name.
def home(requests):
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        user_info = verify_user(requests)
        if user_info:
            return redirect('app/')
        else:
            messages.error(requests, 'Usuário e/ou senha incorreto')
            return redirect('/')
        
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
        file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'manual a1ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def robodoc(requests):
    #Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            path = upload([file for key, file in requests.FILES.items()])
            tipo_item = int(requests.POST.get('tipo_item'))
            button = requests.POST.get('button')
            """
            if button == 'verify':
                task = task_check_files.delay(user_info, tipo_item=tipo_item, path=path)
            else:
                task = task_upload_files.delay(user_info, tipo_item=tipo_item, path=path)
            """
            task = go_to_sleep.delay(5, 2)
            requests.session['task_id'] = task.task_id
        if user_info[2] in ('sea', 'doc'):
            doc = True
        else:
            doc = False
        return render(requests, 'robodoc.html', {'doc':doc, 'task_id':None})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def robodoc_bar(requests):
    # Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        task_id = requests.session.get('task_id')
        if task_id:
            if requests.method == 'POST':
                file = os.path.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
                del requests.session['task_id']
                if file == 'Done':
                    file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static',
                                        'tmpbida58ay.zip')
                    return FileResponse(file, content_type='application/zip')
                    #return redirect("/app/robodoc")
            return render(requests, 'robodoc.html', {'task_id': task_id})
        token = f'time: {strftime("%Y-%m-%d %H:%M:%S")} 10:32:43 token: {task_id}'
        return HttpResponse(f'A server error occurred. Please contact the administrator. {token}')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1mat_list(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            template = upload(requests.FILES.get('file1'))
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
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'a1mat_list.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1rev(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            arq1 = upload(requests.FILES.get('file1'))
            arq2 = upload(requests.FILES.get('file2'))
            key1 = requests.POST.get('key1')
            key2 = requests.POST.get('key2')
            tipo_lista = requests.POST.get('options')
            seq = requests.POST.get('sequence')
            task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1Rev.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1revpdf(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path1 = upload(requests.FILES.getlist('path1'))
            path2 = upload(requests.FILES.getlist('path2'))
            task = compare_path.delay(path1, path2)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1RevPDF.html')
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
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1Tip.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def listdoc(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        if requests.method == 'POST':
            ld_files = upload(requests.FILES.getlist('ld_files'))
            rev_files = upload(requests.FILES.getlist('new_file')) #Apenas arquivo com planilha do excel
            comm_files = upload(requests.FILES.getlist('letra_file')) #Apenas arquivo com planilha do excel
            os = requests.POST.get('os')
            tipo = requests.POST.get('tipo')
            ambiente = requests.POST.get('ambiente',1)
            user = requests.session.get('username')
            if ld_files:
                task = task_gera_ld.delay(os, tipo, ld_files, ambiente, user, 'gera')
                requests.session['task_id'] = task.task_id
                return render(requests, 'bar.html', {'task_id': task.task_id})
            
            elif rev_files:
                task = task_upload_lds.delay(os, tipo, rev_files, ambiente, user, 'rev')
                requests.session['task_id'] = task.task_id
                return render(requests, 'bar.html', {'task_id': task.task_id})
            
            elif comm_files:
                task = task_upload_lds.delay(os, tipo, comm_files, ambiente, user, 'comm')
                requests.session['task_id'] = task.task_id
                return render(requests, 'bar.html', {'task_id': task.task_id})
            
        #list_unidade, list_os, list_tipo = load_cad()
        tipos = [(tipo.desc,tipo.num) for tipo in cons_tipos()][0:-1]
        list_os, list_tipo = [2121, 2123, 2140], tipos
        dict_values = {'os':list_os, 'tipo':list_tipo}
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
                # task = verify.delay(path1)
                # requests.session['task_id'] = task.task_id
                # return render(requests, 'bar.html', {'task_id': task.task_id})
            elif path2:
                pass
                # task = verify_cod.delay(path2)
                # requests.session['task_id'] = task.task_id
                # return render(requests, 'bar.html', {'task_id': task.task_id})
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
            file1 = upload(requests.FILES.get('file1'))
            file2 = upload(requests.FILES.get('file2'))
            tipo_lista = requests.POST.get('options')
            rev = int(requests.POST.get('revision'))
            if tipo_lista != 'Lista de Compras':
                task = gerar_lista.delay(file1, file2, tipo_lista, rev)
            else:
                task = verificar_lista_compra.delay(file1, file2)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1Listas.html')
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
                requests.session['task_id'] = task.task_id
                return render(requests, 'bar.html', {'task_id' : task.task_id})
        return render(requests, 'convertdocs.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def portal_doc(requests):
    # Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        if user_info[2] in ('sea', 'doc'):
            doc = True
        else:
            doc = False
        if requests.method == 'POST':
            path = upload([file for key, file in requests.FILES.items()])
            os = int(requests.POST.get('os'))
            tipo_item = int(requests.POST.get('tipo_item'))
            button = requests.POST.get('button')
            if button == 'Verificar Arquivos':
                task = task_check_files.delay(user_info, tipo_item=tipo_item, path=path)
            elif button == 'Enviar Arquivos':
                task = task_upload_files.delay(user_info, tipo_item=tipo_item, path=path)
            elif button == 'Gerar LD':
                task = task_gera_ld.delay(os, tipo_item, path, user_info, 'gera')
            elif button == 'Upload New':
                task = task_upload_lds.delay(os, tipo_item, path, user_info, 'rev')
            elif button == 'Upload Letra':
                task = task_upload_lds.delay(os, tipo_item, path, user_info, 'comm')
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        context = {'tipo_item':[(30024, 'Documento de Projeto'), (30029, 'Documento Externo')],
                   'os':[2121, 2123, 2140], 'doc':doc}
        return render(requests, 'portal_doc.html', context)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')