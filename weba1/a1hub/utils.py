from os import path as ospath, listdir, mkdir, makedirs
from shutil import copy as copy_file
from tempfile import NamedTemporaryFile
import zipfile
from celery import shared_task, Task
from celery_progress.backend import ProgressRecorder
from time import sleep
from django_celery_results.models import TaskResult
from pandas import DataFrame
from numpy import nan
from pytz import timezone as tmz
import pytz
from documentacao.models import TbErrors, TbReports
from intranet.models import TbCadastroGeral
from datetime import datetime
from .defines import basic_tools
from . import models
import shutil
from dateutil.relativedelta import relativedelta
from threadlocals.threadlocals import get_current_request

from a1hub.models import TbServiceOrder, TbTypeOfCtrl, TbDiscipline, TbCtrlPendency, TbPendency, TbPendencyTime, \
    TbEncode, TbTool, TbLogsBlocked
from tubulacao.models import TbStatus, TbPipePart

from django.utils import timezone
from flexibilidade.models import TbSystemFlex, TbWorkSystemFlex, TbSystemFlexTime

from pandas.io.sql import read_sql

status_ctrl = {1: 'NOVO', 2: 'EM ANDAMENTO', 3: 'CONCLUIDO', 4: 'EM ESPERA', 5: 'CANCELADO'}
BASE_DIR = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
POPPLER_PATH = ospath.join(BASE_DIR, 'poppler-0.68.0', 'bin')

from intranet.models import TbOs, TbCadastroGeral, TbCgContrato
from a1hub.models import TbPerson, TbLogs, TbHistoricTask
from ldap3 import Server, Connection
from datetime import datetime, timedelta
import re
import os

import smtplib  # ssl #Permite envio automágico de emails
# from email import encoders
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
import pytz

email = "listdoc@a1.com.br"  # Email de automação da ferramenta


def create_path(make_dir=True):
    """
    Cria uma pasta temporária.

    Parameters
    -------
    make_dir : bool, optional, default True
        Opção para criar ou não a pasta.

    Returns
    -------
    tmp : str
        Caminho da pasta criada.

    """
    # Cria uma pasta Temp fora do projeto.
    dir = ospath.join(BASE_DIR, 'Temp')
    if 'Temp' not in listdir(BASE_DIR):
        mkdir(dir)
    # Cria um nome aleatório que ainda não existe na pasta.
    while True:
        tmp = NamedTemporaryFile(dir=dir).name
        if ospath.split(tmp)[-1] not in listdir(ospath.dirname(tmp)):
            break
    # Cria a nova pasta com o nome aleatório.
    if make_dir:
        mkdir(tmp)
    return tmp


def zip_path(tmp):
    """
    Compacta uma pasta.

    Parameters
    ----------
    tmp : str
        Caminho da pasta que será compactada.

    """
    zip_file = tmp + '.zip'
    list_dir = [(ospath.join(tmp, x), '') for x in listdir(tmp)]
    i = 0
    while i < len(list_dir):
        if ospath.isdir(list_dir[i][0]):
            for file in listdir(list_dir[i][0]):
                # tupla contendo arquivo e pasta onde será salvo.
                list_dir.append((ospath.join(list_dir[i][0], file),
                                 ospath.join(list_dir[i][1], ospath.basename(list_dir[i][0]))))
        i += 1
    with zipfile.ZipFile(zip_file, 'w', compression=zipfile.ZIP_DEFLATED) as my_zip:
        for file, path in list_dir:
            if ospath.isfile(file):
                my_zip.write(file, arcname=ospath.join(path, ospath.basename(file)))
    return zip_file


def copy_arq(origin, dest):
    """
    Função que move arquivos da origem ao destino especificado, criando pastas intermediarias
    Input:
        origin: str
            Caminho de origem do arquivo em questão
        dest: str
            Destino do arquivo
    Returns: None, uma vez que a função requerente já sabe o destino
    """
    if not (ospath.exists(ospath.dirname(dest))):  # Se o destino não existe, no caso de arquivo novo
        makedirs(ospath.dirname(dest))
        pass

    copy_file(origin, dest)


def get_tool_db(tool_name, csv=False, full=True):
    if full:
        query = TbErrors.objects.filter(document_id__report_id__register_id__tool_id__tool_name=tool_name)
        keys = ('task_id', 'tool_version', 'report_user', 'report_desc', 'document_name', 'document_os',
                'document_file', 'document_ext', 'document_time', 'document_status', 'document_reason', 'error_item',
                'error_desc', 'error_expected_value')
    else:
        query = TbReports.objects.filter(register_id__tool_id__tool_name=tool_name)
        keys = ('tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc')
    if query:
        df = dict.fromkeys(keys, [nan])
        df = DataFrame(df)
        for row in query:
            if full:
                row_document = row.document_id
                row_report = row_document.report_id
                row_register = row_report.register_id
                row_task = row_report.task_id
                row_tool = row_register.tool_id
                values = (
                [row_task.task_id], [row_tool.tool_version], [row_report.report_user], [row_report.report_desc],
                [row_document.document_name], [row_document.document_os], [row_document.document_file],
                [row_document.document_ext], [row_document.document_time], [row_document.document_status],
                [row_document.document_reason], [row.error_item], [row.error_desc],
                [row.error_expected_value])
            else:
                row_register = row.register_id
                row_tool = row_register.tool_id
                values = ([row_tool.tool_version], [row.report_time], [row.report_duration],
                          [row.report_length], [row.report_ratio_ok], [row.report_ratio_error],
                          [row.report_ratio_fail], [row.report_environment], [row.report_user],
                          [row.report_desc])
            mat = dict(zip(keys, values))
            mat = DataFrame(mat)
            df = df.append(mat, ignore_index=True)
        df.dropna(inplace=True)
    else:
        return None
    if csv:
        base_dir = create_path()
        file = ospath.join(base_dir, f'{tool_name}_data.csv')
        df.to_csv(file, index=False)
        return file
    else:
        return df
    return None


