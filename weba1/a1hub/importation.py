# arquivo somente para consulta

""""""
import pandas as pd
import os
import csv
import sys
from pathlib import Path
from datetime import datetime
from datetime import date
from requests import get
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs
from pytz import timezone as tmz
from datetime import datetime,  timedelta

from pyodbc import connect
import pyodbc

DB_SQL_SERVER ="DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1hub;USER=sa;PASSWORD=Tecnomm3"
DB_MYSQL = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=maria.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei"
DB_CATRACA = "DRIVER='{SQL Server},SERVER=192.168.99.220,DATABASE=DMPAcesso_V100,USER=sa,PASSWORD=M4bwdt3A"

class Query:
    def __init__(self, con):
        self.__con = connect(con)
        self.__cursor = self.__con.cursor()

    def insert(self, query):
        self.__cursor.execute(query)
        self.__con.commit()
        return True

    def select(self, query):
        self.__cursor.execute(query)
        result = self.__cursor.fetchall()
        return result


    def select_one(self,query):
        self.__cursor.execute(query)
        result = self.__cursor.fetchone()
        if (result == None):
            return result
        else:
            return result[0]

    def execute(self, query):
        self.__cursor.execute(query)

    def close(self):
        self.__cursor.close()


my_sql_con = Query(DB_MYSQL)
sqlserver_con = Query(DB_SQL_SERVER)

# indices da planilha de flexibilidade, pagina 2
pg2_system = 1
pg2_line = 2
pg2_design_temp = 3
pg2_oper_temp = 4
pg2_design_press = 5
pg2_oper_press = 6
pg2_test_press = 7
pg2_remark = 8
pg2_actual_status = 10
#########################################
# indices da planilha de flexibilidade, pagina 1
pg1_system = 0
pg1_total_lines = 1
pg1_calc_lines = 2
pg1_project = 3
pg1_resp_model = 4
pg1_resp_analise = 5
pg1_obs = 6
pg1_f1_d = 7
pg1_rework = 8
pg1_f2_d = 9
pg1_f3_d = 10
pg1_f4_d = 16
pg1_cii_o = 18
pg1_hyd_o = 19
pg1_sus_o = 20
pg1_exp_o = 21
pg1_f1_o = 22
pg1_coment_o = 23
pg1_cii_m = 18
pg1_hyd_m = 19
pg1_sus_m = 20
pg1_exp_m = 21
pg1_f1_m = 22
pg1_coment_m = 23
#######################################
# indices da planilha do LMT pagina 4.
LMT_pg4_pipe = 0
LMT_pg4_code = 1
LMT_pg4_description = 2
LMT_pg4_un = 3
LMT_pg4_dimensions = 4
LMT_pg4_total_qly = 5
LMT_pg4_total_weight = 6
###################################

dir_planilha_flex = r"Q:\PRJ\OS\OS 2121 ABL Bracell  Star LF\5_Mecanica\5_4_Calculos\Flexibilidade\00.controle\A1_OS2121_flexibilidade_R2.xlsm"

# nome cabeçalho da lista de linhas que é recebida pelo cliente, essa lista de linha é recebida e convertida em um template que o programa vai ler
# esse template tem esses 5 campos abaixo.
PID_NO = "PID_NO"
POSITION_NR = "TAG_PIPE"
MATERIAL = "MATERIAL"
PRESSURE_OPER = "PRESSURE_OPER"
TEMPERATURE_OPER = "TEMPERATURE_OPER"
TYPE = "TYPE"
#############################################
# dicionario de referencia para inserção no relatório.
Export_list_dict = {'pid_no': None, 'correspondente_pdms': None, 'pdms_status': None, 'nome': None, 'status_flex': None,
                    'sistema_flex': None, 'isometrico': None, 'tag_isometrico': None, 'status': None, 'gr_envio': None,
                    'atividade': None, 'peso': None}
# cabeçalho de referencia para a criação do relatório.
cabecalho_csv_export = ['pid_no', 'correspondente_pdms', 'pdms_status', 'nome', 'status_flex', 'sistema_flex',
                        'isometrico', 'tag_isometrico', 'status', 'gr_envio', 'atividade', 'peso']
# diretórios para uso em relatórios

file_b = "E:\\temp\\temp.txt"
csv_name = "E:\\temp\\TUB.csv"
log = "log_flex.txt"
lmt = "log_LMT.txt"
greendocs_log = "log_greendocs.txt"
flex_log = "flex_log.txt"
dirt = "P:\\SEA\\Reports\\OS-2121"
#dirt = "C:\\temp\\reports"
dirt_log = "E:\\logs\\"
dirt_export = "E:\\exp\\"
##################################

date = datetime.now().strftime("%d-%m-%Y  %H-%M")
name_arc_export = "export" + f"-{date}"".csv"  # nome do arquivo para exportar o relatório.

len_dir = len(dirt) + 1  # faço isso para ordernar o a lista pela data
list_dirt = (sorted(Path(dirt).iterdir(), key=os.path.getmtime))
list_dirt_sort = list()

# tag em forma de dicionário
TAG_GLOBAL = {'area': 0, 'fluid': 1, 'sequential': 2, 'type': 3, 'diameter': 4, 'spec': 5, 'suffix': 6, 'name': 7,
              'timestamp': 8, 'status': 9, 'REF': 10}

# isso está incompleto mas é um esboço para selecionar o cliente e atrelar isso ao banco de dados
Client = 'Andritz'
Dicipline = 'TUBULAÇÃO'

# nome do banco de dados.
a1pmo_db = "db_a1pmo"

# ordenamento pela data.
for i in range(len(list_dirt)):
    try:
        list_dirt_sort.append(
            str(list_dirt[i])[len_dir:])  # list_dirt_sort.append(list_dirt[i].replace("C:\\Planejamento\\", ''))
    except:
        continue
###################################

# nome dos campos que são usados para importar dos reports no pdms#
LINE = "LINHA"
STATUS = ":ABL STATUS DESCRIPTION"
STATUS_2 = "ABL DESCRIPTION"
STATUS_3 = "ABL %"
PERSON = ":DESIGN"
N_ISO_A1 = ":NUMA1"
LAST_USER = "LAST USER MODIFIED STATUS"
REF = "REF"
##################################################

# posições para se construir a tag a partir do split
position_area = 0
position_fluid = 1
position_sequential = 2
position_diameter = 4
position_spec = 5
#############################################

# conexões com o banco de dados

#########################################################

names_dict = dict()
names_dict.update({'APL': 'aplus cornetet'})
'''
# conexão com o banco de dados
try:
    #connection = pyodbc.connect(host=host,
                                         database=database_name,
                                         user=user_name,
                                         password=password)

    #cursor = connection.cursor(buffered=True)
    pass
except pyodbc.Error as error:
    # connection.rollback() #rollback if any exception occured
    print("Failed inserting record into python_users table {}".format(error))
    sys.exit(0)
    
'''

