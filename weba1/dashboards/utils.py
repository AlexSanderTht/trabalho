from datetime import datetime, date
#from a1hub.importation import Query, DB_CATRACA
from .defines import *
from a1hub.utils import Query
from collections import Counter
from e3d_info.models import TbSecao, TbProject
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


def apply_filters_e3d(date_initial, date_final, name, list_os):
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
    query = compile_full_query_catraca(name, list_os, date_initial, date_final, smaller_date)  # gera a query
    df_with_filters = q.select_all(query, data_frame=True)  # faz um df com o retorno da query
    no_df_with_filters = q.select_all(query)  # retorno da query sem df
    # execução da função que formatação de dados prontos para o retorno
    list_of_os = TbProject.objects.filter(pk__in=list_os)


    dict_return = format_datas_for_e3d(df_with_filters, no_df_with_filters)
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


def format_datas_for_e3d(df, no_df):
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
