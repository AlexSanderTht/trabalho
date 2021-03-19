# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, JsonResponse
from django.shortcuts import render, redirect
from os import path as ospath
from django.core.files.storage import FileSystemStorage
from ldap3 import Server, Connection
from pyodbc import connect
from django_celery_results.models import TaskResult
from datetime import datetime
from json import loads
from pandas import DataFrame

from .task_test import go_to_sleep
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds #Importa a classe do list_doc
from .a1ferramentas_a1templates import cria_template, get_campos
from .models import (cons_tipos, update_task_worker, dashboards_data, get_history, cons_proj, cons_disc, cad_crops,
                     TbTemplates)
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge
from .a1hub.a1_hub import A1Hub
from datetime import datetime
from json import loads
from .a1pro.tables import Table
from .a1flex.a1flex_a1dim_lira import task_calc_vao
from .a1flex.a1flex_a1vao import task_flex_vao
from .a1flex.a1flex_a1dil_term import task_calc_dil
from .a1flex.a1flex_a1rigidez import task_rig_cil, task_rig_esf
from .a1flex.a1flex_a1sup_flex import task_sup_flex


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
            tmp = ospath.join(tmp, file.name)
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
            #Verifica qual o grupo do usuário.
            for group in ('sea', 'doc', 'geral'):
                if conn.search(
                    search_base='DC=ad,DC=a1,DC=ind,DC=br',
                    search_filter=f'(&(objectClass=user)(cn={username})(memberOf=CN={group},CN=Users,DC=ad,DC=a1,DC=ind,DC=br))',
                    attributes=['cn', 'displayName', 'memberOf']
                ):
                    break
            #Obtém as informações da pessoa.
            conn.search(f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', '(objectClass=*)',
                        attributes=['cn', 'displayName', 'memberOf','initials','uidNumber'])
            dict_ldap = conn.entries[0].entry_attributes_as_dict
            user_info = (username, dict_ldap['displayName'][0], group,dict_ldap['initials'][0],dict_ldap['uidNumber'][0])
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
            file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del requests.session['context']
            if ospath.isfile(file):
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
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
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
            requests.session['context'] = {'task_id': task.task_id, 'os': list_os, 'tipo': list_tipo}
            return redirect('/app/listdoc/bar')

        dict_values = {'os':list_os, 'tipo': list_tipo, 'task_id':None}
        return render(requests, 'listdoc.html', dict_values)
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
        area_data, area_week, err_data, err_week, list_disc, oss = dashboards_data(tool='A1_List_Doc', os_doc=os_d,description=function,
                                                                              data_inicial=dia_inicial,data_final=dia_final)
        
        dict_values = {'area_week': area_week, 'area_data': area_data, 'max_area': max(area_data), 'os':os_d,'time_now':agr,
                      'err_week':err_week, 'err_data':err_data, 'max_err':max(err_data), 'disc_data':list_disc}
        return render(requests, 'dashboards.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def robodoc_dash(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        dia_inicial, dia_final, os_doc, doc_disc, tipo_doc, description = None, None, None, None, None, None
        if requests.method == 'POST':
            dia_inicial = requests.POST.get('dia_inicial')
            dia_final = requests.POST.get('dia_final')
            os_doc = requests.POST.get('os')
            doc_disc = requests.POST.get('disc')
            tipo_doc = requests.POST.get('tipo_doc')
            description = requests.POST.get('description')
        area_data, area_week, err_data, err_week, disciplinas, dict_filter = dashboards_data('Robodoc', os_doc, doc_disc,
                                                                                         tipo_doc, description,
                                                                                         dia_inicial, dia_final)
        bar_data_in, bar_data_out, bar_data_dif, bar_week = get_history(os_doc, doc_disc, tipo_doc, description,
                                                                        dia_inicial, dia_final)
        dict_values = {'list_os':dict_filter['list_os'], 'list_disc':dict_filter['list_disc'],
                       'area_week': area_week[-4:], 'area_data': area_data[-4:], 'max_area': max(area_data[-4:]),
                       'err_week':err_week[-4:], 'err_data':err_data[-4:], 'max_err':max(err_data[-4:]),
                       'disc_data':disciplinas, 'bar_data_in':bar_data_in[-7:], 'bar_data_out':bar_data_out[-7:],
                       'bar_data_dif':bar_data_dif[-7:], 'bar_week':bar_week[-7:], 'max_bar':max(bar_data_in[-7:]),
                       'list_func':dict_filter['list_func'], 'list_type':dict_filter['list_type']}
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
    # Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        # Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            # Opção conforme a entrada do arquivo.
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


def up_template(requests):  # Realiza upload do template submetido ao dropzone
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        list_tipo = list(dict.fromkeys([(tipo.desc, tipo.num) for tipo in cons_tipos()][0:-1]))[0:-3][::-1]
        list_proj = list(dict.fromkeys([(proj.projeto_nome, proj.projeto_cod) for proj in cons_proj()][0:-1]))
        con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
        cursor = con.cursor()
        cursor.execute("""SELECT tb_os_num_os FROM db_intranet.tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_id_cliente != 'NULL' 
                          AND tb_os_trab_concluido = 'n' AND tb_os_num_os NOT LIKE '%-%' AND tb_os_exibir = 'sim' AND tb_os_unid_neg = '2'""")
        list_os = list(dict.fromkeys([str(os[0]) for os in cursor.fetchall()]))
        list_disc = list(dict.fromkeys([disc.disciplina_pt for disc in cons_disc()]))

        dict_values = {'projetos': list_proj, 'tipo': sorted(list_tipo)[2:], 'os': list_os, 'disc': list_disc, 'err': 0,
                       'task_id': None}

        if requests.method == 'POST':
            button = requests.POST.get('button')
            path = upload([file for key, file in requests.FILES.items()])
            ambiente = requests.POST.get('projetos')
            disciplina = requests.POST.get('disc')
            tipo_item = requests.POST.get('tipo')
            num_os = requests.POST.get('os')
            nome = requests.POST.get('nome')
            #nome = ospath.basename(path).replace('.'+ospath.basename(path).split('.')[-1],'') #Nome do arquivo
            user = requests.session.get('username')

            if button: #Enquanto não houver caminho completo
                imagem,id_temp = cria_template(ambiente, num_os, path, nome, user, tipo_item, disciplina)  # Chama a tarefa que cria o template
                img_path = imagem.replace('\\', '/').split('weba1')[1]
                requests.session['context'] = {'image': img_path, 'ambiente': ambiente, 'disciplina': disciplina,
                                               'tipo_it': tipo_item, 'proj_os': num_os, 'id': id_temp, 'nome_doc': nome,
                                               'values': dict_values}
                return redirect('/app/templates/')

        return render(requests, 'a1templates_up.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def cad_templates(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'):
        template = requests.session.get('context')['image']
        ambiente = requests.session.get('context')['ambiente']
        tipo_item = requests.session.get('context')['tipo_it']
        id_template = requests.session.get('context')['id']
        cod_green = requests.session.get('context')['nome_doc']
        try:
            atributos = get_campos(cod_green, tipo_item)
        except Exception as ex:
            msg_err = f'Erro de código não encontrado no greendocs! {ex}'
            requests.session.get('context')['values']['err'] = msg_err
            return render(requests, 'a1templates_up.html', requests.session.get('context')['values'])
        dict_values = {'image': template, 'campos': atributos, 'err': 0}
        if requests.method == 'POST':
            cortes = loads(requests.POST.get('dict_coord'))
            if cortes: #Cadastra os cortes
                cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
                return HttpResponse('Cortes enviados e cadastrados!')
            return render(requests, 'a1templates_up.html', dict_values)
        return render(requests, 'a1templates.html', dict_values)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1pro_select_insert(requests):
    if requests.method == 'GET':
        search = loads(requests.GET.get('search'))
        columns = loads(requests.GET.get('columns'))
        table = requests.GET.get('table')
        data = Table.create_table({}, table).create_select(columns, search)
        return JsonResponse({x:list(data[x]) for x in range(len(data))})
    elif requests.method == 'POST':
        data = loads(requests.POST.get('data'))
        table = requests.POST.get('table')
        status = Table.create_table(data, table).create_insert()
        return JsonResponse({'status':status})


def a1pro_exclude(requests):
    if requests.method == 'POST':
        table = requests.POST.get('table')
        data = loads(requests.POST.get('data'))
        status = Table.create_table(data, table).create_delete()
        return JsonResponse({'status': status})


def a1pro_export_data(requests):
    if requests.method == 'GET':
        table = requests.GET.get('table')
        search = requests.GET.get('search', {})
        if search:
            search = loads(search)
        data = Table.create_table({}, table).create_select(search)
        data = DataFrame({x:[y[x] for y in data] for x in range(len(data[0]))})
        tmp = create_path()
        file = ospath.join(tmp, 'query.xlsx')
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


def a1_hub_worload(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'doc'): #Autoriza por grupo
        dt,dados,list_os_gestor,rel_uid = A1Hub.__call__(A1Hub())
        try:
            id_cg = rel_uid[user_info[4]]
        except:
            #id_cg = 2691#2449
            return HttpResponse(
                'Sem permissão para utilizar essa ferramenta por não ser Gestor de Projeto! Consulte o Setor de RH')
        if id_cg:
            colabs = {'col':[p for p in dados[id_cg]['Colaborador']]} # Lista de colaboradores daquele gestor
            datas = {'fim':[d if d!=None else 'Fim de Contrato Indefinido' for d in dados[id_cg]['Data_Fim']]}  # Lista datas fim
            horas_dia = {'horas':[h for h in dados[id_cg]['Horas Contrato']]}
            return render(requests, 'a1hub_workload.html',{'pessoas':colabs['col'],'list_os':list_os_gestor['gestores_os'],
                                                           'datas_fim':datas['fim'],'h_dia':horas_dia['horas']})

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_hub_dash(requests):
    user_info = verify_user(requests)
    if user_info[2] in ('sea'):
        dt, dados, list_os_gestor, rel_uid = A1Hub.__call__(A1Hub())
        try:
            id_cg = rel_uid[user_info[4]]
        except:
            id_cg = 2691
            #return HttpResponse(
            #    'Sem permissão para utilizar essa ferramenta por não ser Gestor de Projeto! Consulte o Setor de RH')
        if id_cg:

            colabs = [p for p in dados[id_cg]['Colaborador']] # Lista de colaboradores daquele gestor
            list_os = list(dict.fromkeys([os for os in dados[id_cg]['OS']])) #Cria lista d eOS removendo duplicadas
            list_os_pessoas = list() #Lista de listas de pessoas
            for p in colabs:
                os_colab = list(dict.fromkeys([dt[4] for dt in dados[id_cg] if dt[0]==p])) #Os do colaborador em uestão

        return render(requests, 'a1hub_dash.html', {'pessoas': colabs, 'list_os': list_os})
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1flex_calc(requests):  # Interface principal do portal de cálculos do a1flex
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_vao(requests):  # Item 02 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':

            result = task_flex_vao()

            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_lira(requests):  # Item 01 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        # Lista de inputs
        list_diametro = [2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 26, 28, 30, 32]
        list_mat = ["AÇO CARBONO", "AÇO INOX (304, 305, 316, 317, 321, 347, 348)", "AÇO INOX (309, 310, 315, XM-19)",
                    "TITÂNIO", "BAIXA LIGA"]
        list_sch = ["STD", "XS", "XXS", "5S", "10", "10S", "20", "20S", "30", "40", "40S", "60", "80", "100", "120",
                    "160"]
        list_fluido = ["Líquido (1 g/cm^3)", "Gás (0 g/cm^3)"]
        dict_input = {'diametros': list_diametro, 'materiais': list_mat, 'schs': list_sch, 'fluidos': list_fluido}

        if requests.method == 'POST':
            diametrot = requests.POST.get('diam')  # Recebe o diâmetro inserido pelo usuário
            temperaturat = requests.POST.get('temp')  # Recebe a temperatura informada pelo usuário
            materialt = requests.POST.get('mat')  # Recebe o material do tubo
            comprimentot = requests.POST.get('comp')  # Recebe o comprimento da tubulação
            schet = requests.POST.get('sch')  # Spec. de schedule (espessura) do tubo
            denst = requests.POST.get('dens')  # Desnidade do fluído transportado
            dict_rep = task_calc_vao(diametrot, temperaturat, materialt, comprimentot, schet, denst)  # Resultado

            return render(requests, 'a1flex/a1flex.html', {'report': dict_rep, 'dados_input': dict_input})

        return render(requests, 'a1flex/a1flex.html', {'dados_input': dict_input})

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_rigidez(requests):  # Item 03 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_dil(requests):  # Item 04 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):
        # lista de materiais que podem ser escolhidos
        list_mat = ['AÇO CARBONO', 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)', 'AÇO INOX (309, 310, 315, XM-19)',
                    'TITÂNIO', 'DUPLEX (S32101, S32304, 32205, 32750)', 'SMO 254', 'A355 gr. P91', 'A335 gr. P11/P22']

        if requests.method == 'POST':
            temp_ambiente = requests.POST.get('temp_amb')  # Recebe a temperatura ambiente inserida pelo usuário
            temp_design = requests.POST.get('temp_design')  # Recebe a temperatura informada pelo usuário
            temp_ope = requests.POST.get('temp_op')  # Recebe o material do tubo
            material = requests.POST.get('material')  # Recebe o comprimento da tubulação
            lx = requests.POST.get('y')  # Spec. de schedule (espessura) do tubo
            ly = requests.POST.get('x')  # Desnidade do fluído transportado
            lz = requests.POST.get('z')  # Recebe a altura do objeto em questão (ou linha)

            report = task_calc_dil(temp_ambiente, temp_design, temp_ope, material, lx, ly, lz)  # Resultado

            return render(requests, 'a1flex/a1flex.html', {'report': report, 'dados_input': list_mat})

        return render(requests, 'a1flex/a1flex.html', {'dados_input': list_mat})

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_sup(requests):  # Item 05 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            # comprimento, perfil_escolhido, tag_suporte='INSERIR TAG', modulo_elasticidade=210):
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')
