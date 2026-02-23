"""
Módulo de Endpoints da API (APIViews.py)
========================================

Este módulo centraliza as Class-Based Views (CBVs) responsáveis por receber
requisições do front-end (via JS/Fetch) e retornar dados estruturados em JSON,
sem renderizar HTML.

ARQUITETURA ATUAL (Vanilla Django):
-----------------------------------
As views deste módulo herdam nativamente de "django.views.View" e utilizam
"django.http.JsonResponse" para as respostas. Esta abordagem "Vanilla" foi
adotada para priorizar o uso de bibliotecas padrão do Python (POO puro) e
evitar dependências externas na fase inicial de estruturação.

Atenção: Nesta abordagem, o tratamento do corpo da requisição
(ex: "json.loads(request.body)") e a serialização dos dados são manuais.

“ROADMAP” / MELHORIA FUTURA (Django REST Framework):
--------------------------------------------------
Conforme o tráfego de dados do sistema escalar, é recomendada a refatoração
deste módulo para utilizar o Django REST Framework (DRF).

Passos sugeridos para a migração:
1. Alterar a importação base:
   De: "from django.views import View"
   Para: "from rest_framework.views import APIView"
2. Substituir as respostas:
   De: "return JsonResponse(...)"
   Para: "return Response(...)" (do DRF)

Benefícios da futura migração:
- O DRF já entrega o JSON mastigado através do atributo "request.data".
- Serialização automatizada de querysets do banco de dados.
- Facilidade em adicionar decorators/mixins robustos de permissão para APIs.
"""
from django.views import View
from django.http import JsonResponse
import json
import requests

from ..task_views import view_task_materials_list

# ----------------------------------------------------------------------------------------------------------------------
# Classes conectoras para API .NET (C#) - Endpoints que fazem POST para a Minimal API (C#) e devolvem o JSON.

class MaterialsList(View):
    http_method_names = ["post"]

    def post(self, request):
        # 1) Lê JSON do body
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"ok": False, "error": "JSON inválido no body."},
                                status=400)

        # 2) Defaults de DEV (remova quando o front enviar tudo)
        payload.setdefault("dwgPath", r"C:\temp\teste.dwg")
        payload.setdefault("filter", None)

        # 3) Enfileira na fila C# (o processamento pesado acontece no worker)
        try:
            async_result = view_task_materials_list.apply_async(args=[payload],
                                                                countdown=1,
                                                                queue="files_using_dwg_csharp")

            # Importante: NÃO retorne o objeto async_result (não serializa em JSON).
            # Retorne só o task_id.
            data = {"ok": True,
                    "queued": True,
                    "task_id": async_result.id,
                    "task_name": getattr(view_task_materials_list, "name", "view_task_materials_list"),
                    "queue": "files_using_dwg_csharp"}

            return JsonResponse(data, status=202)

        except Exception as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=500)
# ----------------------------------------------------------------------------------------------------------------------