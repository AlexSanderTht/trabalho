import logging
import mimetypes
import os
from datetime import datetime, date
from time import strftime

from django.core.files.storage import FileSystemStorage
from django.core.serializers import serialize
from django.db import transaction
from django.db.models import Max
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from pyexpat.errors import messages
from weba1.utils import login, verify_user
from . import apps
from .models import TbArea, TbUnidadeNegocio, TbAnaliseCausa, TbAcoesCorretivas, TbAcoesImediatas, TbCausaRaiz, TbBo, \
    TbBoAcaoCorretiva, TbBoCaracteristica, TbSolicitacao
from django.http import JsonResponse, FileResponse, HttpResponse, Http404
import json
from .models import TbCaracterizacaoProblema, TbDescRnc, TbRequisitos, TbEvidencias, TbOrigem, TbSubArea, TbRnc, \
    TbPerson
from weba1 import settings
from weba1.password import email_documentacao, password_email_documentacao


class sgqIndex(View):

    @verify_user()
    def get(self, request):
        # Get the current date
        current_date = date.today()

        # Access the year attribute to get the current year
        ano_atual = current_date.year

        # Busca o último tb_rnc_num do ano atual
        ultimo_rnc = TbRnc.objects.filter(tb_rnc_num_ano=ano_atual).order_by('-tb_rnc_num').first()

        if ultimo_rnc:
            # Se encontrou, retorna o número do RNC + 1
            proximo_numero = ultimo_rnc.tb_rnc_num + 1
        else:
            # Se não encontrou, começa com 1
            proximo_numero = 1

        # Verificar se temos um RNC de origem
        rnc_origem_id = request.GET.get('rnc_origem')  # Get the ID from the request

        if rnc_origem_id:
            try:
                rnc_origem_obj = TbRnc.objects.get(tb_rnc_id=rnc_origem_id)
            except TbRnc.DoesNotExist:
                rnc_origem_obj = None
        else:
            rnc_origem_obj = None

        # =================================

        origens = TbOrigem.objects.all()  # ESTA É A AREA GRUPO
        sugestoesOrigem = [(origem.tb_ori_id, origem.tb_ori_nome) for origem in origens]

        colaboradores = TbPerson.objects.filter(tb_per_status=1)
        sugestoesColaboradores = [(colaborador.tb_per_id, colaborador.tb_per_name) for colaborador in colaboradores]

        unids = TbUnidadeNegocio.objects.filter(tb_uni_neg_exibir='sim')
        sugestoesUnidades = [(unid.tb_uni_neg_id, unid.tb_uni_neg_cod) for unid in unids]

        areas_grupo = TbArea.objects.all()
        sugestoes_areas_grupo = {}
        for area_grupo in areas_grupo:
            unidade_negocio_id = area_grupo.tb_area_id_un_neg.pk if area_grupo.tb_area_id_un_neg else None
            if unidade_negocio_id not in sugestoes_areas_grupo:
                sugestoes_areas_grupo[unidade_negocio_id] = []
            sugestoes_areas_grupo[unidade_negocio_id].append(
                (area_grupo.tb_area_id, area_grupo.tb_area_cod)
            )

        areas = TbSubArea.objects.all()
        sugestoes_areas = {}
        for area in areas:
            if area.tb_sub_ar_id_area:
                area_obj = area.tb_sub_ar_id_area
                if area_obj.tb_area_id not in sugestoes_areas:
                    sugestoes_areas[area_obj.tb_area_id] = []
                sugestoes_areas[area_obj.tb_area_id].append(
                    (area.tb_sub_ar_id, area.tb_sub_ar_nome)
                )
            else:
                print(f"O campo tb_sub_ar_id_area está nulo para a subárea com ID {area.tb_sub_ar_id}")

        reqs = TbRequisitos.objects.all()
        sugestoesReq = [(req.tb_req_id, req.tb_req_nome) for req in reqs]

        solicitacao_id = request.GET.get('rnc_origem')
        solicitante_id = request.GET.get('solicitante')
        fato_texto = request.GET.get('fato')
        requisito_id = request.GET.get('requisito')

        # Busca dados da solicitação (se houver parâmetros)
        if solicitacao_id:
            try:
                solicitacao = TbSolicitacao.objects.get(tb_sol_id=solicitacao_id)
                # Define os valores padrão para o formulário
                default_solicitante = solicitante_id
                default_fato = fato_texto
                default_requisito = requisito_id
            except TbSolicitacao.DoesNotExist:
                pass

        return render(request, 'sgq/tela_relatorio_nao_conformidade.html', {
            'sugestoesOrigem': sugestoesOrigem,
            'sugestoesColaboradores': sugestoesColaboradores,
            'sugestoesUnidades': sugestoesUnidades,
            'sugestoes_areas_grupo': json.dumps(sugestoes_areas_grupo),
            'sugestoes_areas': json.dumps(sugestoes_areas),
            'sugestoesReq': sugestoesReq,
            'proximo_numero': proximo_numero,
            'rnc_origem': rnc_origem_obj,
            'default_solicitante': default_solicitante if solicitacao_id else '',
            'default_fato': default_fato if solicitacao_id else '',
            'default_requisito': default_requisito if solicitacao_id else '',
            # Pass the entire object instead of just the ID
        })


def fechar_solicitacao_criar_rnc(request, solicitacao_id):
    try:
        # Atualiza o status da solicitação para FECHADO
        solicitacao = TbSolicitacao.objects.get(tb_sol_id=solicitacao_id)
        solicitacao.tb_sol_status = 'FECHADO'
        solicitacao.save()

        # Redireciona para a criação de RNC com os parâmetros da solicitação
        return redirect(
            f'/app/sgq/index/?rnc_origem={solicitacao_id}&solicitante={solicitacao.tb_sol_solicitante_id_per.tb_per_id}&fato={solicitacao.tb_sol_fato}&requisito={solicitacao.tb_sol_id_req.tb_req_id}')

    except TbSolicitacao.DoesNotExist:
        return redirect('menuSgqSol')


def get_next_rnc_number(request):
    try:
        # Get the maximum existing RNC number
        max_rnc = TbRnc.objects.all().aggregate(Max('tb_rnc_num'))['tb_rnc_num__max']

        if max_rnc is None:
            next_rnc = 1  # Start from 1 if no RNCs exist
        else:
            next_rnc = max_rnc + 1

        return JsonResponse({'status': 'success', 'rnc_number': next_rnc})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