def update_task_worker(task_id, user='default'):
    if task_id:
        query = TaskResult.objects.get(task_id=task_id)
        if query:
            query.worker = user
            query.save()
            return True
    return False


def get_unique_tool_access(user, tool):
    """

    @param user:
    @param tool:
    @return:
    """
    query = models.TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id_ldap=user,
                                               tb_to_ac_id_tool__tb_tool_name=tool)
    if query:
        return query[0]
    else:
        return None


def parse_date_for_datetime(data):
    """
    Funçãozinha para transformar a data que vem no formato date para datetime
    """
    year, month, day = data.split('-')
    finish_date = datetime(int(year), int(month), int(day))
    return finish_date


def get_tool_access(**kwargs):
    # Verifica se o usuário está cadastrado no a1hub, se não cadastra.
    if kwargs.get('username'):
        search_person_in_hub = models.TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id_ldap=kwargs['username'])
    else:
        raise Exception('Chave username é obrigatória.')
    if not search_person_in_hub:
        if not kwargs.get('display_name') or not kwargs.get('initials') or not kwargs.get('uid'):
            raise Exception('Chaves display_name, initials e uid são obrigatórias')
        search_datas_intranet = TbCadastroGeral.objects.filter(
            tb_cg_id_login=kwargs['uid'])  # pega o objeto na intranet com todos os dados da pessoa
        if search_datas_intranet:  # se encontrar a pessoa transfere os dados pro a1hub
            person = search_datas_intranet[0]
            person_birth = parse_date_for_datetime(str(person.tb_cg_nascimento))
            person = TbPerson.objects.filter(tb_per_id_ldap=kwargs['username'])
            if not person.exists():
                register_in_tbperson = TbPerson(tb_per_id_cg=person.pk, tb_per_status=1,
                                                tb_per_id_ldap=kwargs['username'],
                                                tb_per_name=kwargs['display_name'], tb_per_initials=kwargs['initials'],
                                                tb_per_gender=person.tb_cg_sexo, tb_per_birthday=person_birth,
                                                tb_per_cpf=person.tb_cg_cpf)
                try:
                    register_in_tbperson.save()
                except:
                    raise Exception('Houve um erro ao transferir os dados entre as tabelas')
        else:  # se não encontrar da cagada
            raise Exception('Não foi encontrado os dados do usuario no banco da intranet')
        cad_tool_access([kwargs['username']], basic_tools,
                        3)  # cadastra todas as atividades padrões para a nova pessoa no a1hub
        query = models.TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id_ldap=kwargs['username'])
    else:
        query = models.TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id_ldap=kwargs['username'])
    # cria o dicionário com a relação de ferramenta e nível de acesso.
    user_info = {x.tb_to_ac_id_tool.tb_tool_name: x.tb_to_ac_id_acc.tb_acc_id for x in query}
    person = query[0].tb_to_ac_id_per
    user_info.update({'id_user': person.tb_per_id, 'name': person.tb_per_name, 'username': person.tb_per_id_ldap,
                      'initials': person.tb_per_initials})

    return user_info


def cad_tool_access(user_name_list, tool_name_list, acc_id):
    """
    Concede permissão para todos os usuários filtrados nas ferramentas filtradas,
    o padrão de acesso é o 3 para operacional.

    @param user_name_list: list() lista com os ids do ldap ['nome.sobrenome1', 'nome.sobrenome2'], gera raise se estiver
    vazio
    @param tool_name_list: list() lista com o nome das ferramentas ['A1ListDoc','A1Templates'], gera raise se estiver
    vazio
    @param acc_id: int() acessos dos usuários cadastrados nas ferramentas, 1:ADMIN, 2:GESTOR, 3:OPERACIONAL, 4:GUEST
    @return: Sem Retorno
    """
    if type(user_name_list) is not list:
        raise ValueError("user_name_list não é uma lista")
    elif not user_name_list:
        raise ValueError("user_name_list não possui usuários")
    if type(tool_name_list) is not list:
        raise ValueError("tool_name_list não é uma lista")
    elif not tool_name_list:
        raise ValueError("tool_name_list não possui Ferramentas")
    if type(acc_id) is not int:
        raise ValueError("acc_id não é um int")
    elif acc_id >= 5 or acc_id <= 0:
        raise ValueError("acc_id não está fora do range")

    person_filters = {'tb_per_id_ldap__in': user_name_list}
    tool_filters = {'tb_tool_name__in': tool_name_list}
    people = models.TbPerson.objects.filter(**person_filters)
    tools = models.TbTool.objects.filter(**tool_filters)
    access = models.TbAccess.objects.get(tb_acc_id=acc_id)
    objs = (models.TbToolAccess(tb_to_ac_id_per=person, tb_to_ac_id_tool=tool, tb_to_ac_id_acc=access)
            for person in people for tool in tools)
    models.TbToolAccess.objects.bulk_create(objs, 1000, ignore_conflicts=True)


