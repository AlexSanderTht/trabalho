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
from .imports_views import *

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

class GenerateDwgPath(View):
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
            import os
            import shutil
            from eletrica.models import TbOsProjeto, TbCadastroReguaBornesDwg
            from eletrica.utils import create_path_to_dwg
            
            # 1) Extrai dados do FormData enviado pelo frontend
            file_dwg = request.FILES.get('FileAcessorio')
            os_num = json.loads(request.POST.get('OS', '""'))
            area = json.loads(request.POST.get('Area', '""'))
            x_coord = json.loads(request.POST.get('X', '""'))
            y_coord = json.loads(request.POST.get('Y', '""'))
            tipo_item = (request.POST.get('tipo_item') or 'BORNE').strip().upper()
            
   
            x_float = float(x_coord) if x_coord else 0.0
            y_float = float(y_coord) if y_coord else 0.0
            

            obj_os_projeto = TbOsProjeto.objects.filter(tb_os_p_num=os_num).first()
          
            
          
            base_directory = f"C:/temp/{tipo_item}"
            saved_path = create_path_to_dwg(base_directory, str(os_num), area,)
            os.makedirs(os.path.dirname(saved_path), exist_ok=True)
            
          
            db_record = TbCadastroReguaBornesDwg.objects.filter(
                tb_cadas_reg_bor_id_os_p=obj_os_projeto,
                tb_cadas_reg_bor_type=tipo_item
            ).first()

            if db_record is None:
                # Verifica se existe registro
                db_record = TbCadastroReguaBornesDwg.objects.create(
                    tb_cadas_reg_bor_id_os_p=obj_os_projeto,
                    tb_cadas_reg_bor_type=tipo_item,
                    tb_cadas_reg_bor_altura=y_float,
                    tb_cadas_reg_bor_comprimento=x_float,
                    tb_cadas_reg_bor_path=saved_path
                )
                created = True
            else:
                # Ja existe registro: atualiza.
                db_record.tb_cadas_reg_bor_altura = y_float
                db_record.tb_cadas_reg_bor_comprimento = x_float
                db_record.tb_cadas_reg_bor_path = saved_path
                db_record.save(update_fields=[
                    'tb_cadas_reg_bor_altura',
                    'tb_cadas_reg_bor_comprimento',
                    'tb_cadas_reg_bor_path'
                ])
                created = False

            
            # 8) Retorna sucesso com informações do salvamento
            return JsonResponse({
                'STATUS': '',
                'tipo_item': tipo_item,
                'saved_path': saved_path,
                'coordinates': {'X': x_float, 'Y': y_float},
                'db_record_id': db_record.tb_cadas_reg_bor_id,
                'action': 'created' if created else 'updated'
            })
            
        except Exception as e:
            # Em caso de erro, retorna mensagem descritiva
            return JsonResponse({
                'STATUS': f'Erro ao processar arquivo: {str(e)}'
            }, status=500)

class BornesConfigGlobal(View):

    def get(self, request):
        ...

    def post(self, request):
        ...

class BornesConfigOs(View):

    def get(self, request):
        """
        Request:
            id_fg → Id da função geral, ou seja, do cadastro global da função. (Int)
            formacao → Formação específica para buscar bornes cadastrados (opcional). (String)
            os_str → Valor dá OS setado no ambiente. (String)
        return:
            dict_info_f → Dicionário com todas as informações necessárias para o cadastro de bornes. (Dict)
        """
        id_fg = request.GET['id_fg']
        formacao = request.GET.get('formacao', None)  # Parâmetro opcional
        os_str = request.COOKIES['OS']
        
        # Se formacao foi passada, busca apenas os bornes dessa formação
        if formacao:
            from eletrica.models import TbFuncaoGeral, TbCadastroReguasOs
            from eletrica.defines import LIST_STRING_UTILIDADE_CABO
            from eletrica.bornes_config import func_compose_code_for_veias
            
            # Verifica primeiro se existem bornes cadastrados para esta função e formação
            obj_fg = TbFuncaoGeral.objects.filter(pk=id_fg).first()
            
            if obj_fg:
                # Verifica se há registros no banco antes de processar
                tem_cadastro = TbCadastroReguasOs.objects.filter(
                    id_fg=obj_fg,
                    tipo_form_categoria__iexact=formacao,
                    utilidade_cabo__in=LIST_STRING_UTILIDADE_CABO
                ).exists()
                
                if tem_cadastro:
                    # Se há cadastro, busca os dados completos
                    from eletrica.bornes_config import func_busca_bornes_cadastrados
                    dict_bornes = func_busca_bornes_cadastrados(id_fg, formacao)
                    return JsonResponse(dict_bornes if dict_bornes else {})
                else:
                    # Se não há cadastro de bornes, mas pode haver material cadastrado
                    # Busca o código do material para esta formação
                    dict_code_cabos = func_compose_code_for_veias(os_str, id_fg)
                    
                    # Mapeia a formação para a chave correspondente no dicionário
                    mapeamento_formacoes = {
                        'unipolar': dict_code_cabos.get('unipolar', {}),
                        'bipolar': dict_code_cabos.get('bipolar', {}),
                        'tripolar': dict_code_cabos.get('tripolar', {}),
                        'tetrapolar': dict_code_cabos.get('tetrapolar', {}),
                        'pentapolar': dict_code_cabos.get('pentapolar', {}),
                        'shield': dict_code_cabos.get('shield', {})
                    }
                    
                    # Pega o código da formação solicitada
                    dados_formacao = mapeamento_formacoes.get(formacao.lower(), {})
                    
                    if dados_formacao and isinstance(dados_formacao, dict):
                        # Extrai o primeiro código (geralmente só há um por formação)
                        codigos = list(dados_formacao.keys())
                        if codigos and codigos[0]:
                            return JsonResponse({'codigo_material': codigos[0]})
                    
                    # Se não houver material, retorna dicionário vazio
                    return JsonResponse({})
            else:
                # Função não encontrada
                return JsonResponse({'error': 'Função não encontrada'}, status=404)
        else:
            # Busca completa (comportamento original)
            dict_info_f = view_search_info_reguas_bornes(os_str, id_fg)
            return JsonResponse(dict_info_f)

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
            
            if not raw_data:
                return JsonResponse({
                    'result_msg': 'Erro: Nenhum dado recebido', 
                    'result_icon': 'error'
                })
            
            # pega os Json
            data_regua_bornes = json.loads(raw_data)
            
            # Chama função de salvar cara
            result_msg, result_icon = view_update_reguas_bornes_in_db(data_regua_bornes)
            
            return JsonResponse({'result_msg': result_msg, 'result_icon': result_icon})
            
        except json.JSONDecodeError as e:
            return JsonResponse({
                'result_msg': f'Erro ao processar JSON: {str(e)}', 
                'result_icon': 'error'
            })
        except Exception as e:
            return JsonResponse({
                'result_msg': f'Erro inesperado: {str(e)}', 
                'result_icon': 'error'
            })

# ----------------------------------------------------------------------------------------------------------------------