def salvar_requisito(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            novo_requisito = data.get('requisito')

            if novo_requisito:
                TbRequisitos.objects.create(tb_req_nome=novo_requisito)
                return JsonResponse({'status': 'success'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Requisito não fornecido.'}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Dados inválidos.'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


def salvar_rnc(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            # Obtenha os dados
            origem_id = data.get('origem_id')
            sub_area_id = data.get('sub_area_id')
            fato = data.get('fato')
            evidencia_texto = data.get('evidencia_texto')
            evidencia_arq = data.get('evidencia_arq')
            requisito_id = data.get('requisito_id')
            outros_requisito = data.get('outros_requisito')
            solicitante_id = data.get('solicitante_id')
            responsavel_id = data.get('responsavel_id')
            data_criacao = data.get('data_criacao')
            ano_criacao = data.get('ano_criacao')
            rnc_number = data.get('rnc_number')
            rnc_origem_id = data.get('rnc_origem_id')

            # Validação de campos obrigatórios
            if not all([origem_id, sub_area_id, fato, requisito_id, solicitante_id, responsavel_id]):
                return JsonResponse({'status': 'error', 'message': 'Campos obrigatórios não preenchidos'}, status=400)

            # Garantir que valores são inteiros
            try:
                solicitante_id = int(solicitante_id)
                responsavel_id = int(responsavel_id)
                origem_id = int(origem_id)
                sub_area_id = int(sub_area_id)
                requisito_id = int(requisito_id)
            except (ValueError, TypeError):
                return JsonResponse({'status': 'error', 'message': 'Valores inválidos'}, status=400)

            # Buscar objetos do banco de dados
            try:
                origem = TbOrigem.objects.get(pk=origem_id)
                sub_area = TbSubArea.objects.get(pk=sub_area_id)
                solicitante = TbPerson.objects.get(pk=solicitante_id)
                responsavel = TbPerson.objects.get(pk=responsavel_id)
                requisito = TbRequisitos.objects.get(pk=requisito_id)
            except (
                    TbOrigem.DoesNotExist, TbSubArea.DoesNotExist, TbPerson.DoesNotExist,
                    TbRequisitos.DoesNotExist) as e:
                return JsonResponse({'status': 'error', 'message': f'Um dos IDs fornecidos é inválido: {e}'},
                                    status=400)

            # Converter data para objeto datetime
            try:
                data_datetime = datetime.strptime(data_criacao, '%Y/%m/%d').date()
            except ValueError:
                return JsonResponse({'status': 'error', 'message': 'Formato de data inválido'}, status=400)

            # Criar ou atualizar RNC
            rnc, created = TbRnc.objects.update_or_create(
                tb_rnc_num_ano=ano_criacao,
                tb_rnc_num=rnc_number,
                defaults={'tb_rnc_status': 'ABERTO'}
            )

            # Salvar caracterização do problema
            TbCaracterizacaoProblema.objects.create(
                tb_car_pro_id_rnc=rnc,
                tb_car_pro_id_ori=origem,
                tb_car_pro_id_sub_ar=sub_area,
                tb_car_pro_solicitante_id_per=solicitante,
                tb_car_pro_responsavel_id_per=responsavel
            )

            # Salvar outros requisitos se fornecidos
            if requisito_id == 'Outros' and outros_requisito:
                requisito.tb_req_outros = outros_requisito
                requisito.save()

            # Criar diretório para evidências se não existir
            evidencia_dir = 'C:/A1Fer/htdocs/a1ferramentas/weba1/sgq/sgq_evidencias'
            if not os.path.exists(evidencia_dir):
                os.makedirs(evidencia_dir)

            # Salvar evidência
            if evidencia_arq:
                evidencia = TbEvidencias.objects.create(
                    tb_evid_id_rnc_id=rnc,
                    tb_evid_arq=evidencia_arq,
                    tb_evid_text=evidencia_texto
                )
            else:
                evidencia = TbEvidencias.objects.create(
                    tb_evid_id_rnc_id=rnc,
                    tb_evid_text=evidencia_texto
                )

            # Salvar descrição do RNC
            TbDescRnc.objects.create(
                tb_desc_rnc_id_rnc=rnc,
                tb_desc_rnc_id_req=requisito,
                tb_desc_rnc_id_evid=evidencia,
                tb_desc_rnc_fato=fato
            )

            # Relacionar com RNC de origem, se aplicável
            print(f"Received rnc_origem_id: {rnc_origem_id}, type: {type(rnc_origem_id)}")

            if rnc_origem_id:
                # Try to convert to int, handling all possible input types
                try:
                    if rnc_origem_id.lower() not in ("undefined", "null", "none", ""):
                        rnc_origem_id_int = int(rnc_origem_id)
                        rnc_origem = TbRnc.objects.get(pk=rnc_origem_id_int)
                        rnc.tb_rnc_id_rnc_orig = rnc_origem.pk
                        rnc.save()
                        print(f"Successfully associated with origin RNC: {rnc_origem_id_int}")
                except (TbRnc.DoesNotExist, ValueError, TypeError) as e:
                    print(f"Error associating origin RNC: {e}")

            email_enviado = False
            email_erro = None
            try:
                # Obter nomes do solicitante e responsável para o e-mail
                nome_solicitante = solicitante.tb_per_name
                nome_responsavel = responsavel.tb_per_name

                email_responsavel = responsavel.tb_per_id_ldap

                email_enviar = email_responsavel + "@a1.com.br"

                fatoText = "Foi solicitado um novo RNC em nome de " + nome_solicitante + " para o responsável " + nome_responsavel + ". Favor verificar a aba de RNC no A1Ferrmantas. \n Atenciosamente, Grupo A1"

                enviar_email_rnc(rnc.tb_rnc_num, fatoText, fato, nome_solicitante, nome_responsavel, email_enviar)
                print(f"E-mail enviado com sucesso para RNC: {rnc.tb_rnc_num}")
                email_enviado = True
            except ConnectionRefusedError as e:
                print(f"Erro de conexão ao servidor de e-mail: {e}")
                email_erro = "Conexão com o servidor de e-mail recusada. RNC salvo, mas o e-mail não foi enviado."
            except Exception as e:
                print(f"Erro ao enviar e-mail: {e}")
                email_erro = f"Erro ao enviar e-mail: {str(e)}. RNC salvo com sucesso."

            # Resposta com informações sobre o e-mail
            response_data = {'status': 'success', 'message': 'RNC salvo com sucesso'}
            if not email_enviado:
                response_data['email_status'] = 'error'
                response_data['email_message'] = email_erro
            else:
                response_data['email_status'] = 'success'
                response_data['email_message'] = 'E-mail enviado com sucesso'

            return JsonResponse(response_data, status=200)

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Método inválido.'}, status=405)


def enviar_email_rnc(numero_rnc, fatoText, fato, solicitante, responsavel, email_to):
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from email.header import Header
    from django.conf import settings
    import socket
    from time import strftime

    send_email = ('send_email', True)

    # Configurações de e-mail
    print(f'Está enviando email: \n\n"RNC Solicitado ({numero_rnc})" \n\n {fato}')

    message = MIMEMultipart()
    env_email = email_documentacao  # You need to ensure this variable is defined

    # Ensure email_to is a list of valid email addresses
    if isinstance(email_to, str):
        # If it's a string, split by commas and strip whitespace
        recipient_list = [email.strip() for email in email_to.split(',') if '@' in email.strip()]
    elif isinstance(email_to, list):
        # If it's already a list, ensure each item is a valid email
        recipient_list = [email.strip() for email in email_to if '@' in email.strip()]
    else:
        recipient_list = ["plsmartins10@gmail.com"]  # Fallback to default

    if send_email and recipient_list:
        message["To"] = ', '.join(recipient_list)
        emails = recipient_list
    else:
        emails = ["plsmartins10@gmail.com"]

    # Utilize Header para campos com caracteres não-ASCII
    message["From"] = env_email
    message["Subject"] = Header("RNC Solicitado", 'utf-8')
    message['CC'] = env_email
    message['Organization'] = Header('A1 Engenharia', 'utf-8')

    # Codificação correta para caracteres especiais
    message['X-Responsavel'] = Header(responsavel, 'utf-8')
    message['X-Solicitante'] = Header(solicitante, 'utf-8')

    message['Date'] = strftime("%a, %d %b %Y %H:%M:%S %z")

    resume = "Fato:"

    # Especifique explicitamente a codificação UTF-8 para o corpo do e-mail
    html_part = MIMEText(fatoText.encode('utf-8'), "html", "utf-8")
    html_fato = MIMEText(resume.encode('utf-8'), "html", "utf-8")
    html = MIMEText(fato.encode('utf-8'), "html", "utf-8")
    message.attach(html_part)
    message.attach(html_fato)
    message.attach(html)

    try:
        s = smtplib.SMTP('smtp.office365.com', 587)
        s.ehlo()
        s.starttls()
        s.ehlo()
        s.login(email_documentacao, password_email_documentacao)

        try:
            if isinstance(emails, list):
                # When sending to multiple recipients
                s.sendmail(env_email, emails, message.as_string())
            else:
                # This branch should generally not be reached with the fixes above
                s.sendmail(env_email, emails, message.as_string())
            print("E-mail enviado com sucesso!")
            s.close()
            return True
        except smtplib.SMTPRecipientsRefused as e:
            print(f"Destinatários recusados: {e}")
            s.close()
            return False
        except Exception as e:
            print(f"Erro ao enviar e-mail: {e}")
            s.close()
            return False
    except Exception as e:
        print(f"Erro na conexão SMTP: {e}")
        return False


def obter_id(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            model_name = data.get('model')
            campo_nome = data.get('campo_nome')
            nome = data.get('nome')

            model = apps.get_model('sgq', model_name)
            objeto = model.objects.get(**{campo_nome: nome})
            return JsonResponse({'status': 'success', 'id': objeto.pk})

        except model.DoesNotExist:
            return JsonResponse(
                {'status': 'error', 'message': f'Objeto {model_name} com {campo_nome}={nome} não encontrado.'},
                status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'error', 'message': 'Método inválido.'}, status=405)


# PAGINA MENU SOLICITANTE

class menuSol(View):
    @verify_user()
    def get(self, request):
        status = request.GET.get('status', 'TODOS')
        report_type = request.GET.get('report_type', 'RNC')  # Padrão é RNC
        person = request.session['user_info']['name']

        lista_relatorios = []

        if report_type == 'RNC':
            # Busca dados de caracterização de problemas para RNCs, com relação aos responsáveis e solicitantes
            caracterizacao_data = TbCaracterizacaoProblema.objects.all()

            for caracterizacao in caracterizacao_data:
                try:
                    rnc = TbRnc.objects.filter(tb_rnc_id=caracterizacao.tb_car_pro_id_rnc.tb_rnc_id).first()
                    solicitante = TbPerson.objects.filter(pk=caracterizacao.tb_car_pro_solicitante_id_per.pk).first()
                    responsavel = TbPerson.objects.filter(pk=caracterizacao.tb_car_pro_responsavel_id_per.pk).first()

                    status_class = "yellow" if rnc.tb_rnc_status == 'ABERTO' else "green" if rnc.tb_rnc_status == 'FECHADO' else "orange" if rnc.tb_rnc_status == 'PENDENTE' else "default"

                    if status != 'TODOS' and rnc.tb_rnc_status != status:
                        continue

                    lista_relatorios.append({
                        'rnc_num': rnc.tb_rnc_num,
                        'rnc_ano': rnc.tb_rnc_num_ano,
                        'responsavel': responsavel.tb_per_name,
                        'solicitante': solicitante.tb_per_name,
                        'status': rnc.tb_rnc_status,
                        'status_class': status_class
                    })

                except Exception as e:
                    print(f"Erro ao processar RNC: {e}")
        else:  # report_type == 'BO'
            # Busca dados de BO
            bo_caracteristicas = TbBoCaracteristica.objects.all()

            for bo_caracteristica in bo_caracteristicas:
                try:
                    bo = TbBo.objects.filter(tb_bo_id=bo_caracteristica.tb_bo_car_id_bo.tb_bo_id).first()
                    solicitante = TbPerson.objects.filter(pk=bo_caracteristica.tb_bo_car_solicitante_id_per.pk).first()
                    responsavel = TbPerson.objects.filter(pk=bo_caracteristica.tb_bo_car_responsavel_id_per.pk).first()

                    # Como BO não possui status como RNC, podemos definir um status padrão ou
                    # criar uma lógica para determinar o status com base em outros campos
                    # Por exemplo, podemos considerar todos como "ABERTO" por padrão
                    bo_status = 'ABERTO'
                    status_class = "yellow"  # Cor padrão para BOs

                    if status != 'TODOS' and bo_status != status:
                        continue

                    lista_relatorios.append({
                        'bo_num': bo.tb_bo_num,
                        'bo_ano': bo.tb_bo_num_ano,
                        'responsavel': responsavel.tb_per_name,
                        'solicitante': solicitante.tb_per_name,
                        'status': bo_status,
                        'status_class': status_class,

                    })

                except Exception as e:
                    print(f"Erro ao processar BO: {e}")

        current_user = TbPerson.objects.filter(tb_per_name=person).first()

        solicitacoes = []
        solicitacoes_count = 0

        if current_user:
            solicitacoes = TbSolicitacao.objects.filter(
                tb_sol_responsavel_id_per=current_user
            ).select_related('tb_sol_solicitante_id_per', 'tb_sol_responsavel_id_per', 'tb_sol_id_req')

            solicitacoes_count = solicitacoes.count()
        solicitacoes_abertas_count = solicitacoes.filter(tb_sol_status='ABERTO').count()

        return render(request, 'sgq/menuSgqSol.html', {
            'lista_relatorios': lista_relatorios,
            'person': person,
            'status': status,
            'report_type': report_type,
            'solicitacoes': solicitacoes,
            'solicitacoes_count': solicitacoes_count,
            'solicitacoes_abertas_count': solicitacoes_abertas_count
        })


class ResponderSolicitacao(View):
    @verify_user()
    def get(self, request, solicitacao_id):
        try:
            solicitacao = TbSolicitacao.objects.select_related(
                'tb_sol_solicitante_id_per',
                'tb_sol_responsavel_id_per',
                'tb_sol_id_req'
            ).get(tb_sol_id=solicitacao_id)

            return render(request, 'sgq/responder_solicitacao.html', {
                'solicitacao': solicitacao,
                'person': request.session['user_info']['name']
            })
        except TbSolicitacao.DoesNotExist:
            print(request, "Solicitação não encontrada.")
            return redirect('menuSgqSol')

    @verify_user()
    def post(self, request, solicitacao_id):
        try:
            acao = request.POST.get('acao')

            # Buscar a solicitação
            solicitacao = TbSolicitacao.objects.get(tb_sol_id=solicitacao_id)

            if acao == 'fechar':
                # Fechar a solicitação
                solicitacao.tb_sol_status = 'FECHADO'
                solicitacao.save()
                mensagem = "Solicitação fechada com sucesso!"
            elif acao == 'negar':
                # Negar a solicitação
                solicitacao.tb_sol_status = 'NEGADO'
                solicitacao.save()
                mensagem = "Solicitação negada com sucesso!"
            else:
                return JsonResponse({'status': 'error', 'message': 'Ação inválida'}, status=400)

            # Verificar se é uma requisição AJAX
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'success', 'message': mensagem})
            else:
                # Redirecionamento normal para requisições não-AJAX
                print(request, mensagem)
                return redirect('menuSgqSol')

        except TbSolicitacao.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Solicitação não encontrada'}, status=404)
            else:
                print(request, "Solicitação não encontrada.")
                return redirect('menuSgqSol')
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            else:
                print(request, f"Erro ao processar solicitação: {str(e)}")
                return redirect('responder_solicitacao', solicitacao_id=solicitacao_id)


class BoVisualizarView(View):
    @verify_user()
    def get(self, request, bo_num):
        # Buscar o BO pelo número
        bo = TbBo.objects.get(tb_bo_num=bo_num)

        # Buscar a característica do BO
        bo_caracteristica = TbBoCaracteristica.objects.filter(tb_bo_car_id_bo=bo.tb_bo_id).first()

        # Buscar solicitante e responsável
        solicitante = TbPerson.objects.get(pk=bo_caracteristica.tb_bo_car_solicitante_id_per.pk)
        responsavel = TbPerson.objects.get(pk=bo_caracteristica.tb_bo_car_responsavel_id_per.pk)

        # Buscar SubArea e Origem (você precisará adicionar a relação ao modelo)
        subarea = TbSubArea.objects.get(pk=bo_caracteristica.tb_bo_car_id_sub_ar)
        origem = TbOrigem.objects.get(pk=bo_caracteristica.tb_bo_car_ori_id)

        # Buscar ações corretivas do BO
        acoes_corretivas = TbBoAcaoCorretiva.objects.filter(tb_bo_ac_co_id_bo=bo.tb_bo_id)

        print(acoes_corretivas)

        context = {
            'bo': bo,
            'caracteristica': bo_caracteristica,
            'solicitante': solicitante,
            'responsavel': responsavel,
            'subarea': subarea,
            'origem': origem,
            'acoes_corretivas': acoes_corretivas
        }

        return render(request, 'sgq/bo_visualizar.html', context)


class finalizar_rnc(View):
    def get(self, request, rnc_num, *args, **kwargs):
        rnc = get_object_or_404(TbRnc, tb_rnc_num=rnc_num)
        caracterizacao = get_object_or_404(TbCaracterizacaoProblema, tb_car_pro_id_rnc=rnc)
        causas_raiz = TbCausaRaiz.objects.filter(tb_cau_ra_iden_id_rnc_id=rnc).first()

        return render(request, 'sgq/finalizar_rnc.html', {
            'rnc': rnc,
            'caracterizacao': caracterizacao,
            'causas_raiz': causas_raiz
        })

    def post(self, request, rnc_num, *args, **kwargs):
        rnc = get_object_or_404(TbRnc, tb_rnc_num=rnc_num)
        action = request.POST.get('action')

        if action == 'finalizar':
            # Atualizar o status para FECHADO e salvar a data de encerramento
            rnc.tb_rnc_status = 'FECHADO'
            rnc.tb_rnc_data_encerramento = datetime.now()
            rnc.save()
            return redirect('/app/sgq/index/menu-solicitante/')

        elif action == 'criar_novo':
            # Atualizar o status para FECHADO e salvar a data de encerramento
            rnc.tb_rnc_status = 'FECHADO'
            rnc.tb_rnc_data_encerramento = datetime.now()
            rnc.save()
            return redirect(f'/app/sgq/index/?rnc_origem={rnc.tb_rnc_id}')

        elif action == 'negar':
            # Atualizar o status para NEGADO e salvar a data de encerramento
            rnc.tb_rnc_status = 'NEGADO'
            rnc.tb_rnc_data_encerramento = datetime.now()
            rnc.save()
            return redirect('/app/sgq/index/menu-solicitante/')

        return self.get(request, rnc_num)


class menuRel(View):
    @verify_user()
    def get(self, request):
        status = request.GET.get('status', 'TODOS')
        person = request.session['user_info']['name']

        # Busca dados de caracterização de problemas, filtrando por responsável
        caracterizacao_data = TbCaracterizacaoProblema.objects.filter(
            tb_car_pro_responsavel_id_per__tb_per_name=person  # Filtra pelo nome do responsável
        )

        lista_relatorios = []
        for caracterizacao in caracterizacao_data:
            try:
                rnc = TbRnc.objects.filter(tb_rnc_id=caracterizacao.tb_car_pro_id_rnc.tb_rnc_id).first()
                solicitante = TbPerson.objects.filter(pk=caracterizacao.tb_car_pro_solicitante_id_per.pk).first()
                responsavel = TbPerson.objects.filter(pk=caracterizacao.tb_car_pro_responsavel_id_per.pk).first()

                status_class = "yellow" if rnc.tb_rnc_status == 'ABERTO' \
                    else "green" if rnc.tb_rnc_status == 'FECHADO' \
                    else "orange" if rnc.tb_rnc_status == 'PENDENTE' \
                    else "default"

                if status != 'TODOS' and rnc.tb_rnc_status != status:
                    continue

                lista_relatorios.append({
                    'rnc_num': rnc.tb_rnc_num,
                    'rnc_ano': rnc.tb_rnc_num_ano,
                    'responsavel': responsavel.tb_per_name,
                    'solicitante': solicitante.tb_per_name,
                    'status': rnc.tb_rnc_status,
                    'status_class': status_class
                })

            except Exception as e:
                print(f"Erro: {e}")

        # Obter lista de pessoas e requisitos para o formulário de solicitação
        pessoas = TbPerson.objects.all().order_by('tb_per_name')
        requisitos = TbRequisitos.objects.all().order_by('tb_req_nome')

        return render(request, 'sgq/menuSgqRel.html', {
            'lista_relatorios': lista_relatorios,
            'person': person,
            'status': status,
            'pessoas': pessoas,
            'requisitos': requisitos
        })


class CriarSolicitacao(View):
    @verify_user()
    def post(self, request):
        try:
            solicitante_id = request.POST.get('solicitante')
            responsavel_id = request.POST.get('responsavel')
            fato = request.POST.get('fato')

            requisito_id = request.POST.get('requisito')
            outros_requisito = request.POST.get('outrosRequisito', None)

            # Se for "Outro", cria um novo requisito
            if requisito_id == 'Outro' and outros_requisito:
                novo_requisito = TbRequisitos(
                    tb_req_nome=outros_requisito,
                    tb_req_outros=outros_requisito
                )
                novo_requisito.save()
                requisito_id = novo_requisito.tb_req_id

            # Validação
            if not requisito_id or (requisito_id == 'Outro' and not outros_requisito):
                messages.error(request, "Preencha o requisito ou especifique 'Outro'.")
                return redirect('menuSgqRel')

            # Verificar se todos os campos necessários foram fornecidos
            if not all([solicitante_id, responsavel_id, fato, requisito_id]):
                messages.error(request, "Todos os campos são obrigatórios.")
                return redirect('menuSgqRel')

            # Criar a solicitação com status ABERTO por padrão
            solicitacao = TbSolicitacao(
                tb_sol_solicitante_id_per_id=solicitante_id,
                tb_sol_responsavel_id_per_id=responsavel_id,
                tb_sol_fato=fato,
                tb_sol_id_req_id=requisito_id,
                tb_sol_status='ABERTO'  # Define explicitamente o status como ABERTO
            )
            solicitacao.save()

            print(request, "Solicitação criada com sucesso!")
        except Exception as e:
            print(request, f"Erro ao criar solicitação: {str(e)}")

        return redirect('menuSgqRel')


class relatorio_aberto(View):

    @verify_user()
    def get(self, request, rnc_num):
        # Buscar o RNC com o id passado como parâmetro
        try:
            rnc = TbRnc.objects.get(tb_rnc_num=rnc_num)  # Use get() for single object retrieval
        except TbRnc.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'RNC não encontrado'})

        try:
            caracterizacao = TbCaracterizacaoProblema.objects.select_related(
                'tb_car_pro_id_ori',
                'tb_car_pro_solicitante_id_per',
                'tb_car_pro_responsavel_id_per',
                'tb_car_pro_id_sub_ar__tb_sub_ar_id_area__tb_area_id_un_neg',
                'tb_car_pro_id_sub_ar'
            ).get(tb_car_pro_id_rnc=rnc)  # Use get() here too
        except TbCaracterizacaoProblema.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'Caracterização do problema não encontrada'})

        origem = caracterizacao.tb_car_pro_id_ori
        solicitante = caracterizacao.tb_car_pro_solicitante_id_per
        responsavel = caracterizacao.tb_car_pro_responsavel_id_per
        unidade_negocio = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area.tb_area_id_un_neg
        area = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area
        sub_area = caracterizacao.tb_car_pro_id_sub_ar

        desc_rncs = TbDescRnc.objects.filter(tb_desc_rnc_id_rnc=rnc)  # Get all related DescRnc objects

        requisitos_list = []
        evid_text_list = []
        evid_arq_list = []
        fato = "Nenhum fato encontrado"  # Default value

        if desc_rncs.exists():
            fato = desc_rncs.first().tb_desc_rnc_fato  # Get the fato from the first related object

            for desc_rnc in desc_rncs:  # Iterate through all related DescRnc objects
                if desc_rnc.tb_desc_rnc_id_req:
                    requisito = desc_rnc.tb_desc_rnc_id_req
                    requisitos_list.append(requisito.tb_req_nome)  # Access tb_req_nome directly

                if desc_rnc.tb_desc_rnc_id_evid:
                    evidencia = desc_rnc.tb_desc_rnc_id_evid
                    evid_text_list.append(evidencia.tb_evid_text)  # Access tb_evid_text directly
                    evid_arq_list.append(evidencia.tb_evid_arq)  # Access tb_evid_arq directly

        context = {
            'rnc': rnc,
            'origem_nome': origem.tb_ori_nome if origem else 'N/A',
            'solicitante_nome': solicitante.tb_per_name if solicitante else 'N/A',
            'responsavel_nome': responsavel.tb_per_name if responsavel else 'N/A',
            'unidade_negocio_cod': unidade_negocio.tb_uni_neg_cod if unidade_negocio else 'N/A',
            'area_cod': area.tb_area_cod if area else 'N/A',
            'sub_area_nome': sub_area.tb_sub_ar_nome if sub_area else 'N/A',
            'requisitos': requisitos_list,
            'evid_text': evid_text_list,
            'evid_arq': evid_arq_list,
            'fato': fato
        }

        return render(request, 'sgq/relatorio_aberto.html', context)