#######################################################################################

def month_string_to_number(string):
    # função que converte o mes literal em numeral.
    m = {
        'jan': 1,
        'feb': 2,
        'mar': 3,
        'apr': 4,
        'may': 5,
        'jun': 6,
        'jul': 7,
        'aug': 8,
        'sep': 9,
        'oct': 10,
        'nov': 11,
        'dec': 12}
    s = string.strip()[:3].lower()
    try:
        out = m[s]
        return out
    except:
        raise ValueError('Not a month')


def Is_result_not_none(result):
    # verifica se o parametro recebido é diferente de None, caso for, então retorna True.
    if result != None:
        return True
    else:
        return False


def Is_tag_in_bank(TAG):
    # veririca atraves da query se a tag recebida está no banco de dados
    # essa verificação é feita somente para o pau nessa funcção onde se busca a area o fluido e o sequencial
    query = f"SELECT * FROM dbo.tb_pipe_father WHERE tb_pf_area='{TAG['area']}' AND tb_pf_fluid = '{TAG['fluid']}' AND " \
            f"tb_pf_sequential = '{TAG['sequential']}' AND tb_pf_type ='{TAG['type']}' "
    result = sqlserver_con.select_one(query)
    return Is_result_not_none(result)

def Is_tag_in_bank_change(TAG):
    # função para verificar se a tag mudou no banco
    # para verificar se a spec e o diametro mudou a função está comentada pois por hora está sem uso
    try:
        id_father = str(Select_id_father(TAG))
    except:
        return False
    query = f"SELECT * FROM dbo.tb_pipe_son WHERE tb_ps_diameter = '{TAG['diameter']}' AND tb_ps_spec= '{TAG['spec']}' AND tb_pf_id ={id_father} "
    result = sqlserver_con.select(query)
    return Is_result_not_none(result)

def Is_Ref_in_bank(TAG):
    # função para se verificar se a ref está no banco, serviria caso a ref fosse a do PDMS porém como ela mudou para
    # a TAG então essa função ficou em desuso
    query = f"SELECT * FROM dbo.tb_pipe_son WHERE tb_ps_ref = '{TAG['REF']}'"
    result = sqlserver_con.select(query)
    return Is_result_not_none(result)


def Update_tag(TAG):
    # função para atualizar o filho no banco aparentemente não é utilizada.
    id_father = Select_id_father(TAG)
    query = f"UPDATE dbo.tb_pipe_son SET tb_ps_diameter= '{TAG['diameter']}' ,tb_ps_spec= '{TAG['spec']}' WHERE tb_pf_id ={id_father} AND tb_ps_suffix = '{TAG['suffix']}'"
    sqlserver_con.insert(query)


def Is_status_valid(Status, Discipline_s, Client_s):
    # função para verificar se o status do PDMS é válido
    Id_client = Select_id_cliente(Client_s)

    if (Status[0:1] == 'P'):  # caso a primeira letra for P então eu sei que é um status normal do PDMS
        Status = Status[0:2]
    else:  # caso não for pode ser ou NOT CONTROLED ou EXISISTING PIPE mas caso for eu verifico isso no banco.
        Status = Status.upper()
    query = f"SELECT * FROM dbo.tb_status WHERE tb_st_work_status = '{Status}' AND tb_st_discipline = '{Discipline_s}' AND tb_cl_id = '{Id_client}'"
    result = sqlserver_con.select(query)
    return Is_result_not_none(result)


def Select_id_father(TAG):
    # a partir da TAG eu seleciono o ID do pai
    query = f"SELECT tb_pf_id FROM dbo.tb_pipe_father WHERE tb_pf_area= '{TAG['area']}' AND tb_pf_fluid = '{TAG['fluid']}' AND tb_pf_sequential = '{TAG['sequential']}' AND tb_pf_type ='{TAG['type']}' "
    return sqlserver_con.select_one(query)

def Select_id_son(TAG, id_pipe_father):
    # Seleciona do banco o id do filho
    query = f"SELECT tb_ps_id FROM dbo.tb_pipe_son WHERE tb_pf_id = {id_pipe_father} AND tb_ps_suffix = '{TAG['suffix']}'"
    result = sqlserver_con.select_one(query)
    return result


def Select_id_status(Status, Client_select, Dicipline_select):
    # seleciona o id da tabela tb_status referente ao status do pipe no pdms
    Id_client = str(Select_id_cliente(Client_select))
    query = f"SELECT tb_st_id FROM dbo.tb_status WHERE tb_st_work_status = '{Status.upper()}' AND  tb_cl_id = '{Id_client}' AND tb_st_discipline = '{Dicipline_select}'"
    return sqlserver_con.select_one(query)


def Select_id_cliente(Name_Client):
    # Seleciona o id do cliente, já existe uma tabela na intranet que tem essa informação, porém por hora isso resolve.
    query = f"SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = '{Name_Client}'"
    result = sqlserver_con.select_one(query)
    return result


def Insert_father(TAG):
    # Seleciona-se o id da lista de linhas que corresponde ao pipe do PDMS e por fim se insere o pipe_father no banco de dados
    Id_list_pipe = Select_id_list_pipe(TAG['area'], TAG['fluid'], TAG['sequential'])
    if Id_list_pipe == None:
        query = f"INSERT INTO dbo.tb_pipe_father VALUES(NULL, '{TAG['area']}', '{TAG['fluid']}' ,'{TAG['sequential']}', '{TAG['type']}')"
    else:
        query = f"INSERT INTO dbo.tb_pipe_father VALUES({Id_list_pipe}, '{TAG['area']}', '{TAG['fluid']}' ,'{TAG['sequential']}', '{TAG['type']}')"
    sqlserver_con.insert(query)


def Insert_son(TAG, A1_NUM):
    # função para se inserir no banco de dados o pipe_son, status_pipe_son é uma variavel do banco que serve para
    # se pegar quais os pipes estavam no ultimo report de forma facilitada.
    status_pipe_son = 1
    id_pipe_father = Select_id_father(TAG)
    query = f"INSERT INTO dbo.tb_pipe_son VALUES( {id_pipe_father}, {status_pipe_son}, '{TAG[REF]}', '{TAG['diameter']}','{TAG['spec']}','{TAG['suffix']}','{A1_NUM}')"
    sqlserver_con.insert(query)