def cad_all_tools(keyword):
    """
    Função que cadastra todos os usuários nas ferramentas informadas no argumento.
    @input keyword: str
        Ferramentas que devem ser cadastradas para todos os usuários no nível 3
    """
    all_person = [p.tb_per_name for p in TbPerson.objects.all() if p.tb_per_status]  # Lista de ques está com contrato
    tools = [tool.tb_tool_name for tool in TbTool.objects.all() if keyword in tool.tb_tool_name]
    if tools:  # Se encontrou ferrramentas com aquela palavra chave
        cad_tool_access(all_person, tools, 3)


def update_tool_access(user_name_list, tool_name_list, acc_id):
    """
    Atualiza permissão para todos os usuários filtrados nas ferramentas filtradas,
    o padrão de acesso é o 3 para operacional.

    @param user_name_list: list() lista com os ids do ldap ['nome.sobrenome1', 'nome.sobrenome2'], gera raise se estiver
    vazio
    @param tool_name_list: list() lista com o nome das ferramentas ['A1ListDoc','A1Templates'], gera raise se estiver
    vazio
    @param acc_id: int() acessos dos usuários cadastrados nas ferramentas, 1:ADMIN, 2:GESTOR, 3:OPERACIONAL, 4:GUEST
    @return: Sem Retorno
    """
    if type(user_name_list) is not list:
        raise ValueError("user_name_list não é uma lista")
    elif not user_name_list:
        raise ValueError("user_name_list não possui usuários")
    if type(tool_name_list) is not list:
        raise ValueError("tool_name_list não é uma lista")
    elif not tool_name_list:
        raise ValueError("tool_name_list não possui Ferramentas")

    if type(acc_id) is not int:
        raise ValueError("acc_id não é um int")
    elif acc_id >= 5 or acc_id <= 0:
        raise ValueError("acc_id não está fora do range")

    access_filter = {'tb_to_ac_id_per__tb_per_id_ldap__in': user_name_list,
                     'tb_to_ac_id_tool__tb_tool_name__in': tool_name_list}

    access = models.TbAccess.objects.get(tb_acc_id=acc_id)
    models.TbToolAccess.objects.filter(**access_filter).update(tb_to_ac_id_acc=access)


