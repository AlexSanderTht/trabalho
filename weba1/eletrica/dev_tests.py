import requests
from django.conf import settings
from celery import shared_task
import inspect

# Módulo python que contempla testes de desenvolvimento.

def return_html_dev_tests():
    """
    Função que retorna o template html do ambiente de testes de desenvolvimento.
    Args:
        Não tem.
    Returns:
        template_name → Nome do template html. (String)
    """
    template_name = 'eletrica/dev-tests.html'
    return template_name


@shared_task(name="eletrica.cad_heavy_csharp")
def cad_heavy_csharp(self, name: str, action: str, debug=False):

    headers = {
        "X-Caller": "cad_heavy_csharp",
        "X-Celery-Task": self.name,
        "X-Celery-Task-Id": self.request.id,
    }

    r = requests.post(f"{settings.CSHARP_API_BASE}/cad/heavy",
                      json={"name": name, "action": action},
                      timeout=(3, 600),)
    r.raise_for_status()
    return r.json()