from typing import Any, Dict, Optional, Tuple
import requests
from django.conf import settings
import inspect

Timeout = Tuple[int, int]
time_try_conect = 3
time_to_timeout = 120

def aux_api_materials_list(payload: Dict[str, Any], *,
                           celery_task_name: Optional[str]=None,
                           celery_task_id: Optional[str]=None,
                           timeout: Timeout=(time_try_conect, time_to_timeout)) -> Dict[str, Any]:
    """
    Faz POST para a Minimal API (C#) que processa a extração da lista de materiais do cad + revit e devolve o JSON com
    o diretório do resultado e um status.
    Args:
        payload → Dicionário com os dados necessários para a extração da lista de materiais. (Dict)
    """
    base = settings.CSHARP_API_BASE.rstrip("/")
    path = settings.CSHARP_API_ENDPOINTS["materials_list"]
    url = f"{base}{path}"
    caller_name = f_caller_function_name()

    headers = {"a1Pro-Caller": caller_name}

    if celery_task_name:
        headers["X-Celery-Task"] = celery_task_name
    if celery_task_id:
        headers["X-Celery-Task-Id"] = celery_task_id

    r = requests.post(url, json=payload, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.json()


def f_caller_function_name() -> str:
    """
    Retorna o nome da função que chamou esta função.
    """
    frame = inspect.currentframe()
    try:
        caller = frame.f_back
        return caller.f_code.co_name if caller else "<unknown>"
    finally:
        del frame