class ProgressTask(Task):
    def __call__(self, *args, **kwargs):
        self.superclass
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task"""
        # Variavéis de ambiente.
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        self.start_task()
        # Variáveis do celery.
        return self.run(*args, **kwargs)
        """
        _task_stack.push(self)
        self.push_request(args=args, kwargs=kwargs)
        try:
            return self.run(*args, **kwargs)
        finally:
            self.pop_request()
            _task_stack.pop()
        """

    def start_task(self):
        if not self.request.called_directly:
            self.progress.set_progress(0, 1, 'iniciando a tarefa...')
            task_id = self.request.id
            query = TaskResult.objects.get(task_id=task_id)
            if query:
                self.progress.set_progress(1, 1, 'Tarefa iniciada.')
                return True
            else:
                self.progress.set_progress(1, 1, 'Falha ao iniciar a tarefa.')
                raise Exception('O id da tarefa não foi encontrado no banco de dados.')
        else:
            print('A tarefa não foi criada, o progresso será exibido no console.')
            return False

    def new_progress(self, total, sleep_duration=None):
        self.total = total
        self.sleep_duration = sleep_duration

    def update_progress(self, current, description=''):
        current = min(current, self.total)
        if not self.request.called_directly:
            self.progress.set_progress(current, self.total, description)
        else:
            print(f'status: {round(100 * current / self.total, 2)}%, description: {description}')
        if self.sleep_duration:
            sleep(self.sleep_duration)
        if current < self.total:
            return current + 1
        return self.total

    def sleeping(self):
        # self.new_progress(5,2)
        for i in range(self.total):
            self.update_progress(i, f'Aguarde {self.sleep_duration * (self.total - i)} segundos')
        return 'Done'


@shared_task(bind=True, base=ProgressTask, name='a1hub.utils.sleeping')
def task_sleeping(self, *args, **kwargs):
    return self.sleeping()


class CtrlPendency:

    def __init__(self, obj_os, obj_pend, obj_discipline_dest, obj_person, num_hour=None,
                 date_time=None, pend_descrip=None, status=None):
        """
        Objeto para criar inserções de pendencias e também para retirar informações de pendencias do banco

        @param obj_os: obj() deve ser uma instancia de TbServiceOrder, gera um raise caso não for
        @param obj_pend: obj() deve ser uma instancia de TbPipePart ou TbSystemFlexTime, gera um raise se não for
        @param obj_discipline_dest: obj() deve ser uma instancia de TbDiscipline, gera um raise se não for
        @param obj_person: obj() deve ser uma instancia de TbPerson, gera um raise se não for
        @param num_hour: float() (opcional), quantidade de horas que a pessoa inseriu
        @param date_time: datetime() (opcional), caso não for passado o date_time é inserido o datetime.now() no lugar
        @param pend_descrip: str() (opicional) , descrição da pendencia
        @param status: str(), (opicional) deve ser um dos valores de status_ctrl em a1hub.utils, se caso não for passado
        será considerado status = status_ctrl[0], aconselha-se passar esse parametro.
        """
        if not isinstance(obj_os, TbServiceOrder):
            raise TypeError("num_os não é um objeto de TbServiceOrder")
        if (not isinstance(obj_discipline_dest, TbDiscipline)):
            raise TypeError("obj_discipline_dest não é objeto de TbDiscipline")
        if not isinstance(obj_person, TbPerson):
            raise TypeError("obj_person não é um objeto de TbPerson")
        if not isinstance(obj_pend, (TbPipePart, TbSystemFlex)):
            raise TypeError("obj_pend não é um objeto válido")

        self.tb_os = obj_os
        self.obj_pend = obj_pend
        self.tb_discipline_orig = self.select_obj_orig()
        self.tb_discipline_dest = obj_discipline_dest
        self.tb_person = obj_person
        self.num_hour = num_hour
        self.date_time = date_time
        self.pend_desc = pend_descrip
        self.status = status
        self.__tb_ctrl_pend = self.select_ctrl_pend()
        self.__tb_pend = self.select_pend()

    def select_obj_orig(self):
        """
        Função para selecionar o objeto de origem
        @return: retrone uma instancia de TbDiscipline
        """
        if (isinstance(self.obj_pend, TbPipePart)):
            return TbDiscipline.objects.filter(tb_disc_name='TUBULAÇÃO')[0]
        if (isinstance(self.obj_pend, TbSystemFlex)):
            return TbDiscipline.objects.filter(tb_disc_name='FLEXIBILIDADE')[0]

    def select_ctrl_pend(self):
        """
        Função para criar uma instancia de TbCtrlPendency, se caso não existir no banco um dado referente aos
        valores passados na instancia de CtrlPendency é feito uma inserção no banco
        @return: retorna uma instancia de TbCtrlPendency
        """
        tb_ctrl_pend = None
        if isinstance(self.obj_pend, TbPipePart):
            tb_ctrl_pend = TbCtrlPendency.objects.filter(tb_ctrl_pd_id_pp=self.obj_pend.tb_pp_id)

            if not tb_ctrl_pend:
                tb_ctrl_pend = TbCtrlPendency(tb_ctrl_pd_id_pp=self.obj_pend.tb_pp_id)
                tb_ctrl_pend.save()
            else:
                tb_ctrl_pend = tb_ctrl_pend[0]

        if isinstance(self.obj_pend, TbSystemFlex):
            tb_ctrl_pend = TbCtrlPendency.objects.filter(tb_ctrl_pd_id_sf=self.obj_pend)

            if not tb_ctrl_pend:
                tb_ctrl_pend = TbCtrlPendency(tb_ctrl_pd_id_sf=self.obj_pend)
                tb_ctrl_pend.save()
            else:
                tb_ctrl_pend = tb_ctrl_pend[0]

        return tb_ctrl_pend

    def select_pend(self):
        """
        Função para criar uma instancia de TbPendency, se caso não existir no banco um dado referente aos
        valores passados na instancia de CtrlPendency é feito uma inserção no banco
        @return: retorna uma instancia de TbPendency
        """
        tb_pend = TbPendency.objects.filter(tb_pd_id_so=self.tb_os, tb_pd_id_disc_orig=self.tb_discipline_orig,
                                            tb_pd_id_disc_dest=self.tb_discipline_dest,
                                            tb_pd_id_ctrl_pd=self.__tb_ctrl_pend,
                                            tb_pd_desc=self.pend_desc)
        if not tb_pend:
            tb_pend = TbPendency(tb_pd_id_so=self.tb_os, tb_pd_id_disc_orig=self.tb_discipline_orig,
                                 tb_pd_id_disc_dest=self.tb_discipline_dest, tb_pd_id_ctrl_pd=self.__tb_ctrl_pend,
                                 tb_pd_desc=self.pend_desc)
            tb_pend.save()
        else:
            tb_pend = tb_pend[0]
        return tb_pend

    def selec_last_pend_time(self):
        """
        Função para criar ouma instancia de TbPendencyTime a partir do banco de dados
        @return: retorna uma instancia de TbPendencyTime ou None caso não haja dados referentes no banco
        """

        pend_time = TbPendencyTime.objects.filter(tb_pdt_id_pd=self.__tb_pend)
        if not pend_time:
            last_pend_time = None
        else:
            last_pend_time = pend_time.latest('tb_pdt_work_load')

        return last_pend_time

    def insert_pend_time(self):
        """
        Função para inserir dados em TbPendencyTime
        @return: (1) caso a inserção seja bem sucedida, (0) caso seja feita um update no banco
        """
        last_pend_time = self.selec_last_pend_time()
        time_now = timezone.localtime(timezone.now())

        if not self.date_time:
            self.date_time = time_now

        if (not self.status) | (not (self.status in status_ctrl.values())):
            self.status = status_ctrl[1]

        if not self.num_hour:
            self.num_hour = 0

        if not last_pend_time:
            tb_pend_time = TbPendencyTime(tb_pdt_id_pd=self.__tb_pend, tb_pdt_time=self.date_time,
                                          tb_pdt_status=self.status,
                                          tb_pdt_id_person=self.tb_person, tb_pdt_work_load=self.num_hour)
            tb_pend_time.save()
            return 1
        else:
            if self.status != last_pend_time.tb_pdt_status:
                tb_pend_time = TbPendencyTime(tb_pdt_id_pd=self.__tb_pend, tb_pdt_time=self.date_time,
                                              tb_pdt_status=self.status, tb_pdt_id_person=self.tb_person,
                                              tb_pdt_work_load=self.num_hour)
                tb_pend_time.save()
                return 1
            else:
                tb_pend_time = TbPendencyTime(tb_pdt_id=last_pend_time.tb_pdt_id, tb_pdt_id_pd=self.__tb_pend,
                                              tb_pdt_time=self.date_time, tb_pdt_status=self.status,
                                              tb_pdt_id_person=self.tb_person, tb_pdt_work_load=self.num_hour)
                tb_pend_time.save()
                return 0


def get_sys_flex():
    t_os = TbServiceOrder.objects.get(tb_so_num=2121)
    list_system_flex = TbSystemFlex.objects.filter(tb_sf_id_so=t_os)
    for sys_flex in list_system_flex:
        pass


from pyodbc import connect, IntegrityError
from django.db import IntegrityError as DjangoIntegrityError
import pandas as pd
from weba1.settings import host_intra, password_intra, user_intra, host_hub, user_hub, password_hub, host_catraca, \
    user_catraca, password_catraca


class Query:
    def __init__(self, con_option):

        if con_option == 'intranet':
            self.conn = connect(
                DRIVER='{MySQL ODBC 3.51 DRIVER}',
                SERVER=host_intra,
                DATABASE='db_intranet',
                USER=user_intra,
                PASSWORD=password_intra)
            # self.conn = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_intranet;USER="+user_intra+";PASSWORD="+password_intra+""
        elif con_option == 'a1mat':
            self.conn = connect(
                DRIVER='{MySQL ODBC 3.51 DRIVER}',
                SERVER=host_intra,
                DATABASE='db_materials',
                USER=user_intra,
                PASSWORD=password_intra)
            # self.conn = "DRIVER={SQL Server};SERVER="+host_catraca+";DATABASE=DMPAcesso_V100;USER="+user_catraca+";PASSWORD="+password_catraca+";Authentication=SqlPassword"
        elif con_option == 'catraca':
            self.conn = connect(
                DRIVER='{SQL Server}',
                SERVER=host_catraca,
                DATABASE='DMPAcesso_V100',
                USER=user_catraca,
                PASSWORD=password_catraca)
            # self.conn = "DRIVER={SQL Server};SERVER="+host_catraca+";DATABASE=DMPAcesso_V100;USER="+user_catraca+";PASSWORD="+password_catraca+";Authentication=SqlPassword"
        else:
            self.conn = connect(
                DRIVER='{MySQL ODBC 3.51 DRIVER}',
                SERVER=host_hub,
                DATABASE='db_a1hub',
                USER=user_hub,
                PASSWORD=password_hub
            )
            # self.conn = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_hub + ";DATABASE=db_a1hub;USER=" + user_hub + ";PASSWORD=" + password_hub + ""

    def execute(self, query, intra=None, catraca=None):
        """
        Executa a query fornecida.
        """

        cursor = self.conn.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        self.conn.commit()  #

    def select_one(self, query, intra=None, catraca=None):
        """
        Retorna uma linha do dado encontrado.
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        data = cursor.fetchone()
        return data

    def select_all(self, query, intra=None, catraca=None, data_frame=False):
        """
        Retorna todas as linhas do dado encontrado.
        """

        if not data_frame:
            cursor = self.conn.cursor()
            try:
                cursor.execute(query)
            except Exception as e:
                raise Exception(f'Falha ao executar a query: {query}', e)

            data = cursor.fetchall()  #

            return data
        else:
            return read_sql(query, self.conn)

    def close(self):
        self.conn.close()


