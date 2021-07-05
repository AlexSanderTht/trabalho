from a1hub.models import TbServiceOrder
from pyodbc import connect
from pandas import DataFrame


def rel_performance():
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


def cadastra_ge_info(p1, p2):
    """
    Exemplo de docstring (Descrição resumida da função) - Use em todas as funções para manter a documentação padronizada
    @param p1: (tipo) variável de exemplo, (para o que serve)
    @param p2: (tipo) variável de exemplo, (para o que serve)
    @return: (tipo) retorna (variável), (para o que serve)
    """
    pass


def cons_api():
    pass


def gera_relatorio_pdf():
    pass


def envia_email():
    pass