class relatorio_responsavel(View):

    @verify_user()
    def get(self, request, rnc_num):
        # Buscar o RNC com o id passado como parâmetro
        try:
            rnc = TbRnc.objects.get(tb_rnc_num=rnc_num)
        except TbRnc.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'RNC não encontrado'})

        try:
            caracterizacao = TbCaracterizacaoProblema.objects.select_related(
                'tb_car_pro_id_ori',
                'tb_car_pro_solicitante_id_per',
                'tb_car_pro_responsavel_id_per',
                'tb_car_pro_id_sub_ar__tb_sub_ar_id_area__tb_area_id_un_neg',
                'tb_car_pro_id_sub_ar'
            ).get(tb_car_pro_id_rnc=rnc)  # Use get() here too
        except TbCaracterizacaoProblema.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'Caracterização do problema não encontrada'})

        origem = caracterizacao.tb_car_pro_id_ori
        solicitante = caracterizacao.tb_car_pro_solicitante_id_per
        responsavel = caracterizacao.tb_car_pro_responsavel_id_per
        unidade_negocio = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area.tb_area_id_un_neg
        area = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area
        sub_area = caracterizacao.tb_car_pro_id_sub_ar

        colaboradores = TbPerson.objects.filter(tb_per_status=1)
        sugestoesColaboradores = [(colaborador.tb_per_id, colaborador.tb_per_name) for colaborador in colaboradores]

        desc_rncs = TbDescRnc.objects.filter(tb_desc_rnc_id_rnc=rnc)  # Get all related DescRnc objects

        requisitos_list = []
        evid_text_list = []
        evid_arq_list = []
        fato = "Nenhum fato encontrado"  # Default value

        if desc_rncs.exists():
            fato = desc_rncs.first().tb_desc_rnc_fato  # Get the fato from the first related object

            for desc_rnc in desc_rncs:  # Iterate through all related DescRnc objects
                if desc_rnc.tb_desc_rnc_id_req:
                    requisito = desc_rnc.tb_desc_rnc_id_req
                    requisitos_list.append(requisito.tb_req_nome)  # Access tb_req_nome directly

                if desc_rnc.tb_desc_rnc_id_evid:
                    evidencia = desc_rnc.tb_desc_rnc_id_evid
                    evid_text_list.append(evidencia.tb_evid_text)  # Access tb_evid_text directly
                    evid_arq_list.append(evidencia.tb_evid_arq)  # Access tb_evid_arq directly

        rnc_json = serialize('json', [rnc])
        rnc_data = json.loads(rnc_json)[0]['fields']
        rnc_data['id'] = rnc.pk
        print(rnc.pk)  # Adiciona o ID manualmente (pk)
        print(rnc_data)
        print(rnc_data['id'])
        rnc_id = rnc.pk

        context = {
            'rnc_id': rnc_id,
            'rnc_json': json.dumps(rnc_data),
            'rnc': rnc,
            'origem_nome': origem.tb_ori_nome if origem else 'N/A',
            'solicitante_nome': solicitante.tb_per_name if solicitante else 'N/A',
            'responsavel_nome': responsavel.tb_per_name if responsavel else 'N/A',
            'unidade_negocio_cod': unidade_negocio.tb_uni_neg_cod if unidade_negocio else 'N/A',
            'area_cod': area.tb_area_cod if area else 'N/A',
            'sub_area_nome': sub_area.tb_sub_ar_nome if sub_area else 'N/A',
            'requisitos': requisitos_list,
            'evid_text': evid_text_list,
            'evid_arq': evid_arq_list,
            'fato': fato,
            'sugestoesColaboradores': sugestoesColaboradores
        }

        return render(request, 'sgq/relatorio_responsavel.html', context)


