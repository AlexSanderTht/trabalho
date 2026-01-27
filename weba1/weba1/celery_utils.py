# Utilitários Celery.
from celery.signals import task_prerun, task_postrun, task_failure
from django_celery_results.models import TaskResult
from django.utils import timezone
import logging

# Módulo python que contempla funções de implementações para o Celery.

# Configura o logger para sair no terminal do Celery
logger = logging.getLogger("celery")

@task_prerun.connect
def task_started_handler(sender=None, task_id=None, task=None, **kwargs):
    from eletrica.models import TbQueueTaskCelery
    try:
        monitor = TbQueueTaskCelery.objects.get(task_id=task_id)
        monitor.status = 'STARTED'
        monitor.started_at = timezone.now()

        if task and hasattr(task, 'queue'):
            monitor.worker_queue = task.queue

        monitor.save()
        logger.info(f"===> [PAINEL] Task {task_id} mudou para STARTED.")

    except TbQueueTaskCelery.DoesNotExist:
        pass
    except Exception as e:
        logger.error(f"===> [PAINEL] Erro ao registrar START: {e}")

@task_postrun.connect
def task_finished_handler(sender=None, task_id=None, task=None, retval=None, state=None, **kwargs):
    from eletrica.models import TbQueueTaskCelery
    try:
        monitor = TbQueueTaskCelery.objects.get(task_id=task_id)
        monitor.status = 'SUCCESS'
        monitor.finished_at = timezone.now()

        # Trunca resultados muito grandes para não estourar o banco
        result_str = str(retval)
        if len(result_str) > 5000:
            result_str = result_str[:5000] + "..."

        monitor.result = result_str
        monitor.save()
        logger.info(f"===> [PAINEL] Task {task_id} mudou para SUCCESS.")

    except TbQueueTaskCelery.DoesNotExist:
        pass
    except Exception as e:
        logger.error(f"===> [PAINEL] Erro ao registrar SUCCESS: {e}")


@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, **kwargs):
    from eletrica.models import TbQueueTaskCelery
    try:
        monitor = TbQueueTaskCelery.objects.get(task_id=task_id)
        monitor.status = 'FAILURE'
        monitor.finished_at = timezone.now()
        monitor.result = str(exception)
        monitor.save()
        logger.warning(f"===> [PAINEL] Task {task_id} mudou para FAILURE.")

    except TbQueueTaskCelery.DoesNotExist:
        pass





def view_update_task_status_dwg(**kwargs):
    """
    Função que cria o registro da task no monitoramento para processamento pesado. (DWG, EXCEL, ETC.)
    Args:
        os_num ⇾ Número da OS. (String)
        area_num ⇾ Número da Área. (String)
        user_id ⇾ ID do usuário que iniciou a task. (Integer)
        name ⇾ Nome do usuário que iniciou a task. (String)
        task_id ⇾ ID da task celery. (UUID)
    Returns:
        Sem retorno.
    """
    try:
        from eletrica.models import TbQueueTaskCelery

        os_str = kwargs['os_num']
        area_str = kwargs['area_num']
        user_id = kwargs['user_id']
        user_name = kwargs['name']
        task = kwargs['task_id']

        name_task = func_take_name_task(task)
        TbQueueTaskCelery.objects.create(task_id=task,
                                         task_name=name_task,
                                         user_id=user_id,
                                         user_name=user_name,
                                         os_num=os_str,
                                         area_num=area_str,
                                         status='PENDING',
                                         worker_queue='files_using_dwg')
    except Exception as e:
        print(e)


def func_take_name_task(task):
    """
    Função que a partir do código da task devolve o nome da mesma.
    Args:
        task ⇾ Objeto da task. (Object)
    Returns:
        name_task ⇾ Nome da task. (String)
    """
    try:
        task_result = TaskResult.objects.get(task_id=task.id)
        name_task = task_result.task_name
        return name_task
    except Exception as e:
        print(e)
        return "DEV-DEBUGGER"