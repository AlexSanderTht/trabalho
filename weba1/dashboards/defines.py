from datetime import datetime
index_nome_pessoa = 0
index_catraca_ip = 1
index_desc_equip = 2
index_equip_numero = 3
index_est_descricao = 4
index_tipo = 5
index_data_full = 6
index_data = 7
index_dia = 8
index_mes = 9
index_ano = 10
index_hora = 11
index_primeiro = 0
index_ultimo = 11
position_event_in_list = 5

# Variáveis Globais de consulta ao banco de catracas
sql_select_from_catraca = '''
                    SELECT
                        UPPER(PES.PES_NOME) AS PES_NOME,
                        CONCAT(SUBSTRING(EQP.EQPI_DESCRICAO, 9,11),' - ', EQP.EQPI_IP) AS CATRACA_IP,
                        SUBSTRING(EQP.EQPI_DESCRICAO, 9,11) AS EQPI_DESCRICAO,
                        CRED.EQPI_NUMERO,
                        EST.EST_DESCRICAO,
                        CASE
                            WHEN CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) >= '05:00' AND CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) <= '08:15' AND CRED.EQPI_NUMERO = 1 THEN 'CAFÉ'
                            WHEN CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) >= '10:00' AND CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) <= '13:30' AND CRED.EQPI_NUMERO = 1 THEN 'ALMOÇO'
                            WHEN CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) >= '18:00' AND CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108) <= '20:00' AND CRED.EQPI_NUMERO = 1 THEN 'JANTAR'
                            ELSE 'ENTRADA/SAIDA'
                        END AS TIPO,
                        CONCAT(CONVERT(VARCHAR(10),CRED.MOV_DATAHORA, 103),' ', CONVERT(VARCHAR(5),CRED.MOV_DATAHORA, 108)) AS DATA_HORA,
                        REPLACE(CONVERT(VARCHAR(10),CRED.MOV_DATAHORA, 103),' ','') as JUST_DATA
                        FROM LOG_CREDENCIAL AS CRED
                    INNER JOIN PESSOAS AS PES ON CRED.PES_NUMERO=PES.PES_NUMERO
                    INNER JOIN EQUIPAMENTOS AS EQP ON CRED.EQPI_NUMERO=EQP.EQPI_NUMERO
                    INNER JOIN ESTRUTURA AS EST ON PES.EST_NUMERO=EST.EST_NUMERO'''# Consulta Inicial sem condição(where)
sql_catraca_data_one_mounths = '''
                MOV_DATAHORA >= CONCAT(YEAR(DATEADD(MONTH, -2, GETDATE())),'-',MONTH(DATEADD(MONTH, -2, GETDATE())), '-01')
                '''# Condição para trazer apenas os últimos 3 meses na tabela
sql_where_pessoas_db_catraca = '''
                AND (PES.PES_NOME LIKE '%VINICIUS VAZ%' OR PES.PES_NOME LIKE '%DOGLAS%' OR PES.PES_NOME LIKE '%RAMON SOERES%') AND CONVERT(VARCHAR(10),CRED.MOV_DATAHORA, 103) LIKE '%01/2022%'
                ORDER BY CRED.MOV_DATAHORA, PES.PES_NOME, SUBSTRING(EQP.EQPI_DESCRICAO, 9,11)
                '''# Condição para trazer apenas pessoas filtradas

sql_and = ''' AND '''

sql_filtro_pessoas_catraca = """
                PES.PES_NUMERO IN( %s ) 
                """
sql_filtro_equipamento_catraca = """
                EQP.EQPI_NUMERO IN( %s ) 
                """
sql_where = """ WHERE """

str_query_all_persons = 'select PES_NUMERO, UPPER(PES_NOME) from PESSOAS'

str_query_all_equips = 'select EQPI_NUMERO, EQPI_DESCRICAO from EQUIPAMENTOS'

str_query_smaller_date = 'select TOP 1 MOV_DATAHORA from LOG_CREDENCIAL order by MOV_DATAHORA '

def compile_query_list(list_data: list, query_to_fill: str):
    string_data = ','
    query_str = str()
    if list_data:
        list_data = [f"'{data}'" for data in list_data]
        string_data = string_data.join(list_data)
        query_str = query_to_fill % string_data
    return query_str


def compile_query_value(data, query_to_fill):
    query_str = str()
    if data:
        data = f"'{data}'"
        query_str = query_to_fill % data
    return query_str

def compile_query_data(date_initial, date_final, smaller_date):
    """
       Função usada pra gente condicionamento de datas.
       param date_initial: Data de inicio selecionada no front end
       param date_final: Data final selecionada no front end
       param smaller_date: Menor data encontrada no banco
       return: Uma parte da query com o condicionamento das datas
       """
    query = ''
    if date_initial and not date_final:
        query = f"""(CRED.MOV_DATAHORA between '{date_initial.strftime('%Y-%m-%d')}' and '{datetime.now().strftime('%Y-%m-%d')}')"""
    elif not date_initial and date_final:
        query = f"""(CRED.MOV_DATAHORA between '{str(smaller_date)}' and '{datetime.now().strftime('%Y-%m-%d')}')"""
    elif date_initial and date_final:
        if date_initial == date_final:
            query = f"""(CONVERT(VARCHAR(10),CRED.MOV_DATAHORA, 120) = '{date_initial.strftime('%Y-%m-%d')}')"""
        else:
            query = f"""(CRED.MOV_DATAHORA between '{date_initial.strftime('%Y-%m-%d')}' and '{datetime.now().strftime('%Y-%m-%d')}')"""
    return query

def compile_query_catraca_pessoas(list_pessoas: list):
    return compile_query_list(list_pessoas, sql_filtro_pessoas_catraca)

def compile_query_catraca_equipamento(list_equipamentos: list):
    return compile_query_list(list_equipamentos, sql_filtro_equipamento_catraca)

def compile_query_dates(date_initial, date_final, smaller_date):
    return compile_query_data(date_initial, date_final, smaller_date)

def compile_full_query_catraca(list_pessoas: list, list_equips: list, date_initial, date_final, smaller_data):
    """
    Função que cria a query de pesquisa de acordo com os filtros selecionados no front end.
    param list_pessoas: Ids das pessoas selecionadas
    param list_equips: Ids das catracas selecionadas
    param date_initial: data inicial
    param date_final: data final
    param smaller_data: menor data pertencente no banco.
    return query_full: Query prontinha só executar
    """
    where_pessoa = compile_query_catraca_pessoas(list_pessoas)  # string com uma parte da query relacionada as pessoas
    where_equip = compile_query_catraca_equipamento(list_equips)  # string com uma parte da query relacionada aos equipamentos
    where_date = compile_query_dates(date_initial, date_final, smaller_data)  # string com uma parte da query relacionada as datas
    list_where = list()
    # adiciona as strings em uma lista
    if where_pessoa:
        list_where.append(where_pessoa)
    if where_equip:
        list_where.append(where_equip)
    if where_date:
        list_where.append(where_date)
    query_full = str()
    query_full += sql_select_from_catraca  # adiciona a query geral
    query_full += sql_where  # coloca a condição where
    if not list_where:  # se não tiver nenhum filtro pesquisa todos os dados de 1 mes atras
        query_full += sql_catraca_data_one_mounths
    else:  # se tiver algum filtro junta tudo com o join por 'AND'
        where_full = sql_and.join(list_where)
        query_full += where_full

    return query_full

index_first_element = 0
index_second_element = 1
uid_ldap_sea_system = 65503
uid_ldap_test_account = 30214