def responder_relatorio(request, rnc_num, rnc_id):
    print("Recebendo requisição para salvar relatório...")
    if request.method == "POST":
        try:
            rnc = TbRnc.objects.get(tb_rnc_id=rnc_id)
            rnc_num = TbRnc.objects.get(tb_rnc_num=rnc_num)
            data = json.loads(request.body.decode('utf-8'))
            print("Dados recebidos: ", data)
        except TbRnc.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'RNC not found'}, status=404)

        try:
            data = json.loads(request.body)
            analise_causa_data = data.get('analise_causa', [])
            acoes_corretivas_data = data.get('acoes_corretivas', {})
            acoes_imediatas_data = data.get('acoes_imediatas', {})

            caracterizacao = TbCaracterizacaoProblema.objects.select_related(
                'tb_car_pro_id_ori',
                'tb_car_pro_solicitante_id_per',
                'tb_car_pro_responsavel_id_per',
                'tb_car_pro_id_sub_ar__tb_sub_ar_id_area__tb_area_id_un_neg',
                'tb_car_pro_id_sub_ar'
            ).get(tb_car_pro_id_rnc=rnc)

            responsavel_id = caracterizacao.tb_car_pro_responsavel_id_per

            # 1. Salvar Análise de Causa
            last_resposta = data.get('fato')  # O fato é a primeira "resposta"
            for i, item in enumerate(analise_causa_data):
                pergunta = item['pergunta']
                resposta = item['resposta']

                # Salvar cada pergunta e resposta na tabela TbAnaliseCausa
                TbAnaliseCausa.objects.create(
                    tb_an_ca_id_rnc=rnc,
                    tb_an_ca_id_per_id=responsavel_id.pk,  # Responsável pela análise
                    tb_an_ca_pergunta=pergunta,
                    tb_an_ca_resposta=resposta,
                )

                # A resposta da última pergunta será a Causa Raiz Identificada
                last_resposta = resposta

            TbCausaRaiz.objects.create(
                tb_cau_ra_iden_id_rnc_id=rnc,
                tb_cau_ra_iden_text=last_resposta
            )

            # 2. Salvar Ações Corretivas
            # Criar instâncias de Ações Corretivas e Imediatas
            tbCorretiva = TbAcoesCorretivas(
                tb_ac_co_id_rnc=rnc,
                tb_ac_co_acao=acoes_corretivas_data['acao'],
                tb_ac_co_responsavel_id_per_id=acoes_corretivas_data['responsavel_id'],
                tb_ac_co_prazo=acoes_corretivas_data['prazo']
            )

            tbImediata = TbAcoesImediatas(
                tb_ac_im_id_rnc=rnc,
                tb_ac_im_acao=acoes_imediatas_data['acao'],
                tb_ac_im_responsavel_id_per_id=acoes_imediatas_data['responsavel_id'],
                tb_ac_im_prazo=acoes_imediatas_data['prazo']
            )

            # Recuperar nomes dos arquivos
            evidencia_arq = data.get('evidencia_arq')
            evidencia_arqB = data.get('evidencia_arqB')

            # Adicionar nome dos arquivos se existirem
            BASE_DIR = 'C:/A1Fer/htdocs/sgq_documentos/'

            # Ao salvar as ações
            if (evidencia_arq):
                tbImediata.tb_ac_im_evidencia_path = os.path.join(BASE_DIR, evidencia_arq)

            if (evidencia_arqB):
                tbCorretiva.tb_ac_co_evidencia_path = os.path.join(BASE_DIR, evidencia_arqB)

            try:
                # Salvar as ações em uma transação para garantir consistência
                with transaction.atomic():
                    tbImediata.save()
                    tbCorretiva.save()
            except Exception as e:
                # Tratamento de erro detalhado
                logger.error(f"Erro ao salvar ações: {str(e)}")
                raise

            rnc.tb_rnc_status = 'PENDENTE'
            rnc.save()

            return JsonResponse({'status': 'success', 'message': 'Relatório salvo com sucesso'})

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON data'}, status=400)
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


