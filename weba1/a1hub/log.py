import logging
import graypy


def env_logs(mensagem, tool="", error=False):
    """
    Função que envia os logs para o gray log
    param mensagem: str() -> Nome do usuario que está utilizando o a1ferramentas
    param tool: str() -> Nome da ferramenta que o usuario esta utilizando
    param error: boolean() -> Verificador de erro no login
    """
    my_logger = logging.getLogger('A1Ferramentas')  # setando o nome da ferramenta
    my_logger.setLevel(logging.DEBUG)
    # manipulador de registro GELF recebe encaminhamento de log TCP para um servidor Graylog hospedado
    handler = graypy.GELFTCPHandler('deimos.a1.ind.br', 514)
    my_logger.addHandler(handler)
    if tool != "":  # se tiver ferramenta, manda o acesso da ferramenta pro gray log
        my_logger.debug(f'user: {mensagem}, tool: {tool}')
    else:  # se não tiver ferramenta é pq é login
        my_logger.debug(f'user: {mensagem}, Login Error: {error}')
    logging.shutdown()  # fecha aqui



