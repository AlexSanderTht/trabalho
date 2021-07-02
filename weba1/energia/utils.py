from a1hub.models import TbServiceOrder
from pyodbc import connect
from pandas import DataFrame


def rel_performance():
    # Conf primeira conexao ao banco de dados DBBIEnergia
    conexao = connect("DRIVER={SQL Server};SERVER=192.168.0.202;DATABASE=DBBIEnergia;USER=sa;PASSWORD=kXVgH5YkA7z08OEqdwTU")  # Login powerbi ODBC connector
    cursor = conexao.cursor()  # Cria cursor de comunicação com o banco acima
    cursor.execute('SELECT reason,data,time,pkw,str1,str2,str3,str4,sdla,faseR,faseS,faseT,stmdt,stmtt,sthea,sphea,tmdg,stmtg,vibrac,hoper,kwh,serialturbina FROM dbo.LOG')  # Executa a query declarada acima
    cons = cursor.fetchall()  # Recebe os dados após execução da query
    list_cons = [list(conv_tup) for conv_tup in cons]
    conexao.close()
    conv_tup = DataFrame(list_cons, columns=['reason','data','time','pkw','str1','str2','str3','str4','sdla','faseR','faseS','faseT','stmdt','stmtt','sthea','sphea','tmdg','stmtg','vibrac','hoper','kwh','serialturbina'])
    return conv_tup