@shared_task(bind=True, name='a1hub.intranet_to_hub_os')
def intranet_to_hub_os(self):
    time_zone = tmz('America/Sao_Paulo')
    os_intra = TbOs.objects.all()

    for os in os_intra:
        t_os_hub = TbServiceOrder.objects.filter(tb_so_num=os.tb_os_num_os)

        try:
            date = datetime.combine(os.tb_os_data_abertura, datetime.min.time(), time_zone)
        except:
            date = None

        if not t_os_hub:
            t_service_order = TbServiceOrder(tb_so_id_os=os.tb_os_id, tb_so_num=os.tb_os_num_os,
                                             tb_so_type=os.tb_os_tipo, tb_so_open_date=date,
                                             tb_so_status=os.tb_os_status)
        else:
            t_os_hub = t_os_hub[0]
            t_service_order = TbServiceOrder(tb_so_id=t_os_hub.tb_so_id, tb_so_id_os=os.tb_os_id,
                                             tb_so_num=os.tb_os_num_os,
                                             tb_so_type=os.tb_os_tipo, tb_so_open_date=date,
                                             tb_so_status=os.tb_os_status)

        t_service_order.save()
    return "Migrado de intranet para o a1hub"


@shared_task(bind=True, name='a1hub.intranet_to_hub_cg')
def intranet_to_hub_cg(self):
    time_zone = tmz('America/Sao_Paulo')
    tb_cg = TbCadastroGeral.objects.all()
    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, 'CN=intranet,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Intranet%..')
    conn.bind()

    for person in tb_cg:

        if not person.tb_cg_id_login:
            uidnumb = 0
        else:
            uidnumb = person.tb_cg_id_login

        conn.search(
            search_base='CN=Users,DC=ad,DC=a1,DC=ind,DC=br',
            search_filter=f'(&(uidNumber={uidnumb}))',
            attributes=['sAMAccountName']
        )

        if not conn.entries:
            conn.search(
                search_base='OU=UsersFab,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                search_filter=f'(&(uidNumber={uidnumb}))',
                attributes=['sAMAccountName'])

            if not conn.entries:
                conn.search(
                    search_base='OU=UsersInativos,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                    search_filter=f'(&(uidNumber={uidnumb}))',
                    attributes=['sAMAccountName'])

        sAMAccountName = None
        if conn.entries:
            for result in conn.entries:
                sAMAccountName = result.sAMAccountName.values[0]

        tb_per = TbPerson.objects.filter(tb_per_id_cg=person.tb_cg_id)

        contrato = TbCgContrato.objects.filter(tb_cg_c_id_cg=person.tb_cg_id, tb_cg_c_status__in=['1', '3', '4'])

        if contrato:
            status = 1
        else:
            status = 0

        try:
            date = datetime.combine(person.tb_cg_nascimento, datetime.min.time(), time_zone)
        except:
            date = None

        if not tb_per:
            t_per = TbPerson(tb_per_id_cg=person.tb_cg_id, tb_per_id_proth=None, tb_per_status=status,
                             tb_per_id_ldap=sAMAccountName if sAMAccountName is not None else f_pal_find_cod_login(),
                             tb_per_name=person.tb_cg_nome, tb_per_initials=person.tb_cg_iniciais,
                             tb_per_gender=person.tb_cg_sexo,
                             tb_per_birthday=date, tb_per_cpf=person.tb_cg_cpf)
        else:
            tb_per = tb_per[0]
            t_per = TbPerson(tb_per_id=tb_per.tb_per_id, tb_per_id_cg=person.tb_cg_id, tb_per_id_proth=None,
                             tb_per_status=status, tb_per_id_ldap=sAMAccountName if sAMAccountName is not None else f_pal_find_cod_login(),
                             tb_per_name=person.tb_cg_nome, tb_per_initials=person.tb_cg_iniciais,
                             tb_per_gender=person.tb_cg_sexo,
                             tb_per_birthday=date, tb_per_cpf=person.tb_cg_cpf)
        try:
            t_per.save()
        except:
            continue
    return "Migrado de intranet para o a1hub"

