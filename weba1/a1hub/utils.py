import  os
from tempfile import NamedTemporaryFile
import zipfile
from celery import shared_task, Task
from celery_progress.backend import ProgressRecorder
from time import sleep
from django_celery_results.models import TaskResult

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
POPPLER_PATH = os.path.join(BASE_DIR, 'poppler-0.68.0', 'bin')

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
    dir = os.path.join(BASE_DIR, 'Temp')
    if 'Temp' not in os.listdir(BASE_DIR):
        os.mkdir(dir)
    # Cria um nome aleatório que ainda não existe na pasta.
    while True:
        tmp = NamedTemporaryFile(dir=dir).name
        if os.path.split(tmp)[-1] not in os.listdir(os.path.dirname(tmp)):
            break
    # Cria a nova pasta com o nome aleatório.
    if make_dir:
        os.mkdir(tmp)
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
    list_dir = [(os.path.join(tmp, x), '') for x in os.listdir(tmp)]
    i = 0
    while i < len(list_dir):
        if os.path.isdir(list_dir[i][0]):
            for file in os.listdir(list_dir[i][0]):
                # tupla contendo arquivo e pasta onde será salvo.
                list_dir.append((os.path.join(list_dir[i][0], file),
                                 os.path.join(list_dir[i][1], os.path.basename(list_dir[i][0]))))
        i += 1
    with zipfile.ZipFile(zip_file, 'w', compression=zipfile.ZIP_DEFLATED) as my_zip:
        for file, path in list_dir:
            if os.path.isfile(file):
                my_zip.write(file, arcname=os.path.join(path, os.path.basename(file)))
    return zip_file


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