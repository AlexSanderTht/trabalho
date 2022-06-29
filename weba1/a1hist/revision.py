from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas, TbFuncoes, TbCgContrato
from msys.models import Eap, Proposta
from .models import *
import pandas as pd
import numpy as np
from .defines import *
from datetime import datetime, timedelta, date
from .utils import *
from celery import shared_task
from celery_progress.backend import ProgressRecorder


def building_columns_based_min_and_max_date_dfs(date_max, date_min):
    """
    Constroi as colunas de semanas baseadas na data maxima e minima
    param date_max: Data maxima em Datetime
    param date_min: Data minima em Datetime
    return name_columns_in_format_return: Lista com o nome das colunas da semanas formatado no padrão dos dataframes
    """
    range_datas = [i for i in pd.date_range(start=date_min, end=date_max)]
    range_datas.sort()
    name_columns_date_not_mon = [datetime.strptime(date.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%W")
                                 + "/" + datetime.strptime(date.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%Y")
                                 for date in range_datas if not datetime.strptime(date.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%W")=='00']
    unique_weeks_in_years = []
    for date_with_year in name_columns_date_not_mon:
        if not date_with_year in unique_weeks_in_years:
            unique_weeks_in_years.append(date_with_year)
    name_columns_in_format_return = [increment_month_in_date(date) for date in unique_weeks_in_years]
    return name_columns_in_format_return


def discover_max_and_min_date_in_dfs(df_old, df_selected):
    """
    Descobre a data maxima e minima dentro dos 2 dataframes
    param df_old: Dataframe da revisão anterior a selecionada
    param df_selected: Dataframe da revisão selecionada
    return: Dicionario dizendo a data maxima e a minima entre os 2 dataframes
    """
    date_min_in_df_old, date_min_in_df_selected = datetime(2070, 1, 12), datetime(2070, 1, 12)
    date_max_in_df_old, date_max_in_df_selected = datetime(2000, 1, 12), datetime(2000, 1, 12)
    for index, row in df_old.iterrows():
        date_min_format_dtime_in_old = datetime.strptime(row[column_data_inicio_df], "%d/%m/%Y")
        date_max_format_dtime_in_old = datetime.strptime(row[column_data_fim_df], "%d/%m/%Y")
        if date_min_format_dtime_in_old < date_min_in_df_old:
            date_min_in_df_old = date_min_format_dtime_in_old
        if date_max_format_dtime_in_old > date_max_in_df_old:
            date_max_in_df_old = date_max_format_dtime_in_old
    for index, row in df_selected.iterrows():
        date_min_format_dtime_in_selected = datetime.strptime(row[column_data_inicio_df], "%d/%m/%Y")
        date_max_format_dtime_in_selected = datetime.strptime(row[column_data_fim_df], "%d/%m/%Y")
        if date_min_format_dtime_in_selected < date_min_in_df_selected:
            date_min_in_df_selected = date_min_format_dtime_in_selected
        if date_max_format_dtime_in_selected > date_max_in_df_selected:
            date_max_in_df_selected = date_max_format_dtime_in_selected
    if date_min_in_df_old < date_min_in_df_selected:
        date_min_return = date_min_in_df_old
    else:
        date_min_return = date_min_in_df_selected
    if date_max_in_df_old > date_max_in_df_selected:
        date_max_return = date_max_in_df_old
    else:
        date_max_return = date_max_in_df_selected
    return {key_date_max_in_dfs: date_max_return, key_date_min_in_dfs: date_min_return}


def github_histogramas(data_revision):
    """
    Compara os dados do histograma atual com o da revisão antiga, toda essa comparação fica em um dataframe com os dados
    dizendo o que foi alterado, excluido, adicionado ou se manteve igual.
    param data_revision: Dicionario com número da OS e a revisão do histograma
    return: Dataframe com os status dentro de cada celula.
    """
    ObjHistSelected = TbHistogramas.objects.get(tb_hist_id_os=int(data_revision['OsNum']), tb_hist_rev=int(data_revision['RevHist']))
    ObjHistOld = TbHistogramas.objects.get(tb_hist_id_os=int(data_revision['OsNum']), tb_hist_rev=int(data_revision['RevHist']) - 1)
    df_hist_selected = dataframe_front([ObjHistSelected.pk], aloc_float=True)
    df_hist_old = dataframe_front([ObjHistOld.pk], aloc_float=True)
    dates_max_min = discover_max_and_min_date_in_dfs(df_hist_old, df_hist_selected)
    columns_dates_weeks = building_columns_based_min_and_max_date_dfs(dates_max_min[key_date_max_in_dfs], dates_max_min[key_date_min_in_dfs])
    structure_df_with_status = pd.DataFrame(columns=fixed_columns_df + columns_dates_weeks)
    df_selected_droped_line = pd.DataFrame({})
    for index, row in df_hist_old.iterrows():
        df_for_function = df_hist_selected
        if not df_selected_droped_line.empty:
            df_for_function = df_selected_droped_line
        new_row, df_selected_droped_line = row_whith_status_in_line_df_hist(row, df_for_function, columns_dates_weeks)
        structure_df_with_status = structure_df_with_status.append(new_row, ignore_index=True)
    if not df_selected_droped_line.empty:
        for index_row, row in df_selected_droped_line.iterrows():
            new_row = {col_name: [] for col_name in list(structure_df_with_status.columns)}
            for col in new_row:
                status = 'new'
                try:
                    if row[col] == '':
                        value_cell = '-'
                    else:
                        value_cell = row[col]
                except KeyError:
                    value_cell = '-'
                if type(value_cell) == float:
                    value_cell = str(round(value_cell * 100)) + '%'
                new_row[col].append(f'{status}, {value_cell}')
            structure_df_with_status = structure_df_with_status.append(pd.DataFrame(new_row))
    return structure_df_with_status


@shared_task(bind=True, name='a1hist.create_xlsx_comparing_reviews')
def create_xlsx_comparing_reviews(self, data_revision, debug=False):
    """
    Função que cria o arquivo excel no diretorio dentro da pasta htdocs/A1Hist/Comparing_Revs/"projeto sendo utilizado"
    param data_revision: Dicionario com 2 chaves -> 'OsNum': Id da OS na TbServiceOrder
                                                 -> 'RevHist': Revisão selecionada do histograma
    return: True
    """
    os_num = TbServiceOrder.objects.get(pk=data_revision['OsNum']).tb_so_num
    rev_num = data_revision['RevHist']
    if not debug:
        progress = ProgressRecorder(create_xlsx_comparing_reviews)
        progress.set_progress(1, 5, 'Preparando os diretorios')
    if not os.path.isdir(os.path.join(dir_path_htdocs, name_path_hist_in_htdocs)): # verifica se a pasta de histogramas ja ta criada, se não tiver ja cria
        create_path_hist()
    dir_path_hist = os.path.join(dir_path_htdocs, name_path_hist_in_htdocs)
    if not os.path.isdir(os.path.join(dir_path_hist, name_path_comparing_rev)):
        create_path_project(dir_path_hist, name_path_comparing_rev)
    dir_path_comparing_rev = os.path.join(dir_path_hist, name_path_comparing_rev)
    if not os.path.isdir(os.path.join(dir_path_comparing_rev, os_num)):
        create_path_project(dir_path_comparing_rev, os_num)
    dir_path_os_in_comparing_rev = os.path.join(dir_path_comparing_rev, os_num)
    if not debug:
        progress.set_progress(2, 5, 'Começando a manipular o arquivo excel')
    file_xlxs = adjust_columns_in_xlsx_default(file_default_xlsx)
    if not debug:
        progress.set_progress(3, 5, 'Fazendo comparações entre as revisões')
    df_comparing_reviews = github_histogramas(data_revision)
    if not debug:
        progress.set_progress(4, 5, 'Montando o arquivo excel')
    create_dates_columns(file_xlxs, list(df_comparing_reviews.columns))
    insert_content_file_xlsx_hist(df_comparing_reviews, file_xlxs)
    if not debug:
        progress.set_progress(5, 5, 'Finalizando ultimos detalhes')
    format_width_cells(file_xlxs)
    name_file_save = os.path.join(dir_path_os_in_comparing_rev, f'{os_num}_comp_rev_{str(rev_num)}_with_{str(rev_num-1)}.xlsx')
    file_xlxs.save(name_file_save)
    ObjHist = TbHistogramas.objects.get(tb_hist_id_os=data_revision['OsNum'], tb_hist_rev=rev_num)
    RegisterExcelViewComp = TbExcelView(tb_ex_vw_path=name_file_save, tb_ex_vw_rev=rev_num, tb_ex_vw_id_hist=ObjHist,
                                        tb_ex_vw_type_excel='COMP')
    RegisterExcelViewComp.save()
    return True


def row_whith_status_in_line_df_hist(row, df_hist_selected, columns_dates_week):
    """
    Funçãozinha que cria a linha com os status comparando histograma de revisão anterior com o selecionado.
    param row: Linha sendo percorrida do Dataframe da revisão anterior
    param df_hist_selected: Dataframe inteiro utilizado para fazer a pesquisa do nome e da eap para encontrar
    os dados respectivos a pessoa, sempre que encontrado e comparado remove a pessoa deste dataframe.
    param columns_dates_week: somente as colunas das semanas.
    return: A linha respectiva a pesquisa com o status em cada celula, Dataframe com a linha utilizada dropada
    """
    structure_row = {col_name: [] for col_name in fixed_columns_df + columns_dates_week}
    search_line_in_df_selected = df_hist_selected.query(f'NOME == "{row[column_name_df]}" & EAP == "{row[column_eap_df]}"')
    if search_line_in_df_selected.empty:
        for col in structure_row:
            try:
                value_cell = row[col]
            except KeyError:
                value_cell = None
            if not value_cell:
                value_cell = '-'
            if col in columns_dates_week:
                if type(value_cell) == float:
                    value_cell = str(round(value_cell * 100)) + '%'
            structure_row[col].append(f'old, {value_cell}')
        df_with_line_droped = df_hist_selected
    else:
        index_remove_line_in_df_selected = 0
        for index, row_searched in search_line_in_df_selected.iterrows():
            index_remove_line_in_df_selected = index
            for col_fix in fixed_columns_df[:index_date_inicio_in_columns_fixed]:
                value_cell = row[col_fix]
                status = 'same'
                structure_row[col_fix].append(f'{status}, {value_cell}')
            for col_dates in fixed_columns_df[index_date_inicio_in_columns_fixed:]:  # nesse bloco de for verifica
                # somente os status de data inicio e data fim
                value_cell = row[col_dates]
                status = 'same'
                if str(row_searched[col_dates]) != str(row[col_dates]):
                    value_cell = row_searched[col_dates]
                    status = 'updated'
                structure_row[col_dates].append(f'{status}, {value_cell}')
            for col_date_week in columns_dates_week:
                try:
                    value_col_date_week_old = row[col_date_week]
                    if value_col_date_week_old == '':
                        value_col_date_week_old = None
                except KeyError:
                    value_col_date_week_old = None
                try:
                    value_col_date_week_selected = row_searched[col_date_week]
                    if value_col_date_week_selected == '':
                        value_col_date_week_selected = None
                except KeyError:
                    value_col_date_week_selected = None
                value_cell = value_col_date_week_old
                if value_col_date_week_old and not value_col_date_week_selected:
                    status = 'old'
                elif not value_col_date_week_old and value_col_date_week_selected:
                    status = 'new'
                    value_cell = value_col_date_week_selected
                elif value_col_date_week_old and value_col_date_week_selected:
                    status = 'same'
                    if str(float(value_col_date_week_old)) != str(float(value_col_date_week_selected)):
                        status = 'updated'
                        value_cell = value_col_date_week_selected
                else:
                    status = 'same'
                if not value_cell:
                    value_cell = '-'
                if type(value_cell) == float:
                    value_cell = str(round(value_cell * 100)) + '%'
                structure_row[col_date_week].append(f'{status}, {value_cell}')
        df_with_line_droped = df_hist_selected.drop(index_remove_line_in_df_selected)
    return pd.DataFrame(structure_row), df_with_line_droped

