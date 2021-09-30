#import logging
#import graypy

"""
def env_logs(mensagem, tool=False):
    user = mensagem['username']
    if tool:
        ferramenta = mensagem['tool']

    my_logger = logging.getLogger()
    # Formato de configuração de mensagem ex:'2021-12-12 09:00:00 -03:00 - Usuário - Aplicativo'
    logging.basicConfig(format='%(asctime)s - %(message)s')
    my_logger.setLevel(logging.DEBUG)

    # manipulador de registro GELF recebe encaminhamento de log TCP para um servidor Graylog hospedado
    handler = graypy.GELFTCPHandler('deimos.a1.ind.br', 514, debugging_fields=False)
    my_logger.addHandler(handler)

    my_logger.debug(f'{user} - {ferramenta}')"""