def Insert_son_time(TAG, Client_S, Dicipline_S):
    # Função para inserir no banco de dados, na tabela tb_pipe_son_time,  o status do pipe e a data do report
    try:
        id_pipe_father = Select_id_father(TAG)
        id_pipe_son = Select_id_son(TAG, id_pipe_father)
        id_status = Select_id_status(TAG['status'], Client_S, Dicipline_S)
        query = f"INSERT INTO dbo.tb_pipe_son_time VALUES({id_pipe_son},{id_status}, CAST('{str(TAG['timestamp']).replace(' ','T')}' AS DATETIME), '{TAG['name']}')"
        sqlserver_con.insert(query)
    except pyodbc.IntegrityError:
        return


def put_DB(TAG, A1_NUM, Dicipline_S, Client_S):
    # Função para se fazer a primeira inserção no banco de dados, onde se faz a inserção em conjunto  do pipe_father, pipe_son e pipe_son_time
    # try:
    Insert_father(TAG)
    Insert_son(TAG, A1_NUM)
    Insert_son_time(TAG, Client_S, Dicipline_S)
    # except:
    return


def Is_son_in_bank(TAG):
    # Verifica se o pipe_son está na tabela a partir de uma tag recebida.

    if(Is_tag_in_bank(TAG)):
        id_pipe_father = Select_id_father(TAG)
    else:
        return False

    query = f"SELECT tb_ps_id FROM dbo.tb_pipe_son WHERE tb_pf_id = {id_pipe_father} AND tb_ps_suffix = '{TAG['suffix']}'"
    result = sqlserver_con.select_one(query)
    return Is_result_not_none(result)


def Insert_arc_in_bank(Name_str):
    # Insere o nome do arquivo de report no banco de dados para não reinserir novamente.
    query = f"INSERT INTO dbo.tb_name_arc VALUES('{Name_str}')"
    sqlserver_con.insert(query)


def Is_arc_in_bank(Name_str):
    # Verifica se o report já foi inserido no banco de dados.
    query = f"SELECT tb_na_id FROM dbo.tb_name_arc WHERE tb_na_name = '{Name_str}'"
    result = sqlserver_con.select_one(query)
    return Is_result_not_none(result)


def Update_status_pipe_zero():
    # atualiza no começo de todas as inserções o status do pipe_son que é um status para saber se a linha estava no ultimo report inserido. Atualiza todos os dados para zero.
    query = "UPDATE dbo.tb_pipe_son SET tb_ps_status = 0 WHERE tb_ps_status=1"
    sqlserver_con.insert(query)


def Update_status_pipe_one(TAG):
    # Insere 1 no status do pipe son da tag que foi inserida.
    id_son = Select_id_son(TAG, Select_id_father(TAG))
    query = f"UPDATE dbo.tb_pipe_son SET tb_ps_status= 1 WHERE tb_ps_id = {id_son}"
    sqlserver_con.insert(query)


def Update_son(TAG, N_A1):
    # atualiza as informações de numero do documento, diametro e spec das linhas caso elas mudem.
    id_father = Select_id_father(TAG)
    id_son = Select_id_son(TAG, id_father)
    query = f"UPDATE dbo.tb_pipe_son SET tb_ps_doc_numb= '{N_A1}',tb_ps_diameter = '{TAG['diameter']}', tb_ps_spec = '{TAG['spec']}' WHERE tb_ps_id = {id_son}"
    sqlserver_con.insert(query)


def arc_error_report(Name_arc, string):
    # insere no banco de dados o nome do arquivo do report para não haver inserções duplas.
    try:
        arc = open(dirt_log + Name_arc + ".txt", 'x')
    except:
        arc = open(dirt_log + Name_arc + ".txt", 'a')
    arc.write(string + "\n")
    arc.close()


def initials_To_name(initials, last_user):
    # no report do PDMS só ha inicias dos nomes, foi criado uma função para pegar as inicias que estão no banco da intranet
    # e converter elas em nome, caso não consiga se encontrar essas iniciais então se insere no banco de dados o ultimo usuário a modificar a linha
    try:
        name = names_dict[initials]
        return name
    except KeyError:
        my_sql_con.execute("USE db_intranet")
        query = f"SELECT tb_cg_nome FROM tb_cadastro_geral WHERE tb_cg_iniciais = '{initials}' AND tb_cg_exibir = 'sim'"
        name = my_sql_con.select_one(query)
        if (name == None):
            query = f"SELECT tb_cg_nome FROM tb_cadastro_geral WHERE tb_cg_email = '{last_user}@a1.ind.br'"
            name = my_sql_con.select_one(query)
            if (name == None):
                return last_user
            else:
                names_dict.update({initials: name})
                return name
        else:
            names_dict.update({initials: name})
            return name


def Select_id_list_pipe(area, fluid, sequential):
    # seleciona o id da tabela list_pipe a partir da area do fluido e do sequencial.
    query = "SELECT tb_lp_id FROM dbo.tb_list_pipe WHERE tb_lp_tag_pipe LIKE " + "\'" + area + "-" + fluid + "-" + sequential + "%" + "\'"
    return sqlserver_con.select_one(query)


def Select_id_from_os(Num_os):
    # seleciona na tabela da intranet o id que corresponde ao numero da os para se associas a os à tabela list_pipe
    my_sql_con.execute("USE db_intranet")
    query = "SELECT tb_os_id FROM tb_os WHERE tb_os_num_os = " + str(Num_os)
    return my_sql_con.select_one(query)


def Insert_List_TAG(Num_os, Row):
    # função para inserir as informações na lista de linhas.
    try:
        query = f"INSERT INTO dbo.tb_list_pipe VALUES({Num_os}, '{Row[PID_NO]}', '{Row[POSITION_NR]}', " \
                f"'{Row[MATERIAL]}', '{Row[PRESSURE_OPER]}', '{Row[TEMPERATURE_OPER]}', '{Row[TYPE]}') "
        sqlserver_con.insert(query)
    except pyodbc.IntegrityError:
        return

def Select_id_Status_flex(Status_info):
    # Função para selecionar o status da flexibilidade a partir da nomenclatura desse status.
    try:
        query = f"SELECT tb_ssf_id FROM dbo.tb_status_system_flex WHERE tb_ssf_advance = '{Status_info}'"
        return sqlserver_con.select_one(query)
    except:
        return 0