class relatorio_pendente(View):

    @verify_user()
    def get(self, request, rnc_num):
        # Buscar o RNC com o id passado como parâmetro
        try:
            rnc = TbRnc.objects.get(tb_rnc_num=rnc_num)
        except TbRnc.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'RNC não encontrado'})

        try:
            caracterizacao = TbCaracterizacaoProblema.objects.select_related(
                'tb_car_pro_id_ori',
                'tb_car_pro_solicitante_id_per',
                'tb_car_pro_responsavel_id_per',
                'tb_car_pro_id_sub_ar__tb_sub_ar_id_area__tb_area_id_un_neg',
                'tb_car_pro_id_sub_ar'
            ).get(tb_car_pro_id_rnc=rnc)
        except TbCaracterizacaoProblema.DoesNotExist:
            return render(request, 'sgq/erro.html', {'mensagem': 'Caracterização do problema não encontrada'})

        origem = caracterizacao.tb_car_pro_id_ori
        solicitante = caracterizacao.tb_car_pro_solicitante_id_per
        responsavel = caracterizacao.tb_car_pro_responsavel_id_per
        unidade_negocio = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area.tb_area_id_un_neg
        area = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area
        sub_area = caracterizacao.tb_car_pro_id_sub_ar

        colaboradores = TbPerson.objects.filter(tb_per_status=1)
        sugestoesColaboradores = [(colaborador.tb_per_id, colaborador.tb_per_name) for colaborador in colaboradores]

        desc_rncs = TbDescRnc.objects.filter(tb_desc_rnc_id_rnc=rnc)
        requisitos_list = []
        evid_text_list = []
        evid_arq_list = []
        fato = "Nenhum fato encontrado"

        if desc_rncs.exists():
            fato = desc_rncs.first().tb_desc_rnc_fato
            for desc_rnc in desc_rncs:
                if desc_rnc.tb_desc_rnc_id_req:
                    requisitos_list.append(desc_rnc.tb_desc_rnc_id_req.tb_req_nome)
                if desc_rnc.tb_desc_rnc_id_evid:
                    evid_text_list.append(desc_rnc.tb_desc_rnc_id_evid.tb_evid_text)
                    evid_arq_list.append(desc_rnc.tb_desc_rnc_id_evid.tb_evid_arq)

        acoes_imediatas = TbAcoesImediatas.objects.filter(tb_ac_im_id_rnc=rnc).select_related(
            'tb_ac_im_responsavel_id_per')
        acoes_corretivas = TbAcoesCorretivas.objects.filter(tb_ac_co_id_rnc=rnc).select_related(
            'tb_ac_co_responsavel_id_per')
        causas_raiz = TbCausaRaiz.objects.filter(tb_cau_ra_iden_id_rnc_id=rnc)
        analises_causa = TbAnaliseCausa.objects.filter(tb_an_ca_id_rnc=rnc).select_related('tb_an_ca_id_per')

        acoes_imediatas_list = [
            {
                'acao': acao.tb_ac_im_acao,
                'responsavel': acao.tb_ac_im_responsavel_id_per.tb_per_name,
                'prazo': acao.tb_ac_im_prazo
            } for acao in acoes_imediatas
        ]

        acoes_corretivas_list = [
            {
                'acao': acao.tb_ac_co_acao,
                'responsavel': acao.tb_ac_co_responsavel_id_per.tb_per_name,
                'prazo': acao.tb_ac_co_prazo
            } for acao in acoes_corretivas
        ]

        causas_raiz_list = [
            causa.tb_cau_ra_iden_text for causa in causas_raiz
        ]

        analises_causa_list = [
            {
                'pergunta': analise.tb_an_ca_pergunta,
                'resposta': analise.tb_an_ca_resposta
            } for analise in analises_causa
        ]

        context = {
            'rnc_id': rnc.pk,
            'rnc': rnc,
            'origem_nome': origem.tb_ori_nome if origem else 'N/A',
            'solicitante_nome': solicitante.tb_per_name if solicitante else 'N/A',
            'responsavel_nome': responsavel.tb_per_name if responsavel else 'N/A',
            'unidade_negocio_cod': unidade_negocio.tb_uni_neg_cod if unidade_negocio else 'N/A',
            'area_cod': area.tb_area_cod if area else 'N/A',
            'sub_area_nome': sub_area.tb_sub_ar_nome if sub_area else 'N/A',
            'requisitos': requisitos_list,
            'evid_text': evid_text_list,
            'evid_arq': evid_arq_list,
            'fato': fato,
            'sugestoesColaboradores': sugestoesColaboradores,
            'acoes_imediatas': acoes_imediatas_list,
            'acoes_corretivas': acoes_corretivas_list,
            'causas_raiz': causas_raiz_list,
            'analises_causa': analises_causa_list,
        }

        return render(request, 'sgq/relatorio_pendente.html', context)


