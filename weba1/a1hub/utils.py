from os import path as ospath, listdir, mkdir
from tempfile import NamedTemporaryFile
import zipfile
from celery import shared_task, Task
from celery_progress.backend import ProgressRecorder
from time import sleep
from django_celery_results.models import TaskResult
from pandas import DataFrame
from numpy import nan
from django.core.files.storage import FileSystemStorage
from ldap3 import Server, Connection
from documentacao.models import TbErrors, TbReports

from geral.utils import *

BASE_DIR = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
POPPLER_PATH = ospath.join(BASE_DIR, 'poppler-0.68.0', 'bin')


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
    # Cria a pasta temporária.
    tmp = create_path()
    fs = FileSystemStorage(location=tmp)
    # Salva os arquivos localmente.
    for file in path:
        fs.save(file.name, file)
        if is_file:
            tmp = ospath.join(tmp, file.name)
    return tmp


def verify_user(requests):
    # (fulano.tal, Fulano de Tal, geral)
    username = requests.session.get('username')
    password = requests.session.get('password')
    if username and password:
        server = Server('ad.a1.ind.br', 3268)
        conn = Connection(server, f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', password)
        if not conn.bind():
            conn.unbind()
            return None
        else:
            # user:a1ferramentas
            conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                              'Jo2e5jhnzbgMzKSzN4rw')
            conn.bind()
            # Verifica qual o grupo do usuário.
            for group in ('sea', 'doc', 'geral'):
                if conn.search(
                        search_base='DC=ad,DC=a1,DC=ind,DC=br',
                        search_filter=f'(&(objectClass=user)(cn={username})(memberOf=CN={group},CN=Users,DC=ad,DC=a1,DC=ind,DC=br))',
                        attributes=['cn', 'displayName', 'memberOf']
                ):
                    break
            # Obtém as informações da pessoa.
            conn.search(f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', '(objectClass=*)',
                        attributes=['cn', 'displayName', 'memberOf', 'initials', 'uidNumber'])
            dict_ldap = conn.entries[0].entry_attributes_as_dict
            user_info = (
            username, dict_ldap['displayName'][0], group, dict_ldap['initials'][0], dict_ldap['uidNumber'][0])
            conn.unbind()
            return user_info
    return ''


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
                values = ([row_task.task_id], [row_tool.tool_version], [row_report.report_user], [row_report.report_desc],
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


class ProgressTask(Task):
    def __call__(self, *args, **kwargs):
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
            print(f'status: {round(100*current/self.total, 2)}%, description: {description}')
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

@shared_task(bind=True, base=ProgressTask, name='weba1.models.sleeping')
def task_sleeping(self, *args, **kwargs):
    return self.sleeping()