def line_2_tag(TAG_STR, Name, arc, status, date):
    # Função para converter uma TAG string em um dicionario
    try:
        Tag_split = TAG_STR.split('-')  # aqui splita a linha
        info_campos = len(Tag_split)
    except AttributeError:
        arc_error_report(arc.split('.')[0],
                         TAG_STR + "/TAG inválido")  # se der algum erro no split eu nem continuo e coloco o erro em um log local
        return None
    TAG = TAG_GLOBAL.copy()

    have_T = False
    if (info_campos >= 5):  # tipo de tubulação, se o resultado do split der um len() maior ou igual a 5 eu sei que ele é válido
        for index in Tag_split:
            if (index == 'T'):
                have_T = True

        if (have_T):  # para linhas que tenham o T
            if (info_campos == 5):
                return None
            position_diameter = 4
            position_spec = 5
            i = 6
            TAG['type'] = 'T'
        else:  # se o resultado do split der um len() maior do que 5 então a tag é uma tag normal
            position_diameter = 3
            position_spec = 4
            i = 5
            TAG['type'] = ''
        try:
            # nesse try ey tento somente converter a area e o sequencia da tag, caso der algum erro na conversão então eu sei que a tag tem algum problema
            area = int(Tag_split[position_area][1:])
            sequential = int(Tag_split[position_sequential])
        except:
            arc_error_report(arc.split('.')[0], TAG_STR + "/ TAG inválido")
            return None

        if (
                status != None):  # se o status for diferente de None eu verifico pela função Is_status_valid se o status é valido
            if (Is_status_valid(status, Dicipline, Client) == False):
                arc_error_report(arc.split('.')[0], TAG_STR + "/Status Inválido")
                return None
        # coloco no dicionário as informações referentes a area e ao fluido.
        TAG['area'] = Tag_split[position_area][1:]
        TAG['fluid'] = Tag_split[position_fluid]

        if (len(TAG['fluid']) > 3):  # se o fluido não tiver um tamanho de até 3 caracteres então o tag não é válido
            arc_error_report(arc.split('.')[0], TAG_STR + "/ Fluido inválido")
            return None

        # coloco no dicionário as informações de sequencial, diametro e spec.
        TAG['sequential'] = Tag_split[position_sequential]
        TAG['diameter'] = Tag_split[position_diameter]
        TAG['spec'] = Tag_split[position_spec]

        if (len(TAG['spec']) > 10):  # se a spec for maior do que 10 caracteres então a tag é inválida
            arc_error_report(arc.split('.')[0], TAG_STR + "/ Spec Inválida")
            return None
        if (len(TAG['sequential']) != 4):
            return None

        TAG['timestamp'] = date
        TAG['name'] = Name

        if (status != None):  # se a primeira letra for P eu pego os 2 primeiros caracteres, caso o contrário eu pego a string inteira
            if (status[0:1] == 'P'):
                TAG['status'] = status[0:2]
            else:
                TAG['status'] = status

        SUFIX = str()

        # eu junto todos os sufixos em um aglomerado só, caso não tenha sufixo eu coloco um #$# para diferenciar
        while i < info_campos:
            SUFIX += Tag_split[i]
            i += 1
        if (SUFIX != ''):
            TAG['suffix'] = SUFIX
        else:
            TAG['suffix'] = '&#&'

        if (len(TAG['suffix']) > 10):
            arc_error_report(arc.split('.')[0], TAG_STR + "/sufixo inválido")
            return None
        return TAG
    else:
        arc_error_report(arc.split('.')[0], TAG_STR + "/TAG inválida")
        return None


def Insert_line_flex(id_son, line_in_flex, id_sys_flex):
    # insiro na tabela da line_flex da flexibilidade as informações.
    query = f"INSERT INTO dbo.tb_line_flex VALUES( {id_sys_flex}, {id_son}, '{line_in_flex}')"
    sqlserver_con.insert(query)


def Select_line_flex(line_in_flex):
    # Seleciona da tabela lineflex o id referente ao tb_lf_line_name passado por parametro.
    query = f"SELECT tb_lf_id FROM dbo.tb_line_flex WHERE tb_lf_line_name = '{line_in_flex}'"
    return sqlserver_con.select_one(query)


def Insert_system_flex(sys_flex_name, des_temp, oper_temp, des_pres, oper_pres, test_pres, remark):
    # insere na tabela tb_system_flex as informações da flexibilidade
    query = f"INSERT INTO dbo.tb_system_flex (tb_sf_name, tb_sf_design_temperature, tb_sf_operation_temperature," \
            f"tb_sf_design_pressure, tb_sf_operation_pressure, tb_sf_test_pressure, tb_sf_remark) VALUES ('{sys_flex_name}', '{des_temp}', " \
            f"'{oper_temp}', '{des_pres}','{oper_pres}','{test_pres}','{remark}')"
    sqlserver_con.insert(query)


def Select_system_flex(sys_flex_name):
    # seleciona o id do sistema de flexibilidade
    query = f"SELECT tb_sf_id FROM dbo.tb_system_flex WHERE tb_sf_name = '{sys_flex_name}'"
    return sqlserver_con.select_one(query)

def Insert_work_system_flex(id_sys_flex, total_lines, calc_lines, project, resp_model, resp_analyse, obs, D_F1, D_F2,
                            D_F3, D_F4, Rework):
    # insere as informações na tabela work_system_flex.
    query = "INSERT INTO dbo.tb_work_system_flex (tb_sf_id, tb_wsf_total_lines, tb_wsf_calc_lines, tb_wsf_project, " \
            "tb_wsf_resp_model, tb_wsf_resp_analyze, tb_wsf_observ, tb_wsf_release_f1, tb_wsf_analyzing_f2, tb_wsf_calculating_f3, tb_wsf_adjusting_f4, tb_wsf_rework) VALUES " \
            "( {}, {}, {}, '{}','{}','{}','{}','{}', '{}','{}','{}','{}')".format(str(id_sys_flex),
                                                                                                str(total_lines),
                                                                                                str(calc_lines),
                                                                                                str(project),
                                                                                                str(resp_model),
                                                                                                str(resp_analyse),
                                                                                                str(obs), str(D_F1),
                                                                                                str(D_F2), str(D_F3),
                                                                                                str(D_F4), str(Rework))
    sqlserver_con.insert(query)

def Select_work_system_flex(id_sys_flex):
    # Seleciona o id da tabela worksystem_flex a partir do id da tabela do systema de flexibilidade.
    query = f"SELECT tb_wsf_id FROM dbo.tb_work_system_flex where tb_sf_id = '{id_sys_flex}'"
    return sqlserver_con.select_one(query)


def Insert_system_flex_time(id_status_sys_flex, id_sys_flex, timestemp):
    # insere o tempo de inserção do systema de flexibilidade no banco de dados"# CAST('{str(TAG['timestamp']).replace(' ','T')}' AS DATETIME)
    query = f"INSERT INTO dbo.tb_system_flex_time VALUES ( '{id_status_sys_flex}', '{id_sys_flex}', CAST('{str(timestemp).replace(' ','T')}' AS DATETIME))"
    sqlserver_con.insert(query)