logger = logging.getLogger(__name__)


def allowed_file(filename):
    # Define allowed extensions
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'xlsx', 'xls'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def upload_evidencia(request):
    if request.method == 'POST' and request.FILES:
        try:
            files = request.FILES.getlist('files')  # Nome do campo

            for file in files:
                # Salvar arquivo
                fs = FileSystemStorage(location='C:/A1Fer/htdocs/sgq_documentos/')
                fs.save(file.name, file)

            return JsonResponse({'status': 'success', 'message': f'{len(files)} arquivo(s) salvos'})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Requisição inválida'}, status=400)


class sgqBo(View):

    @verify_user()
    def get(self, request):

        current_date = date.today()

        # Access the year attribute to get the current year
        ano_atual = current_date.year

        # Busca o último tb_rnc_num do ano atual
        ultimo_bo = TbBo.objects.filter(tb_bo_num_ano=ano_atual).order_by('-tb_bo_data_criacao').first()

        if ultimo_bo:
            # Se encontrou, retorna o número do RNC + 1
            proximo_numero = ultimo_bo.tb_bo_num + 1
        else:
            # Se não encontrou, começa com 1
            proximo_numero = 1

        # =================================

        origens = TbOrigem.objects.all()  # ESTA É A AREA GRUPO
        sugestoesOrigem = [(origem.tb_ori_id, origem.tb_ori_nome) for origem in origens]

        colaboradores = TbPerson.objects.filter(tb_per_status=1)
        sugestoesColaboradores = [(colaborador.tb_per_id, colaborador.tb_per_name) for colaborador in colaboradores]

        unids = TbUnidadeNegocio.objects.filter(tb_uni_neg_exibir='sim')
        sugestoesUnidades = [(unid.tb_uni_neg_id, unid.tb_uni_neg_cod) for unid in unids]

        areas_grupo = TbArea.objects.all()
        sugestoes_areas_grupo = {}
        for area_grupo in areas_grupo:
            unidade_negocio_id = area_grupo.tb_area_id_un_neg.pk if area_grupo.tb_area_id_un_neg else None
            if unidade_negocio_id not in sugestoes_areas_grupo:
                sugestoes_areas_grupo[unidade_negocio_id] = []
            sugestoes_areas_grupo[unidade_negocio_id].append(
                (area_grupo.tb_area_id, area_grupo.tb_area_cod)
            )

        areas = TbSubArea.objects.all()
        sugestoes_areas = {}
        for area in areas:
            if area.tb_sub_ar_id_area:
                area_obj = area.tb_sub_ar_id_area
                if area_obj.tb_area_id not in sugestoes_areas:
                    sugestoes_areas[area_obj.tb_area_id] = []
                sugestoes_areas[area_obj.tb_area_id].append(
                    (area.tb_sub_ar_id, area.tb_sub_ar_nome)
                )
            else:
                print(f"O campo tb_sub_ar_id_area está nulo para a subárea com ID {area.tb_sub_ar_id}")

        reqs = TbRequisitos.objects.all()
        sugestoesReq = [(req.tb_req_id, req.tb_req_nome) for req in reqs]

        sugestoesOrigem.sort(key=lambda x: x[1])
        sugestoesColaboradores.sort(key=lambda x: x[1])
        sugestoesUnidades.sort(key=lambda x: x[1])
        sugestoesReq.sort(key=lambda x: x[1])

        return render(request, 'sgq/tela_relatorio_bo.html', {
            'sugestoesOrigem': sugestoesOrigem,
            'sugestoesColaboradores': sugestoesColaboradores,
            'sugestoesUnidades': sugestoesUnidades,
            'sugestoes_areas_grupo': json.dumps(sugestoes_areas_grupo),  # JSON!
            'sugestoes_areas': json.dumps(sugestoes_areas),  # JSON!
            'sugestoesReq': sugestoesReq,
            'proximo_numero': proximo_numero
        })


