from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from a1hub.utils import env_mail
from .models import TbFlexUserOS
import smtplib
import os

EMAIL_ANALISE_ESTRUTURAL = 'analiseestrutural@a1.ind.br'

# def email_sender(email_from, email_to, subject, body):
#     '''
#     Função para enviar um email avisando que uma requisição foi feita no Sistema de Flexibilidade
#     :param email_from: Endereço de email de quem está fazendo a requisição
#     :param email_to: Endereço de email para qual o email será direcionado
#     :param subject: Mensagem assunto do email
#     :param body: corpo do texto
#     :return: Sem retorno
#     '''
    
#     module_dir = os.path.dirname(__file__)  
#     file_path = os.path.join(module_dir, 'senha-intranet.txt')
#     file = open(file_path, 'r')
#     password_email_sender = file.read()
#     file.close()

#     # msg recebe Objeto para poder enviar emails
#     msg = EmailMessage()
#     msg = MIMEMultipart()
#     msg['Subject'] = subject
#     msg['From'] = email_from
#     msg['To'] = ','.join(email_to)
#     msg.attach(MIMEText(body))

#     # conecta-se ao servidor smtp da a1 na porta 25 para poder enviar os e-mails

#     s = smtplib.SMTP('smtp.office365.com', 587)
#     s.ehlo()
#     s.starttls()
#     s.ehlo()
#     s.login(Email_sender, password_email_sender)
#     try:
#         s.send_message(msg)
#         s.close()
#     except smtplib.SMTPRecipientsRefused:
#         return

def enviar_email_requisicao_nova_req(sistema, os, idos, revisao):

    # TODO: PERSONALIZAR E-MAIL. COLOCAR ASSINATURA DA ANÁLISE ESTRUTURAL
    destinatarios = []
    pessoas = TbFlexUserOS.objects.filter(tb_flx_uos_aos_id=idos)
    for pessoa in pessoas:
        if (pessoa.tb_flx_uos_flex_req_email == 1): 
            destinatarios.append(pessoa.tb_flx_uos_user.tb_per_id_ldap+'@a1.ind.br')

    # cria o assunto e corpo do email
    if revisao == 0:
        assunto = f'OS{os} - ANÁLISE ESTRUTURAL - SISTEMA {sistema}_R{revisao} LIBERADO PARA CÁLCULO'.upper()
        corpo = f'O Sistema {sistema} foi liberado para cálculo.\n\nPor favor, verifique a aba de requisições do A1 Ferramentas.'
    
    else:
        assunto = f'OS{os} - ANÁLISE ESTRUTURAL - SISTEMA {sistema}_R{revisao} LIBERADO PARA REVISÃO'.upper()
        corpo = f'O Sistema {sistema} foi liberado para revisão.\n\nPor favor, verifique a aba de requisições do A1 Ferramentas.'

    if destinatarios:
        env_mail(destinatarios, assunto, corpo, EMAIL_ANALISE_ESTRUTURAL)

    return

def enviar_email_requisicao_status_req(status_req, pessoa_tub, pessoa_flex, sistema, os, idos, revisao, motivo):
    # TODO: PERSONALIZAR E-MAIL. COLOCAR EM NEGRITO O MOTIVO DA REQUISIÇÃO
    # TODO: PERSONALIZAR E-MAIL. COLOCAR ASSINATURA DA ANÁLISE ESTRUTURAL
    calculo = 'revisão' if revisao  else 'cálculo' # Se a revisão for diferente de 0 é uma revisão se não é cálculo pela primeira vez
    usuario_tub = TbFlexUserOS.objects.get(tb_flx_uos_user=pessoa_tub, tb_flx_uos_aos_id=idos)
    usuario_flex = TbFlexUserOS.objects.get(tb_flx_uos_user=pessoa_flex, tb_flx_uos_aos_id=idos)
    # cria o assunto e corpo do email
    if status_req.lower().strip() == 'rejeitar':
        assunto = f'OS{os} - ANÁLISE ESTRUTURAL - SISTEMA {sistema}_R{revisao} REJEITADO'.upper()
        corpo_tub = f'A requisição de {calculo} do Sistema {sistema} foi rejeitada pelo seguinte motivo: {motivo}.\n\nPor favor, verifique a aba de requisições do A1 Ferramentas.'
        corpo_flex = f'Você rejeitou a requisição de {calculo} do Sistema {sistema} pelo seguinte motivo: {motivo}.'
        if usuario_tub.tb_flx_uos_tub_req_rej:
            env_mail([pessoa_tub.tb_per_id_ldap+'@a1.ind.br'], assunto, corpo_tub, EMAIL_ANALISE_ESTRUTURAL)
        if usuario_flex.tb_flx_uos_flex_req_rej:
            env_mail([pessoa_flex.tb_per_id_ldap+'@a1.ind.br'], assunto, corpo_flex, EMAIL_ANALISE_ESTRUTURAL)
    
    else:
        assunto = f'OS{os} - ANÁLISE ESTRUTURAL - SISTEMA {sistema}_R{revisao} ACEITO'.upper()
        corpo_tub = f'A requisição de {calculo} do Sistema {sistema} foi aceita.'
        corpo_flex = f'Você aceitou requisição de {calculo} do Sistema {sistema}.'
        if usuario_tub.tb_flx_uos_tub_req_ace:
            env_mail([pessoa_tub.tb_per_id_ldap+'@a1.ind.br'], assunto, corpo_tub, EMAIL_ANALISE_ESTRUTURAL)
        if usuario_flex.tb_flx_uos_flex_req_ace:
            env_mail([pessoa_flex.tb_per_id_ldap+'@a1.ind.br'], assunto, corpo_flex, EMAIL_ANALISE_ESTRUTURAL)

    return