def f_pal_find_cod_login():
    """
    Função que a partir do nome pega o email...
    """
    try:
        return ''
    except Exception as e:
        print(e)


def return_regex(t_os, type):
    """
    Função para retornar os regex que estão no banco de dados que informarão a area
    @param t_os: obj() Instancia de TbServiceOrder
    @param type: int() Tipo de controle começa em 1 e vai subindo, depende da OS
    @return: dict() retorna um dicionário com chave sendo o regex e o valor sendo a area para o tipo cadastrado
    """
    dict_encode = dict()
    t_encode = TbEncode.objects.filter(tb_enc_id_so=t_os, tb_enc_type=type)
    for code in t_encode:
        dict_encode[code.tb_enc_encode] = code.tb_enc_area_name

    if dict_encode:
        return dict_encode
    else:
        return None


def regex_to_area(dict_encode_area, tag_area):
    """
    FUnção para converter o padrão de encode regex para area
    @param dict_encode_area: dict() recebe um dicionário que contém a espressão regular como chave e a area como valor
    @param tag_area:A tag da area que será aplicado o regex
    @return: Retorna a area que contem na informaçao da tag, caso não seja encontrada a informação retorna None
    """
    if dict_encode_area:
        for encode in dict_encode_area:
            if re.search(encode, tag_area):
                return dict_encode_area[encode]
    return None