def Insert_arrangement_flex(id_system_flex, type, cii, hyd, sus, exp, f1, notes):
    # insere o arrangement flex
    query = "INSERT INTO dbo.tb_arrangement_flex (tb_sf_id, tb_af_type, tb_af_cii, tb_af_hyd, tb_af_sus, tb_af_exp, " + \
            "tb_af_f1, tb_af_notes) VALUES ( '{}', '{}', '{}', '{}', '{}','{}', '{}','{}' )".format(
                str(id_system_flex),
                str(type), str(cii),
                str(hyd), str(sus),
                str(exp), str(f1),
                str(notes).replace(
                    "'", ''))
    sqlserver_con.insert(query)


def Select_arrangement_flex(id_system_flex):
    # seleciona o arrangement_flex
    query = f"SELECT tb_af_id FROM tb_arrangement_flex WHERE tb_sf_id = '{id_system_flex}'"
    return sqlserver_con.select_one(query)


def Update_system_flex(sys_flex_name, des_temp, oper_temp, des_pres, oper_pres, test_pres, remark):
    # atualiza o sistema de flexibilidade na tabela tb_system_flex
    query = "UPDATE dbo.tb_system_flex SET tb_sf_design_temperature = '{}',tb_sf_operation_temperature = '{}',tb_sf_design_pressure ='{}'," \
            "tb_sf_operation_pressure = '{}', tb_sf_test_pressure = '{}', tb_sf_remark = '{}' WHERE tb_sf_name = '{}'".format(
        str(des_temp), str(oper_temp), str(des_pres), str(oper_pres), str(test_pres), str(remark), sys_flex_name)

    sqlserver_con.insert(query)


def Update_work_system_flex(id_sys_flex, total_lines, calc_lines, project, resp_model, resp_analise, obs, f1_d, f2_d,
                            f3_d, f4_d, rework):
    # atualiza a tabela work_system_flex a partir do tb_sf_id
    query = "UPDATE dbo.tb_work_system_flex SET tb_wsf_total_lines = '{}', tb_wsf_calc_lines = '{}', tb_wsf_project = '{}', tb_wsf_resp_model = '{}', " \
            "tb_wsf_resp_analyze = '{}', tb_wsf_observ ='{}', tb_wsf_release_f1 = '{}', tb_wsf_analyzing_f2 = '{}', tb_wsf_calculating_f3 = '{}', " \
            "tb_wsf_adjusting_f4 = '{}', tb_wsf_rework = '{}' WHERE tb_sf_id = '{}' ".format(str(total_lines),
                                                                                             str(calc_lines),
                                                                                             str(project),
                                                                                             str(resp_model),
                                                                                             str(resp_analise),
                                                                                             str(obs),
                                                                                             str(f1_d), str(f2_d),
                                                                                             str(f3_d),
                                                                                             str(f4_d), str(rework),
                                                                                             str(id_sys_flex))
    sqlserver_con.insert(query)


def Update_arrangement_flex(id_system_flex, type, cii, hyd, sus, exp, f1, notes):
    # atualiza as informações de arrangement flex.
    query = "UPDATE dbo.tb_arrangement_flex SET tb_af_cii = '{}', tb_af_hyd = '{}', tb_af_sus ='{}', tb_af_exp = '{}', tb_af_f1 = '{}', tb_af_notes = '{}' WHERE tb_sf_id = '{}' and tb_af_type = '{}'".format(
        str(cii), str(hyd), str(sus), str(exp), str(f1), str(notes).replace("'", ''), str(id_system_flex), str(type))
    sqlserver_con.insert(query)

'''
def sqlserver_con.insert(query):
    # executa uma query de insert ou de update.
    cursor.execute(query)
    connection.commit()


def sqlserver_con.select(query):
    # executa queries de select para seleção unica.
    cursor.execute(query)
    result = cursor.fetchone()
    if (result == None):
        return result
    else:
        return result[0]

'''

def Insert_LMT_in_bank(id_son, andritz_code, description, un, dimension, total_qty, total_weight):
    # insere as informações na tabela do LMT
    query = "INSERT INTO dbo.tb_lmt (tb_ps_id, tb_lmt_andritz_code, tb_lmt_description, tb_lmt_un, tb_lmt_dimension, tb_lmt_total_qty, tb_lmt_total_weght) " + \
            "VALUES ( {}, '{}', '{}', '{}', '{}', '{}', '{}')".format(id_son,
                                                                              andritz_code,
                                                                              description, un,
                                                                              dimension,
                                                                              total_qty,
                                                                              total_weight)
    sqlserver_con.insert(query)


def Update_LMT_in_bank(id_son, andritz_code, description, un, dimension, total_qty, total_weight, id_lmt):
    # Atualiza as informações do lmt no banco de dados.
    query = "UPDATE dbo.tb_lmt SET tb_ps_id = {}, tb_lmt_andritz_code = '{}', tb_lmt_description = '{}', tb_lmt_un = '{}', tb_lmt_dimension = '{}', " \
            "tb_lmt_total_qty = '{}', tb_lmt_total_weght = '{}' WHERE tb_lmt_id = {}".format(id_son,
                                                                                             andritz_code,
                                                                                             description, un,
                                                                                             dimension,
                                                                                             total_qty,
                                                                                             total_weight,
                                                                                             id_lmt)
    sqlserver_con.insert(query)


def Select_id_lmt(id_son, andritz_code):
    # seleciona o id da tabela de lmt.
    query = "SELECT tb_lmt_id FROM dbo.tb_lmt WHERE tb_ps_id ='{}' and tb_lmt_andritz_code = '{}'".format(id_son,
                                                                                                      andritz_code)
    return sqlserver_con.select_one(query)


def Insert_greendocs_in_bank(id_pipe_son, rev_gd, num_doc, tag, gr_code, status, gd_act, date):
    # insere as informações na tabela do greendocs
    query = f"INSERT INTO dbo.tb_greendocs (tb_ps_id, tb_gd_rev, tb_gd_doc_num, tb_gd_tag, tb_gd_cod, tb_gd_status, tb_gd_acti, tb_gd_time_update) " \
            f"VALUES ({id_pipe_son}, '{rev_gd}', '{num_doc}', '{tag}', '{gr_code}', '{status}', '{gd_act}', '{date}')"
    sqlserver_con.insert(query)


def Update_greendocs_in_bank(id_pipe_son, rev_gd, num_doc, tag, gr_code, status, gd_act, date):
    # atualiza as informações na tabela do greendocs
    query = f"UPDATE dbo.tb_greendocs SET tb_ps_id = {id_pipe_son}, tb_gd_rev ='{rev_gd}', tb_gd_tag = '{tag}', tb_gd_cod = " \
            f"'{gr_code}', tb_gd_status ='{status}', tb_gd_acti = '{gd_act}', tb_gd_time_update = '{date}' WHERE tb_gd_doc_num = '{num_doc}'"
    sqlserver_con.insert(query)


