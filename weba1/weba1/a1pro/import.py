
"""
Created on Tue Jan 12 10:14:23 2021

@author: doglas.anjos
"""
DB_SQL_SERVER ="DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
DB_MYSQL = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=maria.a1.ind.br;DATABASE=db_a1_pro_export;USER=root;PASSWORD=lembrei"
DB_MYSQL_INTRA = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=maria.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei"
import pyodbc
import weba1.weba1.query as q
from weba1.weba1.a1pro.tables import Table
import weba1.weba1.a1pro.tables as t
import pandas as pd
from openpyxl import load_workbook
#convert_colums ={ "MOTOR - ID":"tb_os_p_id","AREA":"tb_area_nome", "SUB_AREA":"tb_sub_area_nome"	"FUNÇÃO"	"SEQUENCIAL"	SERVIÇO_PORTUGUÊS	SERVIÇO_INGLÊS	FLUXOGRAMA	TAG_CLIENTE	POTENCIA (kW)	CORRENTE           (A)	TENSÃO         (V)	ROTAÇÃO (RPM)	Nº POLOS	TIPO        ROTOR	CARCAÇA	IP	IP / IN	FORMA CONSTRUTIVA	TIPO            PARTIDA	SINAIS DE CONTROLE	ACESSÓRIOS	TIPO MOTOR	FABRICANTE	FORNECEDOR	ALIMENTADOR	CUBÍCULO /       GAVETA	DETALHE TÍPICO	STATUS	OBSERVAÇÃO	REV.}

def Importacao_os():
    my_sql_con = q.Query(DB_MYSQL)
    my_sql_con_intra = q.Query(DB_MYSQL_INTRA)
    sql_server_con = q.Query(DB_SQL_SERVER)
    
    
    query_my_sql = "SELECT os_numero AS numero, os_projeto AS nome, os_numero_projeto as num_proj, os_cliente AS cliente, os_unid_fabril AS fabr, os_cod_cliente AS cod,"\
    "os_caracter_tag AS tag, os_caminho AS caminho FROM j_os ORDER BY numero"
    list_os = my_sql_con.select_all(query_my_sql)
    #list_os = [['NULL',os[1],os[2],os[3],os[4],os[5],os[6],os[7]] if not(os[0]) else [os[0],os[1],os[2],os[3],os[4],os[5],os[6],os[7]] for os in list_os]
    
    for os_numero, projeto, num_proj, cliente, fabrica, cod_cliente, tag, caminho in list_os:
        query_my_sql = f"SELECT tb_os_id FROM tb_os WHERE tb_os_num_os = {os_numero}"
        
        id_tb_os = my_sql_con_intra.select_one(query_my_sql)
        if id_tb_os:
            id_tb_os = id_tb_os[0]
        else:
            id_tb_os = 0
        '''
        query = "USE [db_a1pro]"
        sql_server_con.insert(query)
        try: 
            query = f"INSERT INTO [dbo].[tb_os_projeto] (tb_os_num, tb_os_projeto, tb_os_cliente, tb_os_uni_fabril, tb_os_cod_cliente, tb_os_caracter_tag, tb_os_path, tb_os_num_proj)"\
                f"VALUES ({os_numero}, '{projeto}', '{cliente}', '{fabrica}', '{cod_cliente}', '{tag}', '{caminho}',{os_numero})"
            sql_server_con.insert(query)
        except pyodbc.IntegrityError:
            query = f"UPDATE [dbo].[tb_os_projeto] SET  tb_os_cliente ='{cliente}', tb_os_uni_fabril='{fabrica}', tb_os_cod_cliente='{cod_cliente}',"\
                f" tb_os_caracter_tag = '{tag}', tb_os_path = '{caminho}' WHERE tb_os_num = {os_numero}"
            sql_server_con.insert(query)
        '''
        if os_numero==2123:
            print('oi')
            
        os_dict = Table.create_table({},'TbOsProjeto').create_dict()
        os_dict['tb_os_p_num'] = os_numero
        os_dict['tb_os_p_id_os'] = id_tb_os
        os_dict['tb_os_p_num_proj'] = num_proj
        os_dict['tb_os_p_desc_proj'] = projeto
        os_dict['tb_os_p_cliente'] = cliente
        os_dict['tb_os_p_uni_fabril'] = fabrica
        os_dict['tb_os_p_path'] = caminho
        os_dict['tb_os_p_caracter_tag'] = tag
        os_dict['tb_os_p_cod_cliente'] = cod_cliente 
        table_os = Table.create_table(os_dict,'TbOsProjeto')
        table_os.create_insert()

def import_motor():
    path = "E:\motor_new.xlsx"
    workbook = load_workbook("E:\motor_new.xlsx")

    sheet = workbook.active
    os = sheet["B1"].value

    exc = pd.read_excel("E:\motor_new.xlsx", header=None, usecols="A:AE")
    os = exc[1].iloc[0]
    exc.columns = exc.iloc[6].values

    t_os = Table.TbOsProjeto()
    t_area = Table.TbArea()

    select_os = t_os.table+ "." + t_os.primary_key
    search_os = t_os.table + "." + t_os.unique_keys[0]

    df_os = t_os.create_select([select_os],search={search_os: os})
    id_os = df_os.values[0,0]
    #t_area.
    exc["tb_area_id_os_p"] = [id_os for i in range(0, exc.shape[0])]

    xl = pd.ExcelFile(path)
    df = xl.parse(0,6)



def Importacao_area_sub():
    my_sql_con = q.Query(DB_MYSQL)
    sql_server_con = q.Query(DB_SQL_SERVER)
    query_my_sql = "USE db_a1_pro_export"
    my_sql_con.insert(query_my_sql)

    
    query = "SELECT tb_os_num from dbo.tb_os_projeto"
    list_os = sql_server_con.sqlserver(query)
    query_my_sql = "SELECT os_numero from j_os"
    list_os = my_sql_con.select(query_my_sql)

    for num_os in list_os:
        pass
    
Importacao_os()