def env_mail(emails, subject, texto, fer_mail=None, path=None, versao=None):
    """
    Envia e-mail utilizando os seguintes argumentos:
    1. emails: São os endereços de e-mail dos receptores;
    2. subject: Assunto do e-mail, string de linha única;
    3. texto: Texto da mensagem que deseja ser disparada no email;
    4. path: Caminho onde estão os arquivos para upload, o padrão é None.
    """
    if fer_mail is None:
        fer_mail = email

    port = 25  # Porta de envio dos emails automágicos
    smtp_server = "smtp.a1.ind.br"  # Servidor A1
    # Cria uma mensagem com várias partes, assunto, etc...
    message = MIMEMultipart()
    message["From"] = fer_mail
    message["To"] = ", ".join(emails)  # Cria lista de e-mails separada por vírgulas
    message["Subject"] = subject
    message["Organization"] = "A1 Engenharia"
    message["Auto-Submitted"] = "yes"
    message["X-Auto-Response-Suppress"] = "OOF, DR, NDR, RN, NRN"
    message["Procedence"] = "bulk"
    message["X-A1-App"] = versao
    message.attach(MIMEText(texto, "plain"))  # Anexa a mensagem ao e-mail

    if path:
        arqs = listdir(path)
        arqs.sort()
        for arq in arqs:
            if 'Lista_Doc_' in arq or '.txt' in arq:
                arqi = ospath.join(path, arq)
                part = MIMEBase('application', "octet-stream")
                with open(arqi, 'rb') as file:
                    part.set_payload(file.read())
                encoders.encode_base64(part)  # Codifica o arquivo para base 64
                part.add_header('Content-Disposition', f'attachment; filename={arq}')  # Anexa no cabeçalho
                message.attach(part)  # Anexa o documento ao email

    # context = ssl.create_default_context()
    corpo = message.as_string()
    with smtplib.SMTP(smtp_server, port) as server:
        server.sendmail(fer_mail, emails, corpo.encode("utf-8"))


def register_log(username, tool):
    """
    Função que registra toda atividade que o usuario acessa na tb_logs
    1. Username: Nome de usuario
    2. Toll: Ferramenta que o usuario está acessando
    """
    if tool == 'all':
        tool = 'Home'
    search_id_person = TbPerson.objects.filter(tb_per_id_ldap=username, tb_per_status=1)
    obj_person = search_id_person[0]
    search_id_tool = TbTool.objects.filter(tb_tool_name=tool)
    if search_id_tool:
        obj_tool = search_id_tool[0]
        date_aces = datetime.now(tz=timezone.utc) - timedelta(hours=3)
        register_in_log = TbLogs(tb_log_id_person=obj_person, tb_log_id_tool=obj_tool, tb_log_dt_acess=date_aces)
        try:
            register_in_log.save()
        except DjangoIntegrityError:
            print("log não salvo pois tem um log igual a esse")


def return_person_by_login(id_user: str):
    obj_per = TbPerson.objects.filter(tb_per_id=id_user)
    if obj_per.exists():
        return obj_per[0]
    else:
        return None


def dict_gerenciamento_task_celery(celery):
    """
    Função necessária para cria dicionário de informações de execução das tasks
    da ferramenta de gerenciamento de tasks do A1hub.
    """

    # Cria dicionário antes de preenche-lo
    dict_tasks = {}

    # Seleciona as tasks neccessárias
    tasks_selectec = ['aniversario_rh', 'aniversario_sche', 'logs_vpn', 'cg_to_per', 'os_to_so', 'backup_dbs', 'clear_temp',
                      'dash_glpi']

    # Percorre dicionário CELERY_BEAT_SCHEDULE
    for key, filename in celery.items():
        # Verifica se esta na lista de tasks selecionadas
        if key in tasks_selectec:
            try:
                dict_tasks[key] = {
                    'data': (TaskResult.objects.filter(task_name=celery[key]['task']).order_by('-date_created')[
                                 0].date_created - relativedelta(hours=3)).strftime("%d/%m/%Y  %H:%M:%S"),
                    'status': TaskResult.objects.filter(task_name=celery[key]['task']).order_by('-date_created')[
                        0].status,
                    'worker': TaskResult.objects.filter(task_name=celery[key]['task']).order_by('-date_created')[
                        0].worker}
            except:
                dict_tasks[key] = {
                    'data': 'Não executado',
                    'status': 'Não executado',
                    'worker': 'Não executado'}


    return dict_tasks


def save_task_user_id(task):
    """
    Função com objetivo de gravar logs de uso das tasks
    """
    try:
        # Salva a task e usuário no django_ctrl
        user_id = get_current_request().session['user_info']['id_user']
        sleep(1)
        # task_result = TaskResult.objects.filter(task_id=task.id)
        # if task_result.exists():
        object_task = TbHistoricTask(tb_hist_task_id_person=user_id,
                                     tb_hist_task_id_task=task.id)
        object_task.save()
        print(f"uso da task {task.id} por {user_id} gravada com sucesso")
        # print(f"Task {task.id} Não encontrada!")

    except Exception as e:
        print(f"Erro: {str(e)}")


