from celery import shared_task
from django.utils import timezone
from datetime import datetime, timedelta
from django_celery_results.models import TaskResult
from django.core.files import File
from pandas import DataFrame
from pytz import timezone as tmz
from requests import get
from requests.auth import HTTPBasicAuth
from os import path as ospath
import pandas as pd
import numpy as np
import cv2
from .models import *
from a1hub.models import TbServiceOrder
from tubulacao.utils import Pipe
from weba1.password import grendocs_user, grendocs_password
from weba1.settings import DEVEL, BLOCK_ROBODOC, ROBODOC_MAX_REQUEST
from dateutil.relativedelta import relativedelta
import datetime as dt
from datetime import datetime, date
import os
import shutil
from a1hub.utils import create_path
import base64


def new_report(tool_name, version, environment, task_id, user_name, desc, rep_path=None):
    if rep_path == None:
        base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
        rep_path = ospath.join(base_dir, 'Temp')

    time = timezone.localtime(timezone.now())
    date = time.date()
    # Verifica se a ferramenta já foi criada se não cria a ferramenta.
    query = TbTools.objects.filter(tool_name=tool_name, tool_version=version)
    if not query:
        query = TbTools(tool_name=tool_name, tool_version=version)
        query.save()
    else:
        query = query[0]
    tool_id = query
    # Verifica se o registro já foi criado se não cria o registro.
    query = TbRegisters.objects.filter(register_date=date, tool_id=tool_id)
    if not query:
        query = TbRegisters(register_date=date, tool_id=tool_id)
        query.save()
    else:
        query = query[0]
    register_id = query
    # Cria o report.
    query_task = TaskResult.objects.get(task_id=task_id)
    query = TbReports(report_time=time, report_environment=environment, report_path=rep_path,
                      register_id=register_id, task_id=query_task, report_user=user_name, report_desc=desc)
    query.save()
    report_id = query.id
    return report_id


def new_document(report_id, ext, doc_name, file, num_os, status, reason, disc, tipo, act, rev, dtime, text_error):
    # Cria o documento.
    report_query = TbReports.objects.get(id=report_id)
    time = timezone.localtime(timezone.now())  # Hora finalizado
    qr = TbDocuments(document_ext=ext, document_name=doc_name, document_file=file, document_os=num_os,
                     document_status=status, document_reason=reason, document_disciplina=disc, document_type=tipo,
                     document_act=act, document_rev=rev, document_time=time, document_dtime=dtime,
                     report_id=report_query)
    qr.save()
    document_id = qr
    err_mail = []  # Cria variável que armazena
    # Cria/cadastra os erros
    if type(text_error) == dict:  # Se for dicionário veio do RoboDoc, uma vez que um doc pode apresentar 'n' erros
        for x in text_error:  # Cadastra cada um dos erros presentes
            keys = ('error_desc', 'error_expected_value', 'error_key', 'error_value')
            dict_error = dict(zip(keys, text_error[x]))
            query = TbErrors(error_item=x, document_id=qr, **dict_error)
            query.save()

    # A maioria do ListDoc (99.95%) vem como Tuple, pois é quase improvável detectar dois erros no mesmo doc
    elif type(text_error) == tuple:
        query = TbErrors(error_desc=text_error[1], error_expected_value='', error_item=text_error[0], document_id=qr)
        query.save()

    return document_id.id


def update_report(report_id, total, ok, error=0, fail=0):
    # Busca as informações cadastradas
    query = TbReports.objects.get(id=report_id)
    if not query:
        raise Exception('O Report ainda não foi criado')
    # Atualiza o report
    time = timezone.localtime(timezone.now())
    duration = time - query.report_time
    query.report_duration = duration
    query.report_length = total
    query.report_ratio_ok = ok
    query.report_ratio_error = error
    query.report_ratio_fail = fail
    query.save()
    return


def list_doc_cad(doc_id, cod_gr, path_lds, data, autor):
    """
    Realiza os cadastros do list doc

    Returns
    -------
    None

    """
    tz = tmz('America/Sao_Paulo')
    qr = TbDocuments.objects.get(id=doc_id)
    # status_rep = qr.id
    dt = datetime(int(data.split('/')[2]), int(data.split('/')[1]), int(data.split('/')[0]), tzinfo=tz)
    query = TbListDoc(list_doc_id=qr, list_doc_gr=cod_gr, list_doc_path=path_lds, list_doc_date=dt, list_doc_auth=autor)
    query.save()
    doc_id = query.id
    return doc_id


