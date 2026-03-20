"""
defines_msg.py
==============
Centraliza todas as mensagens de resposta da API do A1Control.

Espelho do define-msgs.js no frontend — mesmo princípio:
único lugar para editar textos, sem caçar strings pelo código.
"""


class Status:
    """Valor do campo 'status' no JSON de resposta."""
    OK    = 'ok'
    ERROR = 'error'


class Code:
    """
    Valor do campo 'code' no JSON de resposta.
    Identifica programaticamente qual erro ocorreu,
    independente do texto da mensagem ou do HTTP status code.
    """
    TEMPLATE_NOT_FOUND = 'TEMPLATE_NOT_FOUND'
    BODY_VAZIO         = 'BODY_VAZIO'
    XML_INVALIDO       = 'XML_INVALIDO'
    JOB_NOT_FOUND      = 'JOB_NOT_FOUND'
    FILE_NOT_FOUND     = 'FILE_NOT_FOUND'


class Msg:

    # ── Erros de servidor ─────────────────────────────────────────────────
    TEMPLATE_NOT_FOUND  = 'Arquivo de template não encontrado no servidor.'
    TEMPLATE_PATH_LABEL = 'Esperado em: {path}'

    # ── Erros de input ────────────────────────────────────────────────────
    BODY_VAZIO   = 'Nenhum conteúdo XML foi enviado no corpo da requisição.'
    XML_INVALIDO = 'O conteúdo recebido não é um XML válido: {detail}'

    # ── Sucesso ───────────────────────────────────────────────────────────
    XML_OK = 'XML recebido e validado com sucesso.'

    # ── Processamento ───────────────────────────────────────────
    JOB_NOT_FOUND  = 'Job não encontrado. Envie o arquivo novamente.'
    FILE_NOT_FOUND = 'Arquivo de saída não encontrado. Execute o processamento primeiro.'


class ProcessingSteps:
    """Etapas do pseudo-processamento — uma a cada segundo durante 7 segundos."""
    STEPS = [
        (  0, 'Iniciando processamento...'),
        ( 14, 'Lendo estrutura do XML...'),
        ( 29, 'Validando dados...'),
        ( 43, 'Processando registros...'),
        ( 57, 'Gerando documento de saída...'),
        ( 71, 'Aplicando template...'),
        ( 86, 'Finalizando...'),
        (100, 'Processamento concluído!'),
    ]
