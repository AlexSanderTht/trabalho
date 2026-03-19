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
from django.http import JsonResponse, HttpResponse
import json
from ..models import TbQueueTaskCelery
from ..task_views import view_task_materials_list
import os
import uuid
from django_celery_results.models import TaskResult
from ..utils import export_plan
from a1hub.utils import save_task_user_id
from ..bornes_config import view_update_img_bornes_in_db, view_bor_conf_os, view_update_reguas_bornes_in_db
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


# ----------------------------------------------------------------------------------------------------------------------
# Funcionalidades ambiente configuração de bornes por OS e global.

class BornesConfigUpdateCadBlock(View):
    """
    Endpoint para processamento de arquivos DWG de acessórios dos bornes.
    
    Responsabilidades:
    - Recebe arquivo DWG via FormData do frontend
    - Valida dados de entrada (OS, Area, coordenadas X/Y)
    - Gera caminho de destino estruturado por OS
    - Salva arquivo no servidor com nomenclatura baseada na área
    - Persiste dados na tabela TbCadastroReguaBornesDwg
    - Retorna status da operação (vazio = sucesso)
    """
    http_method_names = ["post"]
    
    def post(self, request):
        """
        Request:
            FileAcessorio → Arquivo DWG enviado pelo usuário (File)
            OS → Número da OS do projeto (String/JSON)
            Area → Nome da área/equipamento (String/JSON)
            X → Coordenada X do acessório (String/JSON)
            Y → Coordenada Y do acessório (String/JSON)
        
        Returns:
            JsonResponse:
                STATUS → String vazia se sucesso, mensagem de erro se falhar
                saved_path → Caminho onde o arquivo foi salvo (String)
                coordinates → Dicionário com coordenadas X e Y (Dict)
                db_record_id → ID do registro salvo no banco (Int)
        """
        try:
            # 1) Extrai dados do FormData enviado pelo frontend
            file_dwg = request.FILES.get('FileAcessorio')
            os_num, area = json.loads(request.POST.get('OS', '""')), json.loads(request.POST.get('Area', '""'))
            x_coord, y_coord, tipo_item = json.loads(request.POST.get('X', '""')), json.loads(request.POST.get('Y', '""')), (request.POST.get('tipo_item') or 'BORNE').strip().upper()
            data, status = view_update_img_bornes_in_db(file_dwg=file_dwg, os_num=os_num, area=area, x_coord=x_coord, y_coord=y_coord, tipo_item=tipo_item)
            return JsonResponse(data, status=status)
            
        except Exception as e:
            # Em caso de erro, retorna mensagem descritiva
            return JsonResponse({'STATUS': f'Erro ao processar arquivo: {str(e)}'
            }, status=500)

class BornesConfigOs(View):

    def get(self, request):
        """
        Request:
            id_fg → Id da função geral, ou seja, do cadastro global da função. (Int)
            form → Formação específica para buscar bornes cadastrados (opcional). (String)
            os_str → Valor dá OS setado no ambiente. (String)
        return:
            dict_info_f → Dicionário com todas as informações necessárias para o cadastro de bornes. (Dict)
        """
        id_fg, form, os_str = request.GET['id_fg'], request.GET.get('formacao', None), request.COOKIES['OS']
        data, status = view_bor_conf_os(id_fg, form, os_str)
        return JsonResponse(data, status=status)

    def post(self, request):
        """
        Request:
            tabela_bornes → Tabela com os dados de cadastro bornes. (Int)
            os_str → Valor dá OS setado no ambiente. (String)
        return:
            Mensagem de sucesso/fracasso.
        """
        try:
            #data em estado cru 

            raw_data = request.POST.get('tabela_bornes')
            # pega os Json
            data_regua_bornes = json.loads(raw_data)
            
            # Chama função de salvar cara
            result_msg, result_icon = view_update_reguas_bornes_in_db(data_regua_bornes)
            
            return JsonResponse({'result_msg': result_msg, 'result_icon': result_icon})
            
        except json.JSONDecodeError as e:
            return JsonResponse({'result_msg': f'Erro ao processar JSON: {str(e)}', 
                                 'result_icon': 'error'
            })
        except Exception as e:
            return JsonResponse({'result_msg': f'Erro inesperado: {str(e)}', 
                                 'result_icon': 'error'
            })

# ----------------------------------------------------------------------------------------------------------------------
class DownloadCargasInDb(View):

   def get(self, request, id_task):
       task_id = id_task
       ObjTaks = TaskResult.objects.get(task_id=task_id)
       if ObjTaks.status == "SUCCESS":
           dir_to_file = str(ObjTaks.result).replace(r'"', '')
           with open(dir_to_file, 'rb') as excel:
               response = HttpResponse(excel.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
               response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(dir_to_file)
               return response
       else:
           return JsonResponse({'result': 'Houve um problema!'})
   def post(self, request, id_task):
       try:
           os_str = request.COOKIES.get('OS', '')
           area_str = request.COOKIES.get('Area', '')
           user_info = request.session.get('user_info', {})
           user_id = user_info.get('id_user')
           raw_user_name = request.META.get('USERNAME', 'Desconhecido')
           user_name = raw_user_name.replace('.', ' ')
           new_task_id = str(uuid.uuid4())

           TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                            task_name="Exportar Plano (DWG)",
                                            user_id=user_id if user_id else 0,
                                            user_name=user_name,
                                            os_num=os_str,
                                            area_num=area_str,
                                            status='PENDING',
                                            worker_queue='files_using_dwg',
                                            type1='HEAVY')

           # task = export_plan.delay(os_str, area_str)
           task = export_plan.apply_async(args=[os_str, area_str],
                                         task_id=new_task_id,
                                         countdown=1,
                                         queue='files_using_dwg')

           save_task_user_id(task)

           return JsonResponse({'id': new_task_id, 'status': 'Task iniciada'})
       except Exception as e:
           print(f"Erro ao iniciar task: {e}")
           return JsonResponse({'error': str(e)}, status=500)