def Insert_LMT(Row):
    # função recebe uma linha do LMT para inserção no banco
    andritz_code = Row[LMT_pg4_code]
    print(andritz_code)
    if(andritz_code=="CS412U0040A"):
        print("oi")
    TAG = line_2_tag("/" + Row[LMT_pg4_pipe], None, lmt, None, None)  # converte a linha em um dicionário.

    if (TAG == None):
        return
    # se a tag não está dentro dos padrões eu saio da função.

    if (Is_son_in_bank(TAG)):  # verifica se o pipe está no banco
        id_son = Select_id_son(TAG, Select_id_father(TAG))
        if(id_son==None):
            id_son='NULL'
        id_lmt = Select_id_lmt(id_son, andritz_code)
        if (id_lmt == None):  # se caso o pipe não esteja no LMT cadastrado no banco.
            # insere no banco
            Insert_LMT_in_bank(id_son, Row[LMT_pg4_code], Row[LMT_pg4_description], Row[LMT_pg4_un],
                               Row[LMT_pg4_dimensions], Row[LMT_pg4_total_qly], Row[LMT_pg4_total_weight])
        else:
            # caso o pipe esteja no LMT do banco eu faço um update
            Update_LMT_in_bank(id_son, Row[LMT_pg4_code], Row[LMT_pg4_description], Row[LMT_pg4_un],
                               Row[LMT_pg4_dimensions], Row[LMT_pg4_total_qly], Row[LMT_pg4_total_weight], id_lmt)

    else:  # se caso o pipe não esteja no banco então não faz sentido colocar isso no banco.
        arc_error_report(lmt.split('.')[0], str(Row[LMT_pg4_pipe]) + str(Row[LMT_pg4_code]))
def Round_value(value):
    try:
        return round(value,2)
    except:
        return 0

def Insert_list_flex(Row, date):

    print(Row[pg2_line], Row[pg2_system], sep='--')
    if (Row[pg2_line] == "3131-LBW-0002-T-8-15H20"):
        print("Oi")
    if (Row[pg2_line] == '3132-GNL-0013-T-6-15H20'):
        return
    #
    system = Row[pg2_system]
    design_temp = Round_value(Row[pg2_design_temp])
    oper_temp = Round_value(Row[pg2_oper_temp])
    design_press = Round_value(Row[pg2_design_press])
    oper_press = Round_value(Row[pg2_oper_press])
    test_press = Round_value(Row[pg2_test_press])
    remark = Row[pg2_remark]
    line = Row[pg2_line]

    id_status_system_flex = Select_id_Status_flex(
        Row[pg2_actual_status])  # verifica se o status do sistema na planilha da flexibilidade está no banco de dados
    if id_status_system_flex == None:  # se o id_status for None então o status é inválido
        id_status_system_flex = 0

    id_sys_flex = Select_system_flex(system)

    if (id_sys_flex == None):  # se não estiver ele insere na tabela sysflex
        Insert_system_flex(system, design_temp,oper_temp, design_press, oper_press
                           , test_press, remark)
        id_sys_flex = Select_system_flex(system)
    else:
        # atualiza o systema de flexiblidade caso ele estiver no banco
        Update_system_flex(system, design_temp, oper_temp, design_press,
                           oper_press, test_press, remark)
    # verificar futuramente se o conteúdo do banco e date tem uma diferença de pelo menos 1 dia.
    Insert_system_flex_time(id_status_system_flex, id_sys_flex, date)
    try:
        tag_str = line
        TAG = line_2_tag("/" + tag_str, None, flex_log, None, None)  # transforma a tag em um dicionário

        if (Is_tag_in_bank(TAG)):
            id_son = Select_id_son(TAG, Select_id_father(TAG))  # seleciona o id do pipe_son  e coloca nulo caso ele não estiver no banco ou não existir
        else:
            id_son = 'NULL'
    except TypeError:
        arc_error_report(log, line + "/ Tag com problema ou não faz parte das linhas")
        id_son = 'NULL'

    if (id_son == None):
        id_son = 'NULL'

    id_line_flex = Select_line_flex(line)
    if (id_line_flex == None):  # por fim eu insiro a linha na tabela line_flex.
        Insert_line_flex(id_son, line, id_sys_flex)


def insert_progres_flex(Row):
    # insere o arranjo da flexibilidade e o work da flexibilidade, ver a PG1 da planilha de flexibilidade
    if (str(Row[pg1_system]) == 'nan'):
        return
    if(Row[pg1_system] == 'S179A'):
        print("oi")
        pass
    print(Row[pg1_system])
    id_sys_flex = Select_system_flex(Row[pg1_system])
    if (id_sys_flex == None):
        return

    id_work_sys = Select_work_system_flex(id_sys_flex)

    if (id_work_sys == None):
        Insert_work_system_flex(id_sys_flex, int(Round_value(Row[pg1_total_lines])), int(Round_value(Row[pg1_calc_lines])), Row[pg1_project],
                                Row[pg1_resp_model], Row[pg1_resp_analise], Row[pg1_obs], Row[pg1_f1_d], Row[pg1_f2_d],
                                Row[pg1_f3_d], Row[pg1_f4_d], Row[pg1_rework])
    else:
        Update_work_system_flex(id_sys_flex, int(Round_value(Row[pg1_total_lines])), int(Round_value(Row[pg1_calc_lines])), Row[pg1_project],
                                Row[pg1_resp_model], Row[pg1_resp_analise], Row[pg1_obs], Row[pg1_f1_d], Row[pg1_f2_d],
                                Row[pg1_f3_d], Row[pg1_f4_d], Row[pg1_rework])

    id_arrangement_flex = Select_arrangement_flex(id_sys_flex)
    if (id_arrangement_flex == None):  # são dois arranjos o original (org) e o modificado (mdf)
        Insert_arrangement_flex(id_sys_flex, "org", Row[pg1_cii_o], Round_value(Row[pg1_hyd_o]),
                                Round_value(Row[pg1_sus_o]), Round_value(Row[pg1_exp_o]),
                                Round_value(Row[pg1_f1_o]), Round_value(Row[pg1_coment_o]))
        Insert_arrangement_flex(id_sys_flex, "mdf", Row[pg1_cii_m], Round_value(Row[pg1_hyd_m]),
                                Round_value(Row[pg1_sus_m]), Round_value(Row[pg1_exp_m]),
                                Round_value(Row[pg1_f1_m]), Round_value(Row[pg1_coment_m]))
    else:
        Update_arrangement_flex(id_sys_flex, "org", Row[pg1_cii_o], Round_value(Row[pg1_hyd_o]),
                                Round_value(Row[pg1_sus_o]), Round_value(Row[pg1_exp_o]),
                                Round_value(Row[pg1_f1_o]), Round_value(Row[pg1_coment_o]))
        Update_arrangement_flex(id_sys_flex, "mdf", Row[pg1_cii_m], Round_value(Row[pg1_hyd_m]),
                                Round_value(Row[pg1_sus_m]), Round_value(Row[pg1_exp_m]),
                                Round_value(Row[pg1_f1_m]), Round_value(Row[pg1_coment_m]))