def salvar_bo(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            # Dados do BO
            origem_id = data.get('origem_id')
            sub_area_id = data.get('sub_area_id')
            fato = data.get('fato')
            evidencia_texto = data.get('evidencia_texto')
            evidencia_arq = data.get('evidencia_arq')
            solicitante_id = data.get('solicitante_id')
            responsavel_id = data.get('responsavel_id')
            responsavelAcao = data.get('responsavelIdAcCo')
            data_criacao_str = data.get('data_criacao')
            ano_criacao = data.get('ano_criacao')
            bo_number = data.get('bo_number')
            osof = data.get('osof')  # Novo campo para OS/OF

            solicitante = TbPerson.objects.get(pk=solicitante_id)
            responsavel = TbPerson.objects.get(pk=responsavel_id)
            responsavelAcaoCo = TbPerson.objects.get(pk=responsavelAcao)

            # Converta a data para o formato datetime.date
            data_criacao = datetime.strptime(data_criacao_str, '%d/%m/%Y').date()

            # Crie o BO
            bo = TbBo.objects.create(
                tb_bo_num=bo_number,
                tb_bo_num_ano=ano_criacao,
                tb_bo_data_criacao=data_criacao,
                tb_bo_osof=osof  # Salvando o valor do switch (OS ou OF)
            )

            # Crie a caracterização do problema
            caracterizacao = TbBoCaracteristica.objects.create(
                tb_bo_car_id_bo=bo,
                tb_bo_car_ori_id=origem_id,
                tb_bo_car_solicitante_id_per=solicitante,
                tb_bo_car_responsavel_id_per=responsavel,
                tb_bo_car_id_sub_ar=sub_area_id,
                tb_bo_car_fato=fato
            )

            # Salve as ações corretivas
            acoes_corretivas = data.get('acoes_corretivas', [])
            for acao_corretiva in acoes_corretivas:
                TbBoAcaoCorretiva.objects.create(
                    tb_bo_ac_co_id_bo=bo,
                    tb_bo_ac_co_acao=acao_corretiva.get('acao'),
                    tb_bo_ac_co_prazo=acao_corretiva.get('prazo'),
                    tb_bo_ac_co_evidencia=evidencia_texto
                )

                if (evidencia_arq):
                    TbBoAcaoCorretiva.objects.create(
                        tb_bo_ac_co_evidencia_arq=evidencia_arq
                    )

            return JsonResponse({'status': 'success'})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Método inválido.'})


def ensure_directory_exists(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)


def upload_evidenciaBo(request):
    if request.method == 'POST' and request.FILES.get('file'):
        evidenciaArq = request.FILES['file']
        upload_dir = "C:/A1Fer/htdocs/sgq_documentos/"

        # Garante que o diretório existe
        ensure_directory_exists(upload_dir)

        file_path = os.path.join(upload_dir, evidenciaArq.name)

        try:
            with open(file_path, 'wb+') as destination:
                for chunk in evidenciaArq.chunks():
                    destination.write(chunk)
            return JsonResponse({'status': 'success', 'message': 'Arquivo enviado com sucesso!'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Requisição inválida.'})


class relatorio_finalizado(View):
    def get(self, request, rnc_num):
        rnc = get_object_or_404(TbRnc, tb_rnc_num=rnc_num)

        car_pro = get_object_or_404(TbCaracterizacaoProblema, tb_car_pro_id_rnc=rnc)

        origem = car_pro.tb_car_pro_id_ori  # Access the related object directly
        solicitante = car_pro.tb_car_pro_solicitante_id_per
        responsavel = car_pro.tb_car_pro_responsavel_id_per

        sub_area = car_pro.tb_car_pro_id_sub_ar
        area = sub_area.tb_sub_ar_id_area
        unidade_negocio = area.tb_area_id_un_neg

        desc_rnc = TbDescRnc.objects.get(tb_desc_rnc_id_rnc=rnc)

        requisitos = desc_rnc.tb_desc_rnc_id_req
        evidencias = desc_rnc.tb_desc_rnc_id_evid

        acoes_imediatas_db = TbAcoesImediatas.objects.filter(tb_ac_im_id_rnc=rnc)
        acoes_imediatas = []

        evidencias_path = evidencias.tb_evid_arq  # Assuming this is the full path to the file

        for acao in acoes_imediatas_db:
            acoes_imediatas.append({
                'acao': acao.tb_ac_im_acao,
                'responsavel': acao.tb_ac_im_responsavel_id_per.tb_per_name,
                'prazo': acao.tb_ac_im_prazo.strftime('%d/%m/%Y'),
                'evidencia_path': acao.tb_ac_im_evidencia_path or evidencias_path  # Fallback to RNC evidence path
            })

        acoes_corretivas_db = TbAcoesCorretivas.objects.filter(tb_ac_co_id_rnc=rnc)
        acoes_corretivas = []

        for acao in acoes_corretivas_db:
            acoes_corretivas.append({
                'acao': acao.tb_ac_co_acao,
                'responsavel': acao.tb_ac_co_responsavel_id_per.tb_per_name,
                'prazo': acao.tb_ac_co_prazo.strftime('%d/%m/%Y'),
                'evidencia_path': acao.tb_ac_co_evidencia_path or evidencias_path  # Fallback to RNC evidence path
            })

        analises_causa_db = TbAnaliseCausa.objects.filter(tb_an_ca_id_rnc=rnc)
        analises_causa = []

        for analise in analises_causa_db:
            analises_causa.append({
                'pergunta': analise.tb_an_ca_pergunta,
                'resposta': analise.tb_an_ca_resposta
            })

        causa_raiz = None
        try:
            causa_raiz = TbCausaRaiz.objects.get(tb_cau_ra_iden_id_rnc_id=rnc)
            causa_raiz_text = causa_raiz.tb_cau_ra_iden_text
        except TbCausaRaiz.DoesNotExist:
            causa_raiz_text = "Não foi identificada uma causa raiz."

        rnc_origem_id = request.GET.get('rnc_origem')
        rnc_origem = None
        if rnc_origem_id:
            rnc_origem = get_object_or_404(TbRnc, tb_rnc_id=rnc_origem_id)  # Use get_object_or_404

        context = {
            'rnc': rnc,  # Pass the object itself
            'origem_nome': origem.tb_ori_nome,
            'solicitante_nome': solicitante.tb_per_name,
            'responsavel_nome': responsavel.tb_per_name,
            'unidade_negocio_cod': unidade_negocio.tb_uni_neg_cod,
            'area_cod': area.tb_area_cod_nome,  # Assuming you have a 'tb_area_cod_nome' field
            'sub_area_nome': sub_area.tb_sub_ar_nome,
            'fato': desc_rnc.tb_desc_rnc_fato,
            'evid_text': evidencias.tb_evid_text,
            'evid_arq': evidencias.tb_evid_arq,
            'requisitos': requisitos.tb_req_nome,
            'acoes_imediatas': acoes_imediatas,
            'acoes_corretivas': acoes_corretivas,
            'analises_causa': analises_causa,
            'causa_raiz_text': causa_raiz_text,
            'rnc_origem': rnc_origem
        }

        return render(request, 'sgq/relatorio_finalizado.html', context)


def download_evidence(request, file_path):
    """
    View para servir arquivos de evidência para download
    """
    # Normalizar o caminho do arquivo (primeira letra maiúscula)
    if file_path and len(file_path) > 0:
        # Separar o caminho em partes (diretório e nome do arquivo)
        directory, filename = os.path.split(file_path)
        # Reconstruir o caminho com a primeira letra maiúscula
        file_path = os.path.join(directory[0].upper() + directory[1:] if directory else '', filename)

    # Caminho completo para o arquivo
    # Assumindo que o caminho armazenado no banco de dados é relativo à raiz do seu projeto
    # ou a algum diretório base configurado
    full_path = file_path

    # Se o caminho não for absoluto, considere que é relativo a alguma pasta base
    if not os.path.isabs(file_path):
        # Você pode configurar um MEDIA_ROOT ou usar a pasta do projeto como base
        base_dir = getattr(settings, 'MEDIA_ROOT', settings.BASE_DIR)
        full_path = os.path.join(base_dir, file_path)

    # Verificar se o arquivo existe
    if not os.path.exists(full_path):
        raise Http404("Arquivo não encontrado")

    # Abrir o arquivo e preparar a resposta
    with open(full_path, 'rb') as file:
        # Determinar o tipo MIME do arquivo
        content_type, encoding = mimetypes.guess_type(full_path)
        if content_type is None:
            content_type = 'application/octet-stream'

        # Preparar a resposta
        response = HttpResponse(file.read(), content_type=content_type)

        # Definir o cabeçalho para download
        filename = os.path.basename(file_path)
        response['Content-Disposition'] = f'inline; filename="{filename}"'

        return response


def rnc_list_detail(request):
    # Obtém o ID da RNC selecionada, se houver
    selected_rnc_id = request.GET.get('rnc_id')

    # Obtém todos os RNCs ordenados por número e ano (mais recentes primeiro)
    rncs = TbRnc.objects.all().order_by('-tb_rnc_num_ano', '-tb_rnc_num')

    # Prepara informações detalhadas dos RNCs para a listagem
    rnc_list = []
    for rnc in rncs:
        try:
            caracterizacao = TbCaracterizacaoProblema.objects.get(tb_car_pro_id_rnc=rnc.tb_rnc_id)
            solicitante = caracterizacao.tb_car_pro_solicitante_id_per.tb_per_name
            responsavel = caracterizacao.tb_car_pro_responsavel_id_per.tb_per_name
            area = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_nome
        except TbCaracterizacaoProblema.DoesNotExist:
            solicitante = "Não definido"
            responsavel = "Não definido"
            area = "Não definida"

        rnc_list.append({
            'rnc_id': rnc.tb_rnc_id,
            'rnc_num': rnc.tb_rnc_num,
            'rnc_ano': rnc.tb_rnc_num_ano,
            'data_criacao': rnc.tb_rnc_data_criacao.strftime('%d/%m/%Y'),
            'status': rnc.tb_rnc_status,
            'status_class': 'green' if rnc.tb_rnc_status == 'FECHADO'
            else 'yellow' if rnc.tb_rnc_status == 'ABERTO'
            else 'red' if rnc.tb_rnc_status == 'NEGADO'
            else 'orange',
            'responsavel': responsavel,
            'solicitante': solicitante,
            'area': area
        })

    # Se um RNC específico foi selecionado, obtém os detalhes
    rnc_detail = None
    if selected_rnc_id:
        selected_rnc = get_object_or_404(TbRnc, tb_rnc_id=selected_rnc_id)

        # Obtém a caracterização do problema
        try:
            caracterizacao = TbCaracterizacaoProblema.objects.get(tb_car_pro_id_rnc=selected_rnc.tb_rnc_id)
            origem = caracterizacao.tb_car_pro_id_ori.tb_ori_nome
            solicitante = caracterizacao.tb_car_pro_solicitante_id_per.tb_per_name
            responsavel = caracterizacao.tb_car_pro_responsavel_id_per.tb_per_name
            subarea = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_nome
            area = caracterizacao.tb_car_pro_id_sub_ar.tb_sub_ar_id_area.tb_area_cod_nome
        except TbCaracterizacaoProblema.DoesNotExist:
            origem = "Não definida"
            solicitante = "Não definido"
            responsavel = "Não definido"
            subarea = "Não definida"
            area = "Não definida"

        # Obtém as descrições
        descricoes = TbDescRnc.objects.filter(tb_desc_rnc_id_rnc=selected_rnc.tb_rnc_id)
        desc_list = []
        for desc in descricoes:
            desc_list.append({
                'requisito': desc.tb_desc_rnc_id_req.tb_req_nome,
                'fato': desc.tb_desc_rnc_fato
            })

        # Obtém as evidências
        evidencias = TbEvidencias.objects.filter(tb_evid_id_rnc_id=selected_rnc.tb_rnc_id)

        # Obtém as causas raiz
        causas_raiz = TbCausaRaiz.objects.filter(tb_cau_ra_iden_id_rnc_id=selected_rnc.tb_rnc_id)

        # Obtém as ações imediatas
        acoes_imediatas = TbAcoesImediatas.objects.filter(tb_ac_im_id_rnc=selected_rnc.tb_rnc_id)

        # Obtém as ações corretivas
        acoes_corretivas = TbAcoesCorretivas.objects.filter(tb_ac_co_id_rnc=selected_rnc.tb_rnc_id)

        # Obtém as análises de causa
        analises_causa = TbAnaliseCausa.objects.filter(tb_an_ca_id_rnc=selected_rnc.tb_rnc_id)

        # Prepara o dicionário de detalhes para o template
        rnc_detail = {
            'rnc_id': selected_rnc.tb_rnc_id,
            'rnc_num': selected_rnc.tb_rnc_num,
            'rnc_ano': selected_rnc.tb_rnc_num_ano,
            'data_criacao': selected_rnc.tb_rnc_data_criacao.strftime('%d/%m/%Y'),
            'status': selected_rnc.tb_rnc_status,
            'status_class': 'green' if selected_rnc.tb_rnc_status == 'FECHADO' else 'yellow' if selected_rnc.tb_rnc_status == 'ABERTO' else 'orange',
            'data_encerramento': selected_rnc.tb_rnc_data_encerramento.strftime(
                '%d/%m/%Y %H:%M') if selected_rnc.tb_rnc_data_encerramento else "Não encerrado",
            'origem': origem,
            'solicitante': solicitante,
            'responsavel': responsavel,
            'subarea': subarea,
            'area': area,
            'descricoes': desc_list,
            'evidencias': evidencias,
            'causas_raiz': causas_raiz,
            'acoes_imediatas': acoes_imediatas,
            'acoes_corretivas': acoes_corretivas,
            'analises_causa': analises_causa
        }

    # Renderiza o template com o contexto
    return render(request, 'sgq/rnc_detalhes.html', {
        'rnc_list': rnc_list,
        'rnc_detail': rnc_detail,
        'selected_rnc_id': selected_rnc_id
    })


def bo_list_detail(request):
    # Obtém o ID do BO selecionado, se houver
    selected_bo_id = request.GET.get('bo_id')

    # Obtém todos os BOs ordenados por número e ano (mais recentes primeiro)
    bos = TbBo.objects.all().order_by('-tb_bo_num_ano', '-tb_bo_num')

    # Prepara informações detalhadas dos BOs para a listagem
    bo_list = []
    for bo in bos:
        try:
            caracterizacao = TbBoCaracteristica.objects.get(tb_bo_car_id_bo=bo.tb_bo_id)
            solicitante = caracterizacao.tb_bo_car_solicitante_id_per.tb_per_name
            responsavel = caracterizacao.tb_bo_car_responsavel_id_per.tb_per_name

            # Obter o nome da subárea - assumindo que existe um relacionamento com TbSubArea
            # Como não temos acesso à definição completa do modelo, esta é uma simplificação
            from sgq.models import TbSubArea
            subarea_obj = TbSubArea.objects.get(tb_sub_ar_id=caracterizacao.tb_bo_car_id_sub_ar)
            area = subarea_obj.tb_sub_ar_nome

        except Exception as e:
            solicitante = "Não definido"
            responsavel = "Não definido"
            area = "Não definida"

        bo_list.append({
            'bo_id': bo.tb_bo_id,
            'bo_num': bo.tb_bo_num,
            'bo_ano': bo.tb_bo_num_ano,
            'data_criacao': bo.tb_bo_data_criacao.strftime('%d/%m/%Y'),
            'osof': bo.tb_bo_osof,
            'responsavel': responsavel,
            'solicitante': solicitante,
            'area': area
        })

    # Se um BO específico foi selecionado, obtém os detalhes
    bo_detail = None
    if selected_bo_id:
        selected_bo = get_object_or_404(TbBo, tb_bo_id=selected_bo_id)

        # Obtém a caracterização do BO
        try:
            caracterizacao = TbBoCaracteristica.objects.get(tb_bo_car_id_bo=selected_bo.tb_bo_id)

            # Obter o nome da origem - assumindo que existe um relacionamento com TbOrigem
            from sgq.models import TbOrigem
            origem_obj = TbOrigem.objects.get(tb_ori_id=caracterizacao.tb_bo_car_ori_id)
            origem = origem_obj.tb_ori_nome

            solicitante = caracterizacao.tb_bo_car_solicitante_id_per.tb_per_name
            responsavel = caracterizacao.tb_bo_car_responsavel_id_per.tb_per_name

            # Obter o nome da subárea
            from sgq.models import TbSubArea
            subarea_obj = TbSubArea.objects.get(tb_sub_ar_id=caracterizacao.tb_bo_car_id_sub_ar)
            area = subarea_obj.tb_sub_ar_nome

            fato = caracterizacao.tb_bo_car_fato

        except Exception as e:
            origem = "Não definida"
            solicitante = "Não definido"
            responsavel = "Não definido"
            area = "Não definida"
            fato = "Não definido"

        # Obtém as ações corretivas
        acoes_corretivas = TbBoAcaoCorretiva.objects.filter(tb_bo_ac_co_id_bo=selected_bo.tb_bo_id)

        # Prepara o dicionário de detalhes para o template
        bo_detail = {
            'bo_id': selected_bo.tb_bo_id,
            'bo_num': selected_bo.tb_bo_num,
            'bo_ano': selected_bo.tb_bo_num_ano,
            'data_criacao': selected_bo.tb_bo_data_criacao.strftime('%d/%m/%Y'),
            'osof': selected_bo.tb_bo_osof,
            'origem': origem,
            'solicitante': solicitante,
            'responsavel': responsavel,
            'area': area,
            'fato': fato,
            'acoes_corretivas': acoes_corretivas
        }

    # Renderiza o template com o contexto
    return render(request, 'sgq/bo_list_detail.html', {
        'bo_list': bo_list,
        'bo_detail': bo_detail,
        'selected_bo_id': selected_bo_id
    })
