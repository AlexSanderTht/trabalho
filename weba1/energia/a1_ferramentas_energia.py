from a1hub.models import TbServiceOrder
from .utils import cadastra_json, nomes_turbinas
from pyodbc import connect
from pandas import DataFrame
from requests import get, post
from json import dumps


class A1EnergiaClass:
    """
    Classe para estruturar o aplicativo da energia, por meio dela será possível:
        - Criar relatórios em PDF utilizando dados da API [gera_relatorio_pdf()]
        - Receber Token de autenticação [self.get_token()]
        - Exportar dados em dataframes para o BI [self.rel_performance()]
        - Eliminar consultas manuais aos dados das turbinas [self.cons_api()]
    """

    def __init__(self):
        self.token = self.get_token()  # Cria para classe o token da API
        self.turbinas = nomes_turbinas()  # Recebe os nomes de todas as turbinas

    def rel_performance(self):
        # Conf primeira conexao ao banco de dados DBBIEnergia
        conexao = connect("DRIVER={SQL Server};SERVER=192.168.0.202;DATABASE=DBBIEnergia;USER=sa;PASSWORD=kXVgH5YkA7z08OEqdwTU")  # Login powerbi ODBC connector
        cursor = conexao.cursor()  # Cria cursor de comunicação com o banco acima
        cursor.execute('''SELECT reason, data, time, pkw, str1, str2, str3, str4, sdla, faseR, faseS, faseT, stmdt, stmtt,
                          sthea, sphea, tmdg, stmtg, vibrac, hoper, kwh, serialturbina FROM dbo.LOG''')  # Executa query
        cons = cursor.fetchall()  # Recebe os dados após execução da query
        list_cons = [list(conv_tup) for conv_tup in cons]
        conexao.close()
        colunas = ['reason', 'data', 'time', 'pkw', 'str1', 'str2', 'str3', 'str4', 'sdla', 'faseR', 'faseS', 'faseT',
                   'stmdt', 'stmtt', 'sthea', 'sphea', 'tmdg', 'stmtg', 'vibrac', 'hoper', 'kwh', 'serialturbina']
        conv_tup = DataFrame(list_cons, columns=colunas)
        return conv_tup

    def get_token(self):
        """
        Recebe o Token da API por meio dos métodos de autenticação
        @return: (str) Token a API, serve para autorizar requisições futuras
        """
        header = {'Comap-Key': '0321e62e7dab477283fbd8b52e7b5452'}  # Informa a chave Comap para API
        body = {'username': 'vinicius.vaz', 'password': 'Vvsa1energia'}  # Informa pelo corpo da requisição o usuário
        req = post('https://api.websupervisor.net/v1/authenticate', data=dumps(body), headers=header)  # Realiza post
        return req.json()['applicationToken']  # Retorna apenas o Token da requisição post acima, permitindo consultas

    def cons_api(self, p1, p2):
        """
        Exemplo de docstring (Descrição resumida da função) - Use em todas as funções para manter a documentação padronizada
        @param p1: (tipo) variável de exemplo, (para o que serve)
        @param p2: (tipo) variável de exemplo, (para o que serve)
        @return: (tipo) retorna (variável), (para o que serve)
        """
        header = {'Comap-Key': '0321e62e7dab477283fbd8b52e7b5452', 'Token'}  # Informa a chave Comap para API
        body = {'username': 'vinicius.vaz', 'password': 'Vvsa1energia'}  # Informa pelo corpo da requisição o usuário
        req = post('https://api.websupervisor.net/v1/authenticate', data=dumps(body), headers=header)  # Realiza post
        return req.json()['applicationToken']  # Retorna apenas o Token da requisição post acima, permitindo consultas

        pass

    def gera_relatorio_pdf(self):
        pass

    def envia_email(self):
        pass