def Importation_list():
    # função para importar a lista de linhas,
    dirt_ = "E:\\importacao\\"
    list_dir = os.listdir(dirt_)

    for arc in list_dir:
        df = pd.read_csv(dirt_ + arc, encoding='latin-1', sep=";", header=0, error_bad_lines=False)

        rows = df[[PID_NO, POSITION_NR, MATERIAL, PRESSURE_OPER, TEMPERATURE_OPER, TYPE]]
        id_os = Select_id_from_os(2121)

        for index, row in rows.iterrows():
            Insert_List_TAG(id_os, row.to_dict())
            if(row['TAG_PIPE']== '3141-ASC-0001-T-1-15H43'):
                print("OI")

            print(row['TAG_PIPE'])


def Importation_flex():
    # importa a lista de flexibilidade
    pagina_1 = 0
    pagina_2 = 1
    df = pd.ExcelFile(dir_planilha_flex)
    date = datetime.today().strftime('%Y-%m-%dT%H:%M:%S')

    Data_Frame = df.parse(pagina_2, None, skiprows=14, na_values=0)
    for index, row in Data_Frame.iterrows():
        Insert_list_flex(row, date)

    Data_Frame = df.parse(pagina_1, None, skiprows=12, na_values='-')
    for index, row in Data_Frame.iterrows():
        #print(row)
        insert_progres_flex(row)

def import_report():
    # função para importar os reports do PDM

    for arc in list_dirt_sort:  # pego a lista que foi ordenada la em cima e faço um for em cima dela
        try:
            item = arc.split('-')[0]  # faço um split no nome do arquivo para verificar a data que ele foi gerado
        except:
            continue
        if (item == 'RELATORIO_TUB') & (not Is_arc_in_bank(
                arc)):  # se o arquivo do report é de tubulação e ele ainda não foi inserido no banco então eu insiro
            Update_status_pipe_zero()  # Atualizo  o status de todos os status_pipe_son para zerar eles
            # seleciono a data do arquivo
            day = (arc.split('-')[-1]).split('.')[0]
            month = month_string_to_number(arc.split('-')[-2])
            year = arc.split('-')[-3]
            date = datetime(int(year), int(month), int(day), 0, 0, 0)
            date_initial = datetime(2020, 1, 3, 0, 0, 0)
            # se a data do repor for maior do que a data_inicial então ele insere.
            if (date > date_initial):
                print((dirt + "\\" + arc))  # "C:\Planejamento\RELATORIO_TUB-STAR-3-2020-Jan-7-.csv" RELATORIO_TUB-STAR-3-2020-Apr-1-

                df = pd.read_csv((dirt + "\\" + arc), encoding='latin-1', sep=";", header=0,
                                 error_bad_lines=False)
                try:
                    mat = df[[STATUS, LINE, N_ISO_A1, PERSON, LAST_USER,
                              REF]]  # seleciono so os campos que vou utilizar no arquivo
                    STT = STATUS
                except KeyError:
                    try:
                        mat = df[[STATUS_2, LINE, N_ISO_A1, PERSON, LAST_USER, REF]]
                        STT = STATUS_2
                    except KeyError:
                        try:
                            mat = df[[STATUS_3, LINE, N_ISO_A1, PERSON, LAST_USER, REF]]
                            STT = STATUS_3
                        except:
                            continue

                for index, row in mat.iterrows():

                    status = row[STT]  # seleciono o status
                    try:
                        N_A1 = str(row[N_ISO_A1].translate(
                            {ord(i): None for i in '\''}))  # função para tirar possiveis aspas que tenham
                    except AttributeError:
                        arc_error_report(arc.split('.')[0], "/Linha corrompida")
                        continue
                    # transforma a linha em um dicionário.
                    TAG = line_2_tag(row[LINE], initials_To_name(row[PERSON], row[LAST_USER]), arc, status, date)

                    if (row[LINE] == '/3123-PSV-1-3007/3123-PSV-1-3007-HOLD'):
                        print("oi")
                    # se caso a tag for nula continua
                    if (TAG == None):
                        continue

                    TAG[REF] = row[LINE]
                    print(row[LINE])
                    tag_in_bank = Is_tag_in_bank(TAG)
                    id_father = Select_id_father(TAG)
                    if (tag_in_bank == True):
                        if (Is_son_in_bank(TAG)):
                            Update_son(TAG, N_A1)
                        else:
                            Insert_son(TAG, N_A1)
                        Insert_son_time(TAG, Client, Dicipline)
                        Update_status_pipe_one(TAG)
                    else:
                        put_DB(TAG, N_A1, Dicipline, Client)

                    Update_status_pipe_one(TAG)

            Insert_arc_in_bank(arc)

def Import_lmt():
    # função para fazer o import do lmt
    dirt_ = "E:\\LMT\\LMT-30-11-2020.xlsx"
    df = pd.ExcelFile(dirt_)
    Data_Frame = df.parse(4, skiprows=10)
    for index, row in Data_Frame.iterrows():
        Insert_LMT(row)


def Select_list_son():
    # seleciona uma lista de todos as tags que estão no banco.
    query = "SELECT Son.tb_ps_id AS tb_ps_id, Son.tb_pf_id AS id_fahter,CONCAT(Father.tb_pf_area,'-', Father.tb_pf_fluid, " \
            "'-', Father.tb_pf_sequential,'-',Father.tb_pf_type,'-', Son.tb_ps_diameter,'-', Son.tb_ps_spec, '-', Son.tb_ps_suffix) AS tag, Son.tb_ps_doc_numb AS Num_a1  " \
            "FROM dbo.tb_pipe_son AS Son INNER JOIN dbo.tb_pipe_father AS Father ON Son.tb_pf_id = Father.tb_pf_id " \
            "WHERE Son.tb_ps_status = 1"
    return sqlserver_con.select(query)


