from datetime import datetime, date

import pandas as pd

#from a1hub.importation import Query, DB_CATRACA
from .defines import *
from a1hub.utils import Query
from collections import Counter
from e3d_info.models import TbSecao, TbProject, TbPriceE3d
from intranet.models import TbCadastroGeral


def parse_str_datetime(date):
    """
    Função que transforma data separada por '-' em string para formato datetime
    param date: data em string
    """
    year, month, day = date.split('-')
    date_final = datetime(int(year), int(month), int(day))
    return date_final


def apply_filters(date_initial, date_final, name, catracas, eventos):
    """
    Função feita para criar a query e retornar o resultado em df para colocar esses dados na tabela do front end.
    param date_initial: data inicial para filtro
    param date_final: data final para filtro
    param name: lista de ids de pessoas selecionadas
    param catracas: lista de ids dos equipamentos selecionados
    return: dados gerados da função (format_datas_for_return)
    """
    q = Query('catraca')
    smaller_date = q.select_all(str_query_smaller_date)[index_first_element][index_first_element].date()  # menor data de contem no banco
    query = compile_full_query_catraca(name, catracas, date_initial, date_final, smaller_date)  # gera a query
    df_with_filters = q.select_all(query, data_frame=True)  # faz um df com o retorno da query
    no_df_with_filters = q.select_all(query)  # retorno da query sem df
    if eventos:  # se tiver opção de evento selecionada
        str_query_for_df = []
        for ev in eventos:  # percorre para criar condições na string de query para o dataframe
            str_query_for_df.append(f'TIPO == "{ev}"')
        query_for_df = (' | ').join(str_query_for_df)  # uni tudo com um pipe(or)
        df_with_filter_ev = df_with_filters.query(query_for_df)  # dataframezao com os filtros aplicados
        no_df_with_filters_ev = [tuple for tuple in no_df_with_filters if tuple[position_event_in_list] in eventos]  # filtrando na lista os eventos
        dict_return = format_datas_for_return(df_with_filter_ev, no_df_with_filters_ev)  # formata tudo e ja eras
        return dict_return
    else:
        # execução da função que formatação de dados prontos para o retorno
        dict_return = format_datas_for_return(df_with_filters, no_df_with_filters)
        return dict_return


def format_datas_for_return(df, no_df):
    """
    Formata os dados com a forma que o front end ja está setado como padrao pra preencher os dados, graficos, tabela e etc
    param df: Dataframe que é gerado pela query
    param no_df: mesma coisa que o dataframe so que no formato de lista
    return: Retorna um dicionario com o formato padrao q o front end utiliza pora pegar os dados
    """
    x_axis = []
    for dados in no_df:
        x_axis.append(dados[index_data])
    unique_datas = sorted(list(set(i[index_data] for i in no_df)))
    unique_catracas = sorted(list(set([i[index_desc_equip] for i in no_df])))

    # Dataframe para agrupar colunas e dropar dados duplicados

    dataframe_filter_column = df[['PES_NOME', 'EQPI_DESCRICAO', 'JUST_DATA']]
    drop_dataframe = dataframe_filter_column.drop_duplicates(subset=['PES_NOME', 'EQPI_DESCRICAO', 'JUST_DATA'])
    dataframe_filter_unique = drop_dataframe.groupby(['EQPI_DESCRICAO', 'JUST_DATA']).size().reset_index(
        name='count')

    # Dataframe monta estrutura de tabela portaria
    dataframe_tabela = list()
    for i, row in df[['DATA_HORA', 'TIPO', 'EQPI_DESCRICAO', 'PES_NOME']].iterrows():
        dataframe_tabela.append(dict(row))

    dict_of_labels = {catraca: [] for catraca in unique_catracas}

    for data in unique_datas:
        for catraca in unique_catracas:
            dataframe_result = dataframe_filter_unique.query(f"EQPI_DESCRICAO=='{catraca}' & JUST_DATA=='{data}'")
            if dataframe_result.empty:
                dict_of_labels[catraca].append(0)
            else:
                dict_of_labels[catraca].append(int(dataframe_result['count']))
    donut_count = {catraca: sum(dict_of_labels[catraca]) for catraca in dict_of_labels}
    """
    Estes List Comprehension filtra cada variáriavel e retorna somente o n° de itens
    quando p for igual a 'PORTARIA 01'     
    """
    catracas = {}
    date_updated = datetime.now().strftime('%d/%m/%Y, %H:%M:%S')
    catracas['PORTARIA 01'] = [donut_count[p] for p in donut_count if p == 'PORTARIA 01']
    catracas['PORTARIA 02'] = [donut_count[p] for p in donut_count if p == 'PORTARIA 02']
    catracas['PORTARIA 03'] = [donut_count[p] for p in donut_count if p == 'PORTARIA 03']
    catracas['REFEITORIO'] = [donut_count[p] for p in donut_count if p == 'REFEITORIO']
    catracas['RECEPCAO'] = [donut_count[p] for p in donut_count if p == 'RECEPCAO']
    catracas_selecteds = []
    # CRIA UMA LISTA DE TODAS AS CATRACAS SELECIONADAS NO FRONT END
    for keys in catracas:
        if len(catracas[keys]) > 0:
            catracas_selecteds.append(keys)

    data_distinta = list(Counter(x_axis))
    dict_return = {'couter_dados_data': dict_of_labels,
                   'data_distinta': data_distinta,
                   'quantidade_catraca_p1': catracas['PORTARIA 01'],
                   'quantidade_catraca_p2': catracas['PORTARIA 02'],
                   'quantidade_catraca_p3': catracas['PORTARIA 03'],
                   'quantidade_catraca_recep': catracas['RECEPCAO'],
                   'table_data': dataframe_tabela,
                   'dataframe_tabela': dataframe_tabela,
                   'quantidade_catraca_ref': catracas['REFEITORIO'],
                   'donut_count': donut_count,
                   'date_updated': date_updated,
                   'catracas_selecteds': catracas_selecteds
                   }
    return dict_return