def converter_time_task_user(datetime_str):
    formato = "%Y-%m-%d %H:%M:%S.%f"
    datetime_atual = datetime.now()
    datetime_fornecido = datetime.strptime(datetime_str, formato)- timedelta(hours=3)

    diferenca = datetime_atual - datetime_fornecido

    if diferenca < timedelta(minutes=1):
        segundos = diferenca.seconds
        return f'Há {segundos} seg - {datetime_fornecido.strftime("%H:%M:%S")}'
    elif diferenca < timedelta(hours=1):
        minutos = diferenca.seconds // 60
        return f'Há {minutos} min - {datetime_fornecido.strftime("%H:%M:%S")}'

    elif diferenca < timedelta(days=1):
        horas = diferenca.seconds // 3600
        if horas == 1:
            return f'Há {horas} Hr - {datetime_fornecido.strftime("%H:%M:%S")}'
        else:
            return f'Há {horas} Hrs - {datetime_fornecido.strftime("%H:%M:%S")}'
    else:
        dias = diferenca.days
        if dias == 1:
            return f'Há {dias} dia - {datetime_fornecido.strftime("%H:%M:%S")}'
        else:
            return f'Há {dias} dias - {datetime_fornecido.strftime("%H:%M:%S")}'


def register_logs_blocked_in_firewall(file):
    """
    Função necessária para cadastrar informações de log
    via (.txt) exportado de Fortigate.
    """
    try:
        # Caminho para logs blocked VPN
        path_firewall = 'C:\\A1fer\\htdocs\\firewall'

        # Cria a pasta se ela não existir
        if not os.path.exists(path_firewall):
            os.makedirs(path_firewall)

        # Verifica se o arquivo de destino já existe
        caminho_arquivo_destino = os.path.join(path_firewall, os.path.basename(file))

        if not os.path.exists(caminho_arquivo_destino):
            # Copia o arquivo para a pasta de destino
            shutil.copy(file, path_firewall)
        else:
            return {'error': f"Nome do Arquivo ({os.path.basename(file)}) já existe!"}

        # Abre o arquivo em modo leitura
        with open(file, 'r') as arquivo:

            # Percorre todas as linhas do arquivo
            for message in arquivo:
                # Extrai policyname usando expressão REGEX
                policyname_match = re.search(r'policyname="([^"]+)"', message)
                if policyname_match:
                    policyname = policyname_match.group(1)
                else:
                    policyname = None

                # Extrai Local de acesso usando expressão REGEX
                country_match = re.search(r'srccountry="([^"]+)"', message)
                if country_match:
                    country = country_match.group(1)
                else:
                    country = None

                # Extrai IP usando expressão REGEX e verifica o tipo
                ip_match = re.search(r'srcip=([^ ]+)', message)
                if ip_match:
                    ip = str(ip_match.group(1))
                else:
                    ip = 0

                # Extrai Evento de envio usando expressão REGEX
                sentbyte_match = re.search(r'sentbyte=([^ ]+)', message)
                if sentbyte_match:
                    sentbyte = sentbyte_match.group(1)
                else:
                    sentbyte = 0

                # Extrai Evento de recebimento usando expressão REGEX
                rcvdbyte_match = re.search(r'rcvdbyte=([^ ]+)', message)
                if sentbyte_match:
                    rcvdbyte = rcvdbyte_match.group(1)
                else:
                    rcvdbyte = 0

                # Busca data e Hora
                date = re.search(r"date=(\d{4}-\d{2}-\d{2}) time=(\d{2}:\d{2}:\d{2})", message).group(1)
                time = re.search(r"date=(\d{4}-\d{2}-\d{2}) time=(\d{2}:\d{2}:\d{2})", message).group(2)

                # Concatena date e time
                timestamp = date + " " + time

                # Converte a string para datetime e subtrai 6 horas
                datetime_obj = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S') - timedelta(hours=6)

                # Formata o datetime para o formato '%Y-%m-%d %H:%M:%S'
                formatted_datetime = datetime_obj.strftime('%Y-%m-%d %H:%M:%S')

                # Cadastra dados no banco
                obj = TbLogsBlocked.objects.filter(tb_logs_blocked_policyname=policyname,
                                               tb_logs_blocked_country=country,
                                               tb_logs_blocked_ip=ip,
                                               tb_logs_blocked_time=formatted_datetime)

                if not obj.exists():
                    obj = TbLogsBlocked(tb_logs_blocked_policyname=policyname,
                                    tb_logs_blocked_country=country,
                                    tb_logs_blocked_ip=ip,
                                    tb_logs_blocked_time=formatted_datetime,
                                    tb_logs_blocked_receive=sentbyte,
                                    tb_logs_blocked_sent=rcvdbyte)
                    try:
                        obj.save()
                    except:
                        continue
        return {'success': 'Arquivo de log cadastrado com sucesso!'}
    except Exception as e:
        return {'error': f"Falha ao cadastrar logs. Erro: {str(e)}"}