def get_dict_from_bank(id_father, id_son, tag, a1_numero):
    # função para pegar as informaçõe do banco e transformar elas em uma dicionario
    dict_to_export = Export_list_dict.copy()
    dict_to_export['correspondente_pdms'] = tag
    dict_to_export['isometrico'] = a1_numero

    query = f"SELECT tb_lp_pid_no FROM dbo.tb_list_pipe WHERE tb_lp_id = (SELECT tb_lp_id AS id_list FROM tb_pipe_father WHERE " \
            f"tb_pf_id = {id_father})"  # query que seleciona o numero do fluxograma
    dict_to_export['pid_no'] = sqlserver_con.select_one(query)
    query = f"SELECT TOP(1) tb_pst_name AS nome, tb_pst_id AS id_pipe_son FROM tb_pipe_son_time WHERE tb_ps_id = {id_son} ORDER BY tb_pst_time_update DESC ;"
    # seleciona o nome da pessoa para se inserir no banco de dados
    name_and_id = sqlserver_con.select(query)
    if (name_and_id != None):
        name_and_id = name_and_id[0]
        dict_to_export['nome'] = name_and_id[0]
        id_son_time = name_and_id[1]
    else:
        id_son_time = None

    query = f"SELECT tb_st_work_status AS status_pdms FROM dbo.tb_status WHERE tb_st_id = (SELECT tb_st_id FROM tb_pipe_son_time " \
            f"WHERE tb_pst_id = {id_son_time}) "  # seleciona status do pdms
    dict_to_export['pdms_status'] = sqlserver_con.select_one(query)
    query = f"(SELECT tb_sf_id FROM dbo.tb_line_flex WHERE tb_ps_id = {id_son})"  # seleciona o id da tabela line_flex
    id_sys_flex = sqlserver_con.select_one(query)
    if (id_sys_flex == None):
        id_sys_flex = 0

    query = f"SELECT tb_sf_name FROM dbo.tb_system_flex WHERE tb_sf_id = {id_sys_flex}"  # seleciona o nome do sistema de flexibilidade
    dict_to_export['sistema_flex'] = sqlserver_con.select_one(query)
    query = f"SELECT TOP(1) tb_ssf_advance FROM dbo.tb_status_system_flex WHERE tb_ssf_id = (SELECT top(1) tb_ssf_id " \
            f"FROM dbo.tb_system_flex_time WHERE tb_sf_id ={id_sys_flex} ORDER BY tb_sft_time_update DESC) "

    dict_to_export['status_flex'] = sqlserver_con.select_one(query)  # seleciona o status do sistema de flexibilidade
    query = f"SELECT ROUND(sum(tb_lmt_total_weght),2) AS Peso_total FROM dbo.tb_lmt WHERE tb_ps_id = {id_son}"
    dict_to_export['peso'] = sqlserver_con.select_one(query)  # seleciona o peso relacionado ao LMT
    query = f"SELECT tb_gd_tag, tb_gd_status, tb_gd_cod, tb_gd_acti FROM dbo.tb_greendocs WHERE tb_gd_doc_num = '{a1_numero}'"

    list_greendocs = sqlserver_con.select(query)  # seleciona +

    if (list_greendocs != []):
        list_greendocs = list_greendocs[0]
        dict_to_export['tag_isometrico'] = list_greendocs[0]
        dict_to_export['status'] = list_greendocs[1]
        dict_to_export['gr_envio'] = list_greendocs[2]
        dict_to_export['atividade'] = list_greendocs[3]

    return dict_to_export

def Export_list():
    # crio uma planilha de exportação.
    list_ = Select_list_son()
    try:
        csv_file = open(dirt_export + name_arc_export, "r", newline="\n")  # trocar para with
        csv_file.close()
        csv_file = open(dirt_export + name_arc_export, "a", newline="\n")
        write = csv.DictWriter(csv_file, fieldnames=cabecalho_csv_export, delimiter=';')

    except:
        csv_file = open(dirt_export + name_arc_export, "a+", newline="\n")
        write = csv.DictWriter(csv_file, fieldnames=cabecalho_csv_export, delimiter=';')
        write.writeheader()

    for id_son, id_father, tag, a1_numero in list_:
        dict_to_export = get_dict_from_bank(id_father, id_son, tag, a1_numero)
        write.writerow(dict_to_export)

    csv_file.close()


def auth_gd():  # ESSA FUNÇÃO REALIZA A AUTENTICAÇÃO DO GREENDOCS
    # RETORNA UM FORMULÁRIO BASICAUTH ou sai da função caso o usuário não selecione corretamente um arquivo TXT com usuário e sehha
    gr_auth = 'login: api2@greendocs.net\nsenha: Greendocs@2020'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    return authen


def get_list_greendocs():
    tipo_item = "30024"  # Tipo item dos isométricos de projeto
    num_os = "2121"  # Os selecionada para os isométricos que se desejam obter
    campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{num_os}"'  # Campos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30020&idTipoItem=" + tipo_item + "&camposPesquisa={" + campos + "}&retornaMetadados=1"

    while True:
        try:
            r = get(url, auth=auth_gd())
            list_docs = [(x['TAG'], x['Nome_Documento'], x['NumeroRevisao'], x['Numero_do_cliente'],
                          x['GR_Referenciada'], x['Aprovacao'], x['NomeAtividade'], x['Entrega_realizada']) for x in
                         r.json()]  # Cria lista a partir do objeto json recebido
            # revs_gd = [rev[1] for rev in list_docs]  # Revisões do greendocs
            # docs_gd = [doc[2] for doc in list_docs]  # Nosmes do arquivo vindos do greendocs
            break  # Se n deu ruim, é porque deu boa
        except:
            pass  # Tenta de novo
    return list_docs


def Import_list_greendocs():
    # faz a importação para o banco a partir da api do greendocs.
    list_GD = get_list_greendocs()

    for tag, nome_doc, rev, num_client, cod_gr, status, atividade, Data_entrega in list_GD:
        if(tag == '3140-WSL-1000-T-1/2-15H28'):
            print("oi")
        TAG = line_2_tag("/" + tag, None, greendocs_log, None, None)
        print(Data_entrega)
        if (TAG == None):
            continue
        id_pipe_father = Select_id_father(TAG)
        try:
            date =datetime.strptime(Data_entrega, "%d/%m/%Y").strftime("%Y%m%d")
        except:
            continue
        if (id_pipe_father == None):
            id_pipe_son = "NULL"
        else:
            id_pipe_son = Select_id_son(TAG, id_pipe_father)

        if (id_pipe_son == None):
            id_pipe_son = "NULL"
        try:
            Insert_greendocs_in_bank(id_pipe_son, rev, nome_doc, tag, cod_gr, status, atividade, date)
        except pyodbc.IntegrityError:
            Update_greendocs_in_bank(id_pipe_son, rev, nome_doc, tag, cod_gr, status, atividade, date)


if (__name__ == "__main__"):
    #Importation_list()
    #import_report()
    #Import_lmt()
    #Importation_flex()
    #Import_list_greendocs()
    #Export_list()
    #query = "SELECT TOP(1) tb_ssf_advance FROM dbo.tb_status_system_flex WHERE tb_ssf_id = (SELECT top(1) tb_ssf_id FROM dbo.tb_system_flex_time WHERE tb_sf_id =5 ORDER BY tb_sft_time_update DESC)"
    pass