def format_datas_for_e3d(filtered_records):
    """
    Formata os dados com a forma que o front end ja está setado como padrao pra preencher os dados, graficos,
    A contagem das licenças é feita de forma simples, por acesso e não pelo uso simultaneo de licenças, ou seja,
    apenas a abertura do programa por usuário é contabilizada, onde multiplos acessos do mesmo usuário não é
    contabilizado
     tabela e etc
    :param filtered_records: Filtro de TbSecao
    :return: dict() -> Retorna um dicionario com o formato padrao q o front end utiliza pora pegar os dados
    """

    records_list = list(filtered_records.values())
    # Vale observar que o queryset vindo de filtered_records é transformado em um dataframe, por isso que os nomes das
    # colunas são os mesmos nomes dos campos da tabela tb_secao
    df = pd.DataFrame(records_list)
    df['tb_sec_initial_date'] = pd.to_datetime(df['tb_sec_initial_datetime']).dt.date
    df = df.sort_values(by=['tb_sec_initial_datetime'])
    df.drop_duplicates(subset=['tb_sec_id_uid', 'tb_sec_id_prj_id', 'tb_sec_initial_date'], keep='first', inplace=True)

    q_result_cg = TbCadastroGeral.objects.filter(tb_cg_id_login__in=df['tb_sec_id_uid'])
    q_result_prj = TbProject.objects.filter(pk__in=df['tb_sec_id_prj_id'])

    for index, row in df.iterrows():
        uid_df = row['tb_sec_id_uid']
        prj_id = row['tb_sec_id_prj_id']

        for obj in q_result_cg:
            if uid_df == obj.tb_cg_id_login:
                df.at[index, 'tb_sec_id_uid'] = obj.tb_cg_nome
            elif (uid_df == uid_ldap_sea_system) or (uid_df == uid_ldap_test_account):
                df.at[index, 'tb_sec_id_uid'] = 'Sea Systems'

        for obj_prj in q_result_prj:
            if obj_prj.tb_prj_id == prj_id:
                df.at[index, 'tb_sec_id_prj_id'] = obj_prj.tb_prj_os

    set_os = set(df['tb_sec_id_prj_id'])
    dict_of_labels = {catraca: [] for catraca in set_os}
    # aqui é criado o contador para o criar o grafico de rosca
    donut_count = {catraca: int((df['tb_sec_id_prj_id'] == catraca).sum()) for catraca in dict_of_labels}

    df['tb_sec_initial_datetime'] = df['tb_sec_initial_datetime'].dt.strftime('%d-%m-%Y')
    dataframe_table = list()
    subset_df = df[['tb_sec_id_uid', 'tb_sec_id_prj_id', 'tb_sec_hn', 'tb_sec_initial_datetime']]
    # é criado um subset com as informações de tb_secao e se pega as colunas que serão uteis bem como se muda o nome
    # das colunas  para ficar melhor a interpretação delas
    subset_df = subset_df.rename(columns={'tb_sec_id_uid': 'PES_NOME', 'tb_sec_id_prj_id': 'TIPO',
                                          'tb_sec_hn': 'EQPI_DESCRICAO', 'tb_sec_initial_datetime': 'DATA_HORA'})

    for i, row in subset_df.iterrows():
        dataframe_table.append(dict(row))

    data_distinta = list(set(subset_df['DATA_HORA']))
    sorted_dates = sorted(data_distinta, key=lambda date: datetime.strptime(date, '%d-%m-%Y'))
    distinct_os = list(set(subset_df['TIPO']))
    dict_of_labels = dict()
    license_used = 0
    # aqui é feito a contagem do numero de acessos.
    for os_name in distinct_os:
        list_counter = list()
        for date_d in data_distinta:
            df_filter = subset_df.loc[subset_df['DATA_HORA'] == date_d].loc[subset_df['TIPO'] == os_name]
            list_counter.append(len(df_filter))
        license_used += sum(list_counter)
        dict_of_labels[os_name] = list_counter
    value_unit_licence = TbPriceE3d.objects.all()
    if value_unit_licence.exists():
        value_unit_licence = value_unit_licence[index_first_element].tb_p_e3d_valor
    else:
        value_unit_licence = 0
    dict_return = {
                   'couter_dados_data': dict_of_labels,
                   'data_distinta': sorted_dates,
                   'dataframe_tabela': dataframe_table,
                   'donut_count': donut_count,
                   'license_used': license_used,
                   'value_unit_licence': value_unit_licence
                   }
    return dict_return