def elapsed_time(basename, delay):
    # Busca o ultimo arquivo criado com o nome fornecido
    query = TbDocuments.objects.filter(document_file__contains=basename).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        time = timezone.localtime(timezone.now())
        # Verifica se já passou o intervalo entre verificações.
        elapsed = time - arq.document_time
        if elapsed.seconds > delay:
            return True
        else:
            return False
    return True


def verify_doc_version(nome_doc, new_tool_version):
    # Verifica se o documento já foi revisado na versão atual da ferramenta.
    query = TbDocuments.objects.filter(document_name=nome_doc).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        old_tool_version = arq.report_id.register_id.tool_id.tool_version
        if new_tool_version == old_tool_version:
            return False
    return True


def get_history(os_doc=None, disciplina=None, tipo_doc=None, description=None, data_inicial=None, data_final=None,
                tudo=True):
    """
    Parameters
    os_doc : str
        Filtro para o número da OS.
    disciplina : str
        Filtro para a disciplina.
    tipo_doc: str
        Filtro para o tipo de documento
    description: str
        Filtro para a descrição do report
    data_inicial : str
        Filtro para a data inicial. '12-20-2020'
    data_final : str
        Filtro para a data final. '2020-12-9'
    tudo : bool
        Se verdadeiro traz todos os dados filtrados, se falso traz o ultimo mês.

    Returns
    bar_data_in : list
        Lista com a quantidade de documentos na atividade upload.
    bar_data_out : list
        Lista com a quantidade de documentos na atividade finalizado.
    bar_data_dif : list
        Lista com a diferença da quantidade entre as duas atividades.
    bar_week : list
        Lista com o intervalo de semanas.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=7)
    day = timedelta(days=1)
    #  Busca os documentos com base no parâmetros passados..
    if data_inicial and data_final:
        # Utiliza a data informada pelo usuário.
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = TbHistory.objects.filter(history_date__range=date_range).order_by('history_date')
    elif not tudo:
        # Utiliza o dia de hoje como data final e o mês passado como data inicial.
        date_f = timezone.localtime(timezone.now()).date()
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = TbHistory.objects.filter(history_date__range=date_range).order_by('history_date')
    else:
        # Utiliza do o histórico.
        query = TbHistory.objects.all().order_by('history_date')
        date_i = query[0].history_date
        date_f = query[len(query) - 1].history_date
    if os_doc:
        query = query.filter(history_document_os=os_doc)
    if disciplina:
        query = query.filter(history_document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(history_document_type=tipo_doc)
    if description:
        if 'externo' in description:
            query = query.filter(history_document_act__contains='EXT')
        else:
            query = query.exclude(history_document_act__contains='EXT')
    if not query:
        data = {'bar_data_in': [0], 'bar_data_out': [0], 'bar_data_dif': [0], 'bar_week': [''], 'week_data_in': [0],
                'week_data_out': [0], 'week_data_dif': [0], 'days': ['']}
        return data
    # Contabiliza o histórico do mês.
    data = {'bar_data_in': [], 'bar_data_out': [], 'bar_data_dif': [], 'bar_week': [], 'week_data_in': [],
            'week_data_out': [], 'week_data_dif': [], 'days': []}
    # date_w sempre deve ser no sábado. (5, Saturday)
    days = 5 - date_i.weekday()
    if days < 0:
        # Caso a quantidade de dias seja um valor negativo.
        days = 7 + days
    date_w = date_i + timedelta(days=days)
    documents_dif_history = {}
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(history_date__range=date_range)
        data_in = query_week.filter(history_document_act__contains='Upload')
        data_out = query_week.filter(history_document_act__contains='Finalizado')
        documents_in = [x.history_document_name for x in data_in]
        documents_out = [x.history_document_name for x in data_out]
        len_data_in = len(data_in)
        len_data_out = len(data_out)
        # Documentos em pendência essa semana acrescido dos documentos em pendência da semana passada.
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        # dados do mês
        data['bar_data_in'].append(len_data_in)
        data['bar_data_out'].append(len_data_out)
        data['bar_data_dif'].append(len(documents_dif_history))
        data['bar_week'].append(date_i.strftime('%d/%m') + ' - ' + date_w.strftime('%d/%m'))
        #  Próxima semana, date_i será sábado.
        date_i = date_w + day
        date_w += week
    # Contabiliza o histórico da semana.
    date_day = date_f - timedelta(days=6)
    date_range = [date_day, date_f]
    query_days = query.filter(history_date__range=date_range)
    data_in = query_days.filter(history_document_act__contains='Upload')
    data_out = query_days.filter(history_document_act__contains='Finalizado')
    documents_dif_history = {}
    while date_day <= date_f:
        documents_in = [x.history_document_name for x in data_in.filter(history_date=date_day)]
        documents_out = [x.history_document_name for x in data_out.filter(history_date=date_day)]
        len_week_in = len(documents_in)
        len_week_out = len(documents_out)
        # Documentos em pendência hoje acrescido dos documentos em pendência durante essa semana.
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        # dados da semana.
        data['week_data_in'].append(len_week_in)
        data['week_data_out'].append(len_week_out)
        data['week_data_dif'].append(len(documents_dif_history))
        data['days'].append(date_day.strftime('%d/%m'))
        date_day += day
    return data


def cad_templates(os, path, nome, status, path_img_crop=None, dimen={}):
    """
    Cadastra o template em questão tendo como base os inputs: (Parameters)
    ----------
    ambiente: STR
        Ambiente de projeto selecionado (engenharia, WestRock, etc...)
    os : STR
        Código da ordem de serviço escolhido pelo usuário.
    path : STR
        Caminho do template cadastrado no servidor.
    nome: STR
        Nome do template fornecido pelo usuário
    user : STR
        Usuário que cadastrou o documento.
    tipo_item : STR
        Código do greendocs para o tpo de item a ser cadastrado, por padrão é documento externo.
    disc : STR
        Disciplina do documento que será cadastrado, por algum motivo a documentação precisa desse dado
        ESSA INFORMAÇÃO DEVE SER SERIALIZADA POSTERIORMENTE
    Returns
    ---------
        None.

    from weba1.models import cad_templates


    """
    defaults = {
        'template_os': os,
        'template_nome': nome
    }
    obj_filter = TbTemplates.objects.filter(template_os=os, template_nome=nome)
    if obj_filter.exists():
        for obj in obj_filter:
            obj.delete()

    qr, created = TbTemplates.objects.update_or_create(template_path=path, template_data=datetime.now(),
                                                       template_status=status,
                                                       template_path_highlighted_crops=path_img_crop,
                                                       defaults=defaults,
                                                       template_x_pdf_len=dimen['template_x_pdf_len'] if 'template_x_pdf_len' in dimen else None,
                                                       template_y_pdf_len=dimen['template_y_pdf_len'] if 'template_y_pdf_len' in dimen else None,
                                                       template_x_img_len=dimen['template_x_img_len'] if 'template_x_img_len' in dimen else None,
                                                       template_y_img_len=dimen['template_y_img_len'] if 'template_y_img_len' in dimen else None,
                                                       )
    return qr


def cad_plans(id_temp, dict_plans):
    """
    Cadastra as células das planilhas fornecidas pelo usuário tendo como base os inputs: (Parameters)
    ----------
    id_temp: STR
        Id do template cadastrado relacionado ao arquivo que contém as planilhas cadastradas
    dict_plans : STR
        Código da ordem de serviço escolhido pelo usuário.
    Returns
    -------
    None
    """
    for atr in dict_plans.keys():  # Varre o dicionário recebido com os dados para cadastro da planilha
        for cell in dict_plans[atr]:
            qr = TbCells(cells_id=id_temp, cells_atributo=atr, cells_plan=cell[0], cells_cel=cell[1])
            qr.save()  # Salva a querie executada


def create_crops_in_image(tmp_img_path, img_path, template_obj: TbTemplates):
    image = cv2.imread(tmp_img_path)
    list_crops = [(i.crop_x1, i.crop_y1, i.crop_x2, i.crop_y2) for i in
                  TbCrops.objects.filter(id_template=template_obj)]
    # red color in BGR
    color = (0, 0, 255)
    # Line thickness of 2 px
    thickness = 7
    font = cv2.FONT_HERSHEY_SIMPLEX
    for index, tuple_axis in enumerate(list_crops):
        x1, y1, x2, y2 = tuple_axis
        start_point = (x1, y1)
        # Ending coordinate, here (220, 220)
        # represents the bottom right corner of rectangle
        end_point = (x2, y2)
        image = cv2.rectangle(image, start_point, end_point, color, thickness)
        image = cv2.putText(image, f'{index + 1}', (x1 - 30, y1 - 15), font, 5, color, thickness, cv2.LINE_AA)

    cv2.imwrite(img_path, image)


def cad_crops(obj_template, cortes):  # Cadastra vários crops usando o ID e os cortes

    if cortes:
        for atrib in cortes.keys():  # Para cada atributo relacionado ao corte
            if TbCrops.objects.filter(id_template=obj_template, id_campos_gren__tb_cmt_id=atrib).exists():
                for obj_crop in TbCrops.objects.filter(id_template=obj_template, id_campos_gren__tb_cmt_id=atrib):
                    obj_crop.delete()

            for corte in cortes[atrib]:
                cad_crop(obj_template, atrib, corte)
    create_crops_in_image(str(obj_template.template_path), obj_template.template_path_highlighted_crops,
                          obj_template)


def cad_crop(tem_id, id_campos_green, pos):
    """
    Cadastra o corte em questão tendo como base os inputs: (Parameters)
    ----------
    tem_id: STR
        Id do template cadastrado relacionado a um dos cortes
    atributo : STR
        Código da ordem de serviço escolhido pelo usuário.
    pos : STR
        Caminho do template cadastrado no servidor.
    Returns
    -------
    None
    """
    obj_cmt = TbCamposMapeadosTemplate.objects.get(pk=id_campos_green)
    qr = TbCrops(id_template=tem_id, id_campos_gren=obj_cmt, crop_x1=pos[0], crop_y1=pos[1], crop_x2=pos[2],
                 crop_y2=pos[3])
    qr.save()  # Salva a query executada


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def cons_template(os, ambiente, nome_template):
    """
    Essa função retorna um dicionário do template selecionado para verificação
    """
    cons_temp = TbTemplates.objects.filter(template_os=os).filter(template_ambiente=ambiente).filter(
        template_nome__contains=nome_template)
    id = cons_temp[len(cons_temp) - 1]  # Recebe o cadastro mais atual do item (não aceita índice negativo)
    cons_crops = TbCrops.objects.filter(crop_id=id)  # Filtra os cortes com ID daquele template
    atributos = list()  # Cria lista dos atributos do corte em questão
    coords = list()  # Cria lista de coordenadas em que o corte se ajusta
    for crop in cons_crops:
        atributos.append(crop.crop_atributo)
        # Incrementa uma lista na lista de posições
        coords.append([crop.crop_x1, crop.crop_y1, crop.crop_x2, crop.crop_y2])

    dict_cortes = {};
    i = 0  # Cria dicionário dos cortes
    for atrib in atributos:
        dict_cortes[atrib] = coords[i];
        i += 1  # Popula o dicionário e incrementa uma posição na lista das coordenadas

    return dict_cortes  # Retorna o dicionário dos cortes


@shared_task(bind=True, max_retries=2, default_retry_delay=5, name='documentacao.utils.update_history')
def update_history(self, date=None):
    """
    Atualiza o histórico de documentos

    -------
    date : str
        data no formato d/m/Y
    """

    if not date:
        time = timezone.localtime(timezone.now())
        today = time.date()
        date = today.strftime('%d/%m/%Y')
    else:
        time = datetime.strptime(date, '%d/%m/%Y')
        today = time.date()
    # busca os documentos em cada atividade
    ambiente = 'greendocs.a1.ind.br'
    busca = ((30020, 30024, 'Finalizado', 'Data_Finalizado'), (30020, 30029, 'Finalizado EXT', 'Data_Finalizado'),
             (30020, 30024, 'Upload Responsável', 'Entrega_realizada'),
             (30020, 30029, 'Upload Responsável EXT', 'Entrega_realizada'))
    for projeto, tipo_item, atividade, campo in busca:
        # Verifica se precisa pegar todos os documentos ou somente os de hoje.
        url = (f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
               "camposPesquisa={" f"16:'0|_|Docs de Projeto - {atividade}'"
               f",'{campo}':'{date}'"
               "}&retornaMetadados=True")
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        response_doc = request1.json()
        for document in response_doc:
            document_name, document_rev, document_act = document['Nome_Documento'], document['NumeroRevisao'], document[
                'NomeAtividade']
            url = f"https://{ambiente}/api/v2/items?NomeDocumento={document_name}&TipoItem={tipo_item}"
            request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
            log_documentacao_request(url, 'GET', DEVEL)
            document = request1.json()
            document_os, document_disciplina, document_type = document['Numero_da_OS'], document.get('Disciplina',
                                                                                                     '-'), document.get(
                'Tipo_de_documento', '-')
            #  Verifica se o documento já foi cadastrado.
            query = TbHistory.objects.filter(history_document_name=document_name,
                                             history_document_rev=document_rev,
                                             history_document_act=document_act)
            # Verifica se é para inserir ou atualizar o dado.
            if not query:
                # Cadastra novo documento
                query = TbHistory(history_document_name=document_name, history_document_act=document_act,
                                  history_document_rev=document_rev, history_document_os=document_os,
                                  history_document_disciplina=document_disciplina,
                                  history_document_type=document_type,
                                  history_date=today)
                query.save()
            else:
                # Atualiza a data enquanto o documento estiver na atividade.
                query = TbHistory.objects.get(history_document_name=document_name,
                                              history_document_rev=document_rev,
                                              history_document_act=document_act)
                query.history_date = today
                query.save()
    return "Atualizado com sucesso!"


def fix_history(days):
    time = timezone.localtime(timezone.now())
    date_f = time.date()
    date_i = date_f - timedelta(days=days)
    date_range = [date_i, date_f]
    query = TbHistory.objects.filter(history_date__range=date_range)
    ambiente = 'greendocs.a1.ind.br'
    total = len(query)
    c = 0
    for row in query:
        nome_doc = row.history_document_name
        atividade = row.history_document_act
        if 'EXT' in atividade:
            tipo_item = 30029
        else:
            tipo_item = 30024
        url = f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        document = request1.json()
        document_type = document.get('Tipo_de_documento', '-')
        row.history_document_type = document_type
        row.save()
        c += 1
        print(f'{c} de {total}')


def update_task_worker(task_id, user='default'):
    if task_id:
        query = TaskResult.objects.get(task_id=task_id)
        if query:
            query.worker = user
            query.save()
            return True
    return False


def cons_tipos():  # Consulta os tipos item
    return TbTipoItem.objects.all()


def cons_proj():  # Consulta os projetos cadastrados
    return TbProjects.objects.all()


def cons_disc():
    return TbDisciplina.objects.all()


def list_doc_cons(tb, item):
    if tb == 'tipo':  # Se for consulta de tipo_item, retorna a correspondência
        return TbTipoItem.objects.filter(desc=item)
    elif tb == 'disp':
        return TbDisciplina.objects.filter(disciplina_en=item)
    elif tb == 'fin':
        return TbFinalidades.objects.filter(andritz=item)
    elif tb == 'key':
        return TbChaves.objects.all()


def ld_path(doc, rev):
    """

    Parameters
    ----------
    doc : STR
        Código do documento no greendocs.
    rev : STR
        Revisão do documento no greendocs.

    Returns
    -------
    O caminho do documento em questão no servidor para realização do upload OU
    False se não encontrou  caminho do documento na revisão
    """
    cons_doc = TbDocuments.objects.filter(doc)  # Recebe todas as versões do documento

    for doc in cons_doc:  # Varre todos, até encontrar a revisão em questão
        qr = TbListDoc.objects.objects.filter(list_doc_id=cons_doc.list_doc_id)
        if qr.list_doc_rev == rev:  # Se a revisão do documento em questão for igual
            return qr.list_doc_path  # Retorna o caminho do item

    return False  # Retorna falso se não encontrou


def update_disp(d_pt, d_en, ap):  # Atualiza a tabela
    qr = TbDisciplina(disciplina_pt=d_pt, disciplina_en=d_en, aprovador=ap)
    qr.save()  # Salva a query executada


def update_tipo(d, tipo):  # Atualiza a tabela de tipos item
    qr = TbTipoItem(desc=d, num=tipo)
    qr.save()  # Salva a query executada


def update_fin(andr, a):  # Atualiza a tabela
    qr = TbFinalidades(andritz=andr, a1=a)
    qr.save()  # Salva a query executada


def update_key(conjunto, bomba):  # Atualiza a tabela das chaves com conjunto e bomba
    qr = TbChaves(conj=conjunto, bomb=bomba)
    qr.save()  # Salva a query executada


def cadastra_list_doc():
    ldocs = pd.ExcelFile(
        ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static', 'a1_list_doc.xlsx'))
    disp = ldocs.parse(sheet_name=1)  # Carrega as disciplinas
    tipos = ldocs.parse(sheet_name=2)  # Carrega os tipos itens disponíveis
    fin = ldocs.parse(sheet_name=3)  # Associa as disciplinas à variavel fin
    chaves = ldocs.parse(sheet_name=6)  # Carrega as chaves de bombas e equipamentos

    for d in disp.iterrows():
        if not (TbDisciplina.objects.filter(disciplina_pt=d[1][0], disciplina_en=d[1][1], aprovador=d[1][2])):
            update_disp(d[1][0], d[1][1], d[1][2])
            print(d[1][0], d[1][1], d[1][2])

    for tipo in tipos.iterrows():
        if not (TbTipoItem.objects.filter(desc=tipo[1][0], num=tipo[1][1])):  # Senão está cadastrado, cadastra
            update_tipo(tipo[1][0], tipo[1][1])
            print(tipo[1][0], tipo[1][1])

    for f in fin.iterrows():
        if not (TbFinalidades.objects.filter(andritz=f[1][0], a1=f[1][1])):  # Senão está cadastrado, cadastra
            update_fin(f[1][0], f[1][1])
            print(f[1][0], f[1][1])

    for key in chaves.iterrows():
        if not (TbChaves.objects.filter(conj=key[1][0], bomb=key[1][1])):  # Senão está cadastrado, cadastra
            update_key(key[1][0], key[1][1])
            print(key[1][0], key[1][1])
    cad_status_list_doc()  # Cadastra os status do listdoc
    cad_projects()  # Cadastra os projetos conforme mapa


def cad_status_list_doc():
    """
    Cadastra os status possíveis das listas geradas
    """
    list_status = ['Documento Novo', 'Documento Cadastrado', 'Documento Comentado',
                   'Documento de revisão menor ou igual']
    for status in list_status:
        if not (TbListDocStatus.objects.filter(status_list_doc=status)):  # Senão está cadastrado, cadastra
            qr = TbListDocStatus(status_list_doc=status)
            qr.save()


def cad_projects():
    """
    Cadastra o projeto e seu respectivo ambiente
    ambientes mapeados internos:
    'A1 Engenharia':30020,'A1GED (SoftExpert)':30022,'A1 Energia':30024,'A1 Financeiro':30025,
                'A1 Viagens':30026,'A1 Viabilidade':30027,'A1 Recursos Humanos':30028,
    """
    projetos = {'A1 Engenharia': 30020, 'WestRock': 30030, 'IRANI': 30041, 'BRACELL': 30038, 'LENZING': 30039,
                'TANAC': 30043}
    for projeto in projetos.keys():
        if not (TbProjects.objects.filter(projeto_nome=projeto,
                                          projeto_cod=projetos[projeto])):  # Senão está cadastrado, cadastra
            qr = TbProjects(projeto_nome=projeto, projeto_cod=projetos[projeto])
            qr.save()  # Salva a query


def dashboards_data(tool=None, os_doc=None, disciplina=None, tipo_doc=None, description=None,
                    data_inicial=None, data_final=None, all=True):
    """

    Parameters
    tool: str
        Filtro para a ferramenta.
    os_doc : str
        Filtro para o número da OS.
    disciplina : str
        Filtro para a disciplina.
    tipo_doc: str
        Filtro para o tipo de documento
    description: str
        Filtro para a descrição do report
    data_inicial : str
        Filtro para a data inicial. '12-20-2020'
    data_final : str
        Filtro para a data final. '2020-12-9'
    all : bool
        Se verdadeiro traz todos os dados filtrados, se falso traz o ultimo mês.

    Returns
    area_data : list
        Lista com a quantidade de documentos.
    area_week : list
        Lista com as semanas.
    err_data : list
        Lista com quantidade de erros.
    err_week : list
        Lista com o intervalo de semanas
    list_disc : list
        Lista de disciplinas.
    list_os : list
        Lista de OS.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=6)
    day = timedelta(days=1)
    # Filtra pela ferramenta
    if tool:
        query = TbDocuments.objects.filter(report_id__register_id__tool_id__tool_name=tool)
    else:
        query = TbDocuments.objects.all()
    # dados
    data = {'area_data': [], 'area_week': [], 'err_data': [], 'err_week': []}
    data['list_os'] = {doc.document_os for doc in query}
    data['list_disc'] = {doc.document_disciplina for doc in query}
    data['list_func'] = {doc.report_id.report_desc for doc in query}
    data['list_type'] = {doc.document_type for doc in query}
    # Se o usuário informar a data inicial e final.
    if data_inicial and data_final:
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    query = query.order_by('report_id__report_time')
    if not all and query:
        date_f = query[len(query) - 1].report_id.report_time
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    # Filtros adicionais
    if os_doc:
        query = query.filter(document_os=os_doc)
    if disciplina:
        query = query.filter(document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(document_type=tipo_doc)
    if description:
        query = query.filter(report_id__report_desc=description)
    if not query:
        data.update({'area_data': [0], 'area_week': [0], 'err_data': [0], 'err_week': [0],
                     'list_disc': [0, 0, 0, 0, 0, 0, 0, 0, 0]})
        return data
    # Inicialização das variáveis.
    date_i = query[0].report_id.report_time
    date_f = query[len(query) - 1].report_id.report_time
    date_w = date_i + week
    # Gráfico de área.
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(report_id__report_time__range=date_range)
        data['area_data'].append(len(query_week))
        data['area_week'].append(date_w.strftime('%d/%m'))
        # Gráfico de barra
        erros = 0
        for doc in query_week:  # Para cada documento da lista dos recebidos
            qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
            if qr_err:
                for err in qr_err:
                    if err.error_item != 0:  # Se o item de erro for diferente de 0
                        erros += 1  # Acrescenta um erro
        data['err_data'].append(erros)
        data['err_week'].append(date_i.strftime('%d/%m') + ' - ' + date_w.strftime('%d/%m'))
        # Próxima semana
        date_i = date_w + day
        date_w += week + day
    # Gráfico de pizza
    disciplinas = []
    for doc in query:  # Para cada documento da lista dos recebidos
        disciplinas.append(doc.document_disciplina)  # Coloca na lista a disciplina em questão
    all_disc = ['A - Automação', 'M - Mecânica', 'C - Civil/Estrutura Metálica', 'E - Elétrica',
                'I - Instrumentação', 'M - Tubulação', 'S - Suprimentos', 'G - Gerenciamento', 'P - Processo']
    data['list_disc'] = [disciplinas.count(dc) for dc in all_disc]
    return data


def cons_week_err(tool_name, date_range):  # Consulta os erros do list doc na semana
    query = TbDocuments.objects.filter(report_id__report_time__range=date_range).order_by('report_id__report_time')
    query_week = query.filter(report_id__register_id__tool_id__tool_name=tool_name)  # Restringe pela ferramenta listdoc
    for doc in query_week:  # Para cada documento na query semanal
        qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
        if qr_err:  # Se encontrou o erro
            for err in qr_err:  # Para cada erro na query de erros
                if err.error_item != 0:  # Se o item de erro for diferente de 0
                    query_week.exclude(document_id=doc.id)  # Retira o ID que não apresenta erro da Query
    return query_week  # Ao final do processo retorna a query com os documentos que apresentam erros


class GreenDocs:
    def __init__(self, os_num):
        self.os_num = os_num
        self.os_id = TbServiceOrder.objects.get(tb_so_num=os_num)
        if not self.os_id:
            raise Exception(f'A os {self.os_num} não foi encontrada no banco de dados')
        self.ambiente = 'greendocs.a1.ind.br'
        self.projeto = 30020
        self.tipo_item = 30024
        self.data_columns = {'Numero_do_cliente': 'tb_gd_id_pp', 'Numero_da_OS': 'tb_gd_id_so',
                             'NumeroRevisao': 'tb_gd_rev', 'Nome_Documento': 'tb_gd_doc_num', 'TAG': 'tb_gd_tag',
                             'GR_Referenciada': 'tb_gd_cod', 'Situacao': 'tb_gd_status', 'NomeAtividade': 'tb_gd_acti',
                             'Entrega_realizada': 'tb_gd_time'}

    def get_pipe_part_id(self, tag_str):
        """
        Obtém o id do pipe part
        """
        try:
            pipe = Pipe(tag_str, self.os_id)
            pipe_part_id = pipe.select_id_pipe()[1]
        except:
            pipe_part_id = None
        return pipe_part_id

    def get_documents(self):
        """
        Obtém os dados do greendocs.

        Returns
        -------
        df_docs : DataFrame
            DataFrame com os dados da OS informada.

        """
        tz = tmz('America/Sao_Paulo')
        campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{self.os_num}"'  # Campos dos isométricos por os
        url = (
                    f'https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}' '&camposPesquisa={' + campos + '}'
                                                                                                                                              '&retornaMetadados=1')
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        if request1.ok:
            response_doc = request1.json()
            if response_doc:
                df_docs: DataFrame = pd.DataFrame(response_doc, columns=self.data_columns.keys())
                df_docs.rename(columns=self.data_columns, inplace=True)
                df_docs['tb_gd_id_pp'] = [self.get_pipe_part_id(x) for x in df_docs['tb_gd_tag']]
                df_docs['tb_gd_id_so'] = [self.os_id for _ in range(len(df_docs))]
                df_docs['tb_gd_time'] = [datetime.strptime(x, '%d/%m/%Y').replace(tzinfo=tz)
                                         if x else None for x in df_docs['tb_gd_time']]
                df_docs.replace(np.nan, None, inplace=True)
                return df_docs
        return pd.DataFrame({})

    def import_data(self):
        """
        Cadastra os documentos no banco de dados

        Returns
        -------
        status : str
            Status da operação.

        """
        df_docs = self.get_documents()
        if df_docs.empty:
            status = f'nenhum documento encontrado na os {self.os_num}'
        else:
            objs = (TbGreenDocs(**row) for index, row in df_docs.iterrows())
            TbGreenDocs.objects.bulk_create(objs, 100)
            status = f'{len(df_docs)} documentos cadastrados na os {self.os_num}'
        return status

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        df_docs : DataFrame
            DataFrame com os dados da OS informada.

        """
        query = TbGreenDocs.objects.filter(tb_gd_id_so=self.os_id)
        df_docs = pd.DataFrame(query.values())
        return df_docs


def log_documentacao_request(url, method, servidor):
    """
    Função para guardar as informações sobre os logs da documentação
    :param url: str() -> Requisição url feita para o servidor
    :param method: str() -> metodo usado para fazer a URL
    :param servidor: str() -> qual é o servidor que está sendo utilizado, devel ou produção
    :return:None
    """
    try:
        obj_doc_log = DocumentacaoLogsRequests(tb_log_req_url_request=url, tb_log_req_method=method,
                                               tb_log_req_type=servidor)
        obj_doc_log.save()
    except:
        print("Problema ao salvar log Documentação")


def block_robodoc_verify():
    """
    Função para veriricar se o número máximo de requisições feitas ultrapassou o limite imposto no robodoc
    :return: bool
    """
    start = date(datetime.today().year, datetime.today().month, 1)
    end = start + relativedelta(months=1)
    count_requests = DocumentacaoLogsRequests.objects.filter(tb_log_req_time_now__range=[start, end]).count()
    block_robodoc = False
    if (count_requests >= ROBODOC_MAX_REQUEST) and BLOCK_ROBODOC:
        block_robodoc = True

    return block_robodoc


def copy_temp_path(path_block_to_copy: str):
    """
    Funcao para copiar um bloco para uma pasta temporaria
    :param path_block_to_copy: caminho do bloco que se deseja copiar
    :return: caminho do bloco copiado.
    """

    temp_path = create_path()
    path_copy = temp_path + '\\' + path_block_to_copy.split("\\")[-1]
    shutil.copy(path_block_to_copy, path_copy)
    return path_copy


def convert_image_to_base64(path_img):
    file = open(path_img, 'rb')
    base_64_img = base64.b64encode(file.read()).decode()
    file.close()
    return base_64_img
