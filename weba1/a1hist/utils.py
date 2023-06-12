from a1hub.models import TbServiceOrder, TbPerson
from a1hub.utils import save_task_user_id
from intranet.models import TbAreas, TbFuncoes, TbCgContrato, TbCadastroGeral
from msys.models import Eap, Proposta, OsPf
from geral.aniv import month_to_string
from celery import shared_task
from celery_progress.backend import ProgressRecorder
import pandas as pd
import numpy as np
from .models import *
from .defines import *
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta
import openpyxl
import os
import shutil


def cadastro_log(id_projeto, id_login):
    """
    Função dedicada ao registro de inserções e alterações de dados.
    """
    status = [i for i in TbHistogramas.objects.filter(tb_hist_id_os=id_projeto)]
    name_person = TbPerson.objects.filter(tb_per_id=id_login.pk)
    id_hist = [j for j in TbHistogramas.objects.filter(tb_hist_id_os=id_projeto)]
    obj_log = TbLogHistogramas(tb_log_id_hist=id_hist[-1],
                               tb_log_id_per=name_person[0],
                               tb_log_status=status[-1].tb_hist_status)
    obj_log.save()


def cadastra_alocacao_a1sys(idhist):
    person_week = pd.DataFrame({(
        j.tb_so_id_os,
        k.tb_load_id_cg.tb_per_id_cg,
        k.tb_load_id_eap.eap_item,
        datetime(k.tb_load_year, 1, 1).date() + relativedelta(weeks=+k.tb_load_week),
        k.tb_load_aloc * 100)
        for i in TbHistogramas.objects.filter(tb_hist_id=idhist)
        for j in TbServiceOrder.objects.filter(tb_so_id=i.tb_hist_id_os.tb_so_id)
        for k in TbLoadPersonWeek.objects.filter(tb_load_id_hist=i.tb_hist_id)})

    person_week.set_axis(['ID_OS', 'ID_CG', 'ID_EAP', 'DATA', 'ALOC'],
                         axis=1, inplace=True)  # Atribui nome as colunas.

    sorted_person = person_week.sort_values(by=['ID_CG', 'DATA'])  # Ordena DF pelas colunas 'ID_CG' e 'DATA'.
    sorted_person['INICIO'] = sorted_person.groupby(['ID_OS', 'ID_CG', 'ID_EAP', 'ALOC'])['DATA'].transform('min')  # Agrupa colunas pela data de início.
    sorted_person['FIM'] = sorted_person.groupby(['ID_OS', 'ID_CG', 'ID_EAP', 'ALOC'])['DATA'].transform('max')  # Agrupa colunas pela última data.
    df_accurate = sorted_person.drop(['DATA'], axis=1)  # Remove a coluna data do Dataframe.
    df_accurate = df_accurate.drop_duplicates(['ID_OS', 'ID_CG', 'ID_EAP', 'ALOC', 'INICIO', 'FIM'])  # remove as duplicatas.

    for index, row in df_accurate.iterrows():
        obj_a1sys = OsPf(os_pf_id_os=row[0], os_pf_id_cg=row[1],
                         eap_item=row[2], os_pf_inicio=row[4],
                         os_pf_termino=row[5], os_pf_alocacao=row[3])
        obj_a1sys.save()


def revision_from_xlsx(os,rev,type_excel):
    """
    Percorre os histogramas no banco, encontra o caminho do arquivo
    e cria o dataframe comparativo das revisões através do arquivo excel
    """
    histograma = [i.pk
                  for j in TbServiceOrder.objects.filter(tb_so_num=os)
                  for i in TbHistogramas.objects.filter(tb_hist_id_os=j.pk, tb_hist_rev=rev)]
    list_hist = [j for j in TbExcelView.objects.filter(tb_ex_vw_id_hist=histograma[0],tb_ex_vw_type_excel=type_excel)] #lista todas as revisões
    dir_path = list_hist[-1].tb_ex_vw_path #pega a ultima revisão do arquivo
    df_excel = pd.read_excel(dir_path, sheet_name="Histograma %", header=7) #pega o corpo do arquivo a partir da 7° linha
    df_unnamed = df_excel[df_excel.columns.drop(list(df_excel.filter(regex='Unnamed')))]
    df_result = df_unnamed.applymap(lambda x: tuple(str(x).split(',')))

    return df_result


def head_revision_from_xlsx(os,rev,type_excel):
    """
    Percorre os histogramas no banco, encontra o caminho do arquivo
    e cria o cabeçalho das primeiras 4 linhas do dataframe comparativo através do arquivo excel
    """
    histograma = [i.pk
                  for j in TbServiceOrder.objects.filter(tb_so_num=os)
                  for i in TbHistogramas.objects.filter(tb_hist_id_os=j.pk, tb_hist_rev=rev)]
    list_hist = [j for j in TbExcelView.objects.filter(tb_ex_vw_id_hist=histograma[0],
                                                       tb_ex_vw_type_excel=type_excel)]
    dir_path = list_hist[-1].tb_ex_vw_path  # pega a ultima revisão do arquivo
    df_excel = pd.read_excel(dir_path, sheet_name="Histograma %").dropna(axis=1, how='all')
    head_df = df_excel.loc[2:5]
    df_nan = head_df.fillna(np.nan)
    df_result = df_nan.dropna(axis='columns')

    return df_result


def dataframe_from_xlsx(os_select):
    """
    Percorre os histogramas no banco, encontra o caminho do arquivo
    e cria o dataframe através do arquivo excel
    """
    histograma = [i.pk for i in TbHistogramas.objects.filter(tb_hist_id_os=os_select['ID_OS'], tb_hist_rev=os_select['Rev'])]
    list_hist = [j for j in TbExcelView.objects.filter(tb_ex_vw_id_hist=histograma[0],tb_ex_vw_type_excel='HIST')] #lista todas as revisões
    dir_path = list_hist[-1].tb_ex_vw_path #pega a ultima revisão do arquivo
    df_excel = pd.read_excel(dir_path, sheet_name="Histograma %", header=7) #pega o corpo do arquivo a partir da 7° linha
    df_unnamed = df_excel[df_excel.columns.drop(list(df_excel.filter(regex='Unnamed')))]
    df_result = df_unnamed.fillna('-') #substitui as células nan pela string hífen.

    return df_result


def head_dataframe_from_xlsx(os_select):
    """
    Percorre os histogramas no banco, encontra o caminho do arquivo
    e cria o cabeçalho das primeiras 4 linhas do dataframe através do arquivo excel
    """
    histograma = [i.pk for i in TbHistogramas.objects.filter(tb_hist_id_os=os_select['ID_OS'], tb_hist_rev=os_select['Rev'])]
    list_hist = [j for j in TbExcelView.objects.filter(tb_ex_vw_id_hist=histograma[0],tb_ex_vw_type_excel='HIST')] #lista todas as revisões
    dir_path = list_hist[-1].tb_ex_vw_path #pega a ultima revisão do arquivo
    df_excel = pd.read_excel(dir_path, sheet_name="Histograma %").dropna(axis=1, how='all')
    head_df = df_excel.loc[2:5]
    df_nan = head_df.fillna(np.nan)
    df_result = df_nan.dropna(axis='columns')

    return df_result


def dataframe_front(os_project, aloc_float=False):
    """
    Cria Dataframe para preencher tabela de visualização do histograma
    """
    df_hist = pd.DataFrame({(
        p.tb_load_id_hist.tb_hist_id,
        p.tb_load_id_cg.tb_per_id,
        p.tb_load_id_cg.tb_per_name,
        p.tb_load_id_cl.tb_func_descricao,
        p.tb_load_id_level.tb_level_desc,
        p.tb_load_id_disc.tb_area_id,
        p.tb_load_id_disc.tb_area_descricao,
        p.tb_load_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_id_eap.eap_nome,
        p.tb_load_obs,
        datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
        for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=os_project[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)})

    df_hist_tbd = pd.DataFrame({(
        p.tb_load_tbd_hist.tb_hist_id,
        0,
        p.tb_load_tbd_name,
        p.tb_load_tbd_id_cl.tb_cl_desc,
        p.tb_load_tbd_id_level.tb_level_desc,
        p.tb_load_tbd_id_disc.tb_area_id,
        p.tb_load_tbd_id_disc.tb_area_descricao,
        p.tb_load_tbd_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_tbd_id_eap.eap_nome,
        p.tb_load_tbd_obs,
        datetime(p.tb_load_tbd_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_tbd_week))
        for p in TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=os_project[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_tbd_hist.tb_hist_id_os.pk)
    })
    df_hist = df_hist.append(df_hist_tbd, ignore_index=True)
    df_hist.set_axis(
        ['ID_HIST', 'ID_CG', 'NOME', 'CARGO', 'NÍVEL', 'ID_DISCIPLINA', 'DISCIPLINA', 'TIPO', 'OS', 'EAP',
         'OBS','DATA'], axis=1, inplace=True)

    lista_inicio = list(df_hist.groupby(by=["NOME"],dropna=False)["DATA"].min())
    lista_fim = list(df_hist.groupby(by=["NOME"],dropna=False)["DATA"].max())
    df_hist.drop_duplicates(subset=["NOME"], inplace=True)
    df_hist['DATA_INICIO'] = lista_inicio
    df_hist['DATA_FIM'] = lista_fim
    df_hist['DATA_INICIO'] = pd.to_datetime(df_hist['DATA_INICIO']).dt.strftime('%d/%m/%Y')
    df_hist['DATA_FIM'] = pd.to_datetime(df_hist['DATA_FIM']).dt.strftime('%d/%m/%Y')
    min_list_date = min(
        [(datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
         for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=os_project[0])
         for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)])

    max_list_date = max(
        [(datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
         for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=os_project[0])
         for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)])

    list_range_date = [i for i in pd.date_range(start=min_list_date, end=max_list_date)]
    unique_list_range = list(set(list_range_date))
    unique_list_range.sort()
    list_week_year = [(datetime.strptime(i.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%W")
                       + "/"+ datetime.strptime(i.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%Y"))
                      for i in unique_list_range if
                      not datetime.strptime(i.strftime("%Y-%m-%d"), "%Y-%m-%d").strftime("%W") == '00']
    list_append_date_sorted = list()

    for i in list_week_year:
        if i not in list_append_date_sorted:
            list_append_date_sorted.append(i)
    list_dates_perfect = [increment_month_in_date(str_data) for str_data in list_append_date_sorted]

    for data in list_dates_perfect:
        if not aloc_float:
            df_hist[data] = [str(int(float(TbLoadPersonWeek.objects.get(tb_load_id_cg=i['ID_CG'],
                                                          tb_load_id_hist=i['ID_HIST'],
                                                          tb_load_year=str(data).split('/')[1],
                                                          tb_load_week=str(data).split('_')[0]).tb_load_aloc)*100)) + '%'
                             if TbLoadPersonWeek.objects.filter(tb_load_id_cg=i['ID_CG'],
                                                                tb_load_id_hist=i['ID_HIST'],
                                                                tb_load_year=str(data).split('/')[1],
                                                                tb_load_week=str(data).split('_')[0]) else
                             str(int(float(TbLoadTbdWeek.objects.get(tb_load_tbd_name=i['NOME'],
                                                       tb_load_tbd_hist=i['ID_HIST'],
                                                       tb_load_tbd_year=str(data).split('/')[1],
                                                       tb_load_tbd_week=str(data).split('_')[0]).tb_load_tbd_aloc)*100)) + '%'
                             if TbLoadTbdWeek.objects.filter(tb_load_tbd_name=i['NOME'],
                                                             tb_load_tbd_hist=i['ID_HIST'],
                                                             tb_load_tbd_year=str(data).split('/')[1],
                                                             tb_load_tbd_week=str(data).split('_')[0])
                             else None
                             for index, i in df_hist.iterrows()]
        else:
            df_hist[data] = [float(TbLoadPersonWeek.objects.get(tb_load_id_cg=i['ID_CG'],
                                                                tb_load_id_hist=i['ID_HIST'],
                                                                tb_load_year=str(data).split('/')[1],
                                                                tb_load_week=str(data).split('_')[0]).tb_load_aloc)
                             if TbLoadPersonWeek.objects.filter(tb_load_id_cg=i['ID_CG'],
                                                                tb_load_id_hist=str(data).split('/')[1],
                                                                tb_load_week=str(data).split('_')[0]) else
                             float(TbLoadTbdWeek.objects.get(tb_load_tbd_name=i['NOME'],
                                                             tb_load_tbd_hist=i['ID_HIST'],
                                                             tb_load_tbd_year=str(data).split('/')[1],
                                                             tb_load_tbd_week=str(data).split('_')[0]).tb_load_tbd_aloc)
                             if TbLoadTbdWeek.objects.filter(tb_load_tbd_name=i['NOME'],
                                                             tb_load_tbd_hist=i['ID_HIST'],
                                                             tb_load_tbd_year=str(data).split('/')[1],
                                                             tb_load_tbd_week=str(data).split('_')[0])
                             else None
                             for index, i in df_hist.iterrows()]
    df_hist = df_hist.fillna('')
    df_hist = df_hist.drop(['ID_CG','ID_HIST','DATA'], axis=1)
    df_hist.insert(0,'ITEM', range(1,len(df_hist) + 1))
    return df_hist


def percorre_xlsx(drop_file, id_login):
    """
    Percorre o arquivo xlsx e estrutura para retornar um dicionário
    e cadastrar no banco caso não haja erros
    """
    # Se a coluna 0 existe e ela é nula então remove, se não mensagem de erro.
    try:
        document_xlsx = pd.read_excel(drop_file, sheet_name="Histograma %", header=7).dropna(axis=1, how='all')
    except:
        return 'Não foi possível abrir o arquivo, pois esta diferente do padrão!'
    if list(document_xlsx.columns)[:len(patern_columns_file_import)] != patern_columns_file_import:
        return 'O Cabeçalho do arquivo que você enviou não está conforme o padrão!'
    drop_row_dataframe = document_xlsx.dropna(thresh=2)
    convert_type_columns_dataframe = drop_row_dataframe.astype({'ITEM': int,
                                                                'ID DISCIPLINA A1SYS': int,
                                                                'PROJETO(OS)': int})  # Altera o tipo das colunas.
    convert_type_columns_dataframe.rename(columns={'NÍVEL DO CARGO': 'NIVEL',
                                                   'ID DISCIPLINA A1SYS': 'ID_DISCIPLINA',
                                                   'PROJETO(OS)': 'OS',
                                                   'RH / OCV': 'RH_OCV',
                                                   'DATA INÍCIO': 'DATA_INI',
                                                   'DATA TÉRMINO': 'DATA_FIM'}, inplace=True)  # Renomeia colunas.
    drop_columns_dataframe = convert_type_columns_dataframe.drop(columns=['ITEM', 'DISCIPLINA', 'DATA_INI', 'DATA_FIM'],
                                                                 axis=1)
    dataframe_transpose = pd.melt(drop_columns_dataframe,
                                  id_vars=['NOME', 'CLASSIFICAÇÃO', 'NIVEL', 'ID_DISCIPLINA', 'RH_OCV', 'OS', 'EAP',
                                           'OBSERVAÇÃO'], var_name='WEEK',
                                  value_name='ALOC')  # transpoe colunas semana e alocação

    dataframe_transpose.dropna(subset=["ALOC"], inplace=True)
    dataframe_transpose['YEAR'] = '20' + dataframe_transpose['WEEK'].str[-2:]
    dataframe_transpose['WEEK'] = dataframe_transpose['WEEK'].str[:2]
    dataframe_transpose['ID_PERSON'] = [
        TbPerson.objects.get(tb_per_name=i).pk
        if TbPerson.objects.filter(tb_per_name=i, tb_per_status=1)
        else i if 'TBD' in i else None for i in dataframe_transpose['NOME']]

    dataframe_transpose['ID_CLASSIFICACAO'] = [verify_if_name_person_is_valid_in_import(value['CLASSIFICAÇÃO'], value['NOME'], value['ID_PERSON'])
                                               if str(value['ID_PERSON']) != str(np.nan) else None
                                                for index, value in dataframe_transpose.iterrows()]
    dataframe_transpose['OBSERVAÇÃO'] = [None if type(value) == float else value for value in dataframe_transpose['OBSERVAÇÃO']]  # substitui todos os nan por none (ngm sabe pq diabos o nan ta como float)
    dataframe_transpose['ID_NIVEL'] = [
        TbCargoLevel.objects.get(tb_level_desc=i).pk
        if TbCargoLevel.objects.filter(tb_level_desc=i)
        else None for i in dataframe_transpose['NIVEL']]

    dataframe_transpose['ID_RH_OCV'] = [
        TbTipoCusto.objects.get(tb_tipo_desc=i).pk
        if TbTipoCusto.objects.filter(tb_tipo_desc=i)
        else None for i in dataframe_transpose['RH_OCV']]

    dataframe_transpose['ID_OS'] = [
        TbServiceOrder.objects.get(tb_so_num=i).pk
        if TbServiceOrder.objects.filter(tb_so_num=i)
        else None for i in dataframe_transpose['OS']]

    dataframe_transpose['ID_PROPOSTA'] = [
        Proposta.objects.get(id_os=j.tb_so_id_os, proposta_tipo='ECC').pk
        if Proposta.objects.filter(id_os=j.tb_so_id_os, proposta_tipo='ECC')
        else None
        for i in dataframe_transpose['ID_OS']
        for j in TbServiceOrder.objects.filter(tb_so_id=i)]

    dataframe_transpose['ID_EAP'] = [
        Eap.objects.get(id_proposta=i['ID_PROPOSTA'], eap_nome=i['EAP']).pk
        if Eap.objects.filter(id_proposta=i['ID_PROPOSTA'], eap_nome=i['EAP'])
        else None for index, i in dataframe_transpose.iterrows()]

    dataframe_transpose['INICIO_WEEK'] = [
        datetime(int(i['YEAR']), 1, 1).date() + relativedelta(weeks=int(i['WEEK'])) - relativedelta(days=6)
        for index, i in dataframe_transpose.iterrows()]

    dataframe_transpose['FINISH_WEEK'] = [
        datetime(int(i['YEAR']), 1, 1).date() + relativedelta(weeks=int(i['WEEK']))
        for index, i in dataframe_transpose.iterrows()]

    # Abaixo estão a lista de erros consideradas para o tratamento do arquivo XLSX.
    list_errors = {'ID_PERSON': ' não encontrados, pois estão diferente da intranet ou não estão mais ativos!',
                   'ID_PERSON_DUP': ' duplicado(a) no histograma, verifique o tipo de contrato MO/OCV!',
                   'ID_CLASSIFICACAO': ' Classsificação não encontrada ou diferente do padrão estabelecido, preencha corretamente!',
                   'ID_CLASSIFICACAO_DUP': ' duplicado(a) no histograma, verifique a CLASSIFICAÇÃO pois estão com ocupações diferentes',
                   'ID_NIVEL': ' Nível não encontrado ou diferente do padrão estabelecido, preencha corretamente!',
                   'ID_NIVEL_DUP': ' duplicado(a) no histograma, verifique o NÍVEL!',
                   'ID_DISCIPLINA': ' ID da disciplina não encontrada, preencha corretamente!',
                   'ID_RH_OCV': ' Tipo do contrato RH/OCV diferente de RH ou OCV, preencha corretamente!',
                   'ID_OS': ' OS Não encontrada ou mais de uma OS encontrada no documento, preencha corretamente!',
                   'PERMISSION_OS': ' Não foi possível cadastrar o histograma, você não esta liberado nesta OS',
                   'ID_EAP': ' EAP não encontrada, verifique se existe mais de uma OS e preencha corretamente!'}

    # As funções abaixo tratam os valores nulos, não existentes ou diferentes do banco e retorna True caso esteja Tudo OK.
    nan_person = verifica_person(dataframe_transpose, list_errors)
    nan_classf = verifica_classficacao(dataframe_transpose, list_errors)
    nan_level = verifica_nivel(dataframe_transpose, list_errors)
    nan_disc = verifica_id_disciplina(dataframe_transpose, list_errors)
    nan_rh_ocv = verifica_rh_ocv(dataframe_transpose, list_errors)
    nan_os = verifica_os_num(dataframe_transpose, list_errors)
    nan_eap = verifica_id_eap(dataframe_transpose, list_errors)
    perm_os = verifica_permissao_os(dataframe_transpose, list_errors, id_login)
    aloc_str = verifica_tipo_aloc(dataframe_transpose)

    decision = []
    if not aloc_str == True:
        decision.append(aloc_str)
    if not nan_person == True:
        decision.append(nan_person)
    if not nan_classf == True:
        decision.append(nan_classf)
    if not nan_level == True:
        decision.append(nan_level)
    if not nan_disc == True:
        decision.append(nan_disc)
    if not nan_rh_ocv == True:
        decision.append(nan_rh_ocv)
    if not nan_os == True:
        decision.append(nan_os)
    if not nan_eap == True:
        decision.append(nan_eap)
    if not perm_os == True:
        decision.append(perm_os)

    if decision:
        return ', \n >'.join(decision)
    else:
        dataframe_transpose['Histograma'] = [retorna_histograma(i) for i in dataframe_transpose['ID_OS']]
        lista_unica_histograma = set(dataframe_transpose['Histograma'])
        # Apagando os dados de LoadPersonWeek para que se insira novos dados.
        for i in lista_unica_histograma:
            for j in TbLoadPersonWeek.objects.filter(tb_load_id_hist=i):
                j.delete()
            for j in TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=i):
                j.delete()

        for index, row in dataframe_transpose.iterrows():
            if 'TBD' in str(row['ID_PERSON']):
                tipo_pessoa = 'TBD'
            else:
                tipo_pessoa = 'user'
            objeto_get_data(row['Histograma'], tipo_pessoa, row['ID_PERSON'], row['ID_CLASSIFICACAO'], row['ID_NIVEL'],
                            row['ID_DISCIPLINA'], row['ID_RH_OCV'], row['ID_EAP'], row['OBSERVAÇÃO'], row['ALOC'],
                            str(row['INICIO_WEEK']), str(row['FINISH_WEEK']))
        # Pega o id da os e passa como parametro para retornar o histograma e posteriormente criar o arquivo.
        id_projeto = [i for i in dataframe_transpose['ID_OS'].unique()]
        obj_hist = retorna_histograma(id_projeto[0])
        save_task_user_id(create_excel_hist.delay(obj_hist.pk))
        # Abaixo é chamado a função de log após cadastrar os dados
        cadastro_log(dataframe_transpose['ID_OS'].unique()[0], id_login)
        return True


def verifica_permissao_os(dataframe_transpose, list_errors, id_login):
    """
    Verifica se coluna OS esta liberada p
    """
    os_id = [str(i.tb_control_id_os.tb_so_id) for i in TbControlOsHist.objects.filter(tb_control_id_per=id_login.pk)]
    os_id_df = dataframe_transpose['ID_OS'].values.tolist()
    os_id_df = list(set(os_id_df))

    if os_id == []:
        str_list = list_errors['PERMISSION_OS']
    else:
        if str(os_id_df[0]) in os_id:
            str_list = True
        else:
            str_list = list_errors['PERMISSION_OS']

    return str_list


def verifica_tipo_aloc(dataframe_transpose):
    """
    Verifica se coluna NOME esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    try:
        pd.to_numeric(dataframe_transpose['ALOC'], downcast='integer')
        str_list = True
    except ValueError:
        list_name_error = [i['NOME'] for index, i in dataframe_transpose[['NOME', 'ALOC']].iterrows() if
                           type(i['ALOC']) == str]
        str_list = 'Foi encontrado o texto onde era esperado receber um número' \
                   ' para os seguintes colaborador(es): '
        str_list += ', '.join(set(list_name_error))
    return str_list


def verifica_person(dataframe_transpose, list_errors):
    """
    Verifica se coluna NOME esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_PERSON'].isnull().any():
        nan_rows = dataframe_transpose[dataframe_transpose['ID_PERSON'].isnull()]
        name_unique = [i for i in nan_rows['NOME'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_PERSON']
    else:
        str_list = True
    return str_list


def verifica_classficacao(dataframe_transpose, list_errors):
    """
    Verifica se coluna CLASSIFICAÇÃO esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_CLASSIFICACAO'].isnull().any():
        nan_rows = dataframe_transpose[dataframe_transpose['ID_CLASSIFICACAO'].isnull()]
        name_unique = [i for i in nan_rows['NOME'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_CLASSIFICACAO']
    else:
        df_drop = dataframe_transpose.drop_duplicates(['NOME', 'CLASSIFICAÇÃO'])
        df_result = df_drop['NOME'][df_drop['NOME'].duplicated(keep=False)]
        list_dup = set(df_result)
        if list_dup:
            str_list = ', '.join(list_dup)
            str_list += list_errors['ID_CLASSIFICACAO_DUP']
        else:
            str_list = True
    return str_list


def verifica_nivel(dataframe_transpose, list_errors):
    """
    Verifica se coluna NIVEL esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_NIVEL'].isnull().any():
        nan_rows = dataframe_transpose[dataframe_transpose['ID_NIVEL'].isnull()]
        name_unique = [i for i in nan_rows['NOME'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_NIVEL']
    else:
        df_drop = dataframe_transpose.drop_duplicates(['NOME', 'ID_NIVEL'])
        df_result = df_drop['NOME'][df_drop['NOME'].duplicated(keep=False)]
        list_dup = set(df_result)
        if list_dup:
            str_list = ', '.join(list_dup)
            str_list += list_errors['ID_NIVEL_DUP']
        else:
            str_list = True
    return str_list


def verifica_id_disciplina(dataframe_transpose, list_errors):
    """
    Verifica se coluna ID_DISCIPLINA esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_DISCIPLINA'].isnull().any():
        nan_rows = dataframe_transpose[dataframe_transpose['ID_DISCIPLINA'].isnull()]
        name_unique = [i for i in nan_rows['NOME'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_DISCIPLINA']
    else:
        str_list = True
    return str_list


def verifica_rh_ocv(dataframe_transpose, list_errors):
    """
    Verifica se coluna RH/OCV esta preenchida corretamente,
    caso encontre celulas nulas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_RH_OCV'].isnull().any():
        nan_rows = dataframe_transpose[dataframe_transpose['ID_RH_OCV'].isnull()]
        name_unique = [i for i in nan_rows['RH_OCV'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_RH_OCV']
    else:
        df_drop = dataframe_transpose.drop_duplicates(['NOME', 'RH_OCV'])
        df_result = df_drop['NOME'][df_drop['NOME'].duplicated(keep=False)]
        list_dup = set(df_result)
        if list_dup:
            str_list = ', '.join(list_dup)
            str_list += list_errors['ID_PERSON_DUP']
        else:
            str_list = True
    return str_list


def verifica_os_num(dataframe_transpose, list_errors):
    """
    Verifica se coluna OS esta preenchida corretamente,
    caso encontre celulas nulas ou duplicadas retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_OS'].isnull().any() and len(set(dataframe_transpose['ID_OS'])) == 1:
        nan_rows = dataframe_transpose[dataframe_transpose['ID_OS'].isnull()]
        name_unique = [i for i in nan_rows['OS'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_OS']
    elif len(set(dataframe_transpose['ID_OS'])) > 1:
        str_list = list_errors['ID_OS']
    else:
        str_list = True
    return str_list


def verifica_id_eap(dataframe_transpose, list_errors):
    """
    Verifica se coluna EAP esta preenchida corretamente,
    caso encontre celulas nulas ou não existente retorna o item da lista de erros correspondente.
    """
    if dataframe_transpose['ID_EAP'].isnull().any() and len(set(dataframe_transpose['ID_OS'])) == 1:
        nan_rows = dataframe_transpose[dataframe_transpose['ID_EAP'].isnull()]
        name_unique = [i for i in nan_rows['EAP'].unique()]
        str_list = ', '.join(name_unique)
        str_list += list_errors['ID_EAP']
    elif len(set(dataframe_transpose['ID_OS'])) > 1:
        str_list = list_errors['ID_EAP']
    else:
        str_list = True
    return str_list


def retorna_histograma(id_projeto):
    """
    Cadastra o Histograma conforme a OS fornecida.
    """
    # Recupera dados únicos existentes no banco através do models.
    tb_service_id_os = TbServiceOrder.objects.get(tb_so_id=id_projeto)

    # Filtra QuerySet Histogramas e Verifica se existe no banco para atribuir a revisão e status.
    obj_hist = TbHistogramas.objects.filter(tb_hist_id_os=tb_service_id_os).order_by("-tb_hist_id")

    if obj_hist.exists():
        obj_hist = obj_hist[0]
        if obj_hist.tb_hist_status == status_hist_aprv:
            obj_hist = TbHistogramas(tb_hist_id_os=tb_service_id_os,
                                     tb_hist_rev=obj_hist.tb_hist_rev + 1,
                                     tb_hist_status=status_hist_hold)
            obj_hist.save()
    else:
        obj_hist = TbHistogramas(tb_hist_id_os=tb_service_id_os,
                                 tb_hist_rev=0,
                                 tb_hist_status=status_hist_hold)
        obj_hist.save()

    return obj_hist


def objeto_get_data(obj_hist, name_input, id_nome, id_classificacao, id_nivel, id_disciplina, id_rh_ocv, id_eap, observ, aloc, data_inicio, data_fim):
    """
    Verifica se é colaborador ou TBD e cadastra no banco db_a1hist
    na tabela TbLoadTbdWeek/TbLoadPersonWeek de acordo com o ano e semana.
    """
    # Recupera dados únicos existentes no banco através do models.
    tb_custo_id_tipo = TbTipoCusto.objects.get(tb_tipo_id=id_rh_ocv)
    tb_cargo_id_level = TbCargoLevel.objects.get(tb_level_id=id_nivel)
    tb_id_eap = Eap.objects.get(id_eap=id_eap)
    tb_areas_id_disc = TbAreas.objects.get(tb_area_id=id_disciplina)

    if name_input != 'user':
        tb_load_id_cl = TbHistClassificacao.objects.get(tb_cl_id=id_classificacao)
    else:
        obj_contrato = TbCgContrato.objects.filter(tb_cg_c_id_cg=TbPerson.objects.get(pk=id_nome).tb_per_id_cg, tb_cg_c_status=1)[0]
        tb_load_id_cl = TbFuncoes.objects.get(tb_func_id=obj_contrato.tb_cg_c_id_funcao.pk)
        tb_id_cg = TbPerson.objects.get(tb_per_id=id_nome)
    min_date = datetime.strptime(data_inicio, "%Y-%m-%d")
    max_date = datetime.strptime(data_fim, "%Y-%m-%d")
    range_datas = [i for i in pd.date_range(start=min_date, end=max_date)]
    year_with_weeks = {dates.strftime("%Y"): [] for dates in range_datas}
    for dates in range_datas:
        if not dates.strftime("%W") in year_with_weeks[dates.strftime("%Y")]:
            year_with_weeks[dates.strftime("%Y")].append(dates.strftime("%W"))
    # Percorre o ano e semana de acordo com o range de início e fim setado
    for year in year_with_weeks:
        for week in year_with_weeks[year]:
            if name_input != 'user':
                # Cria Objetos acessiveis no models.
                obj_hist_tbd = TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=obj_hist,
                                                            tb_load_tbd_name=id_nome,
                                                            tb_load_tbd_week=week)
                if obj_hist_tbd.exists():
                    obj_hist_tbd = obj_hist_tbd[0]
                    obj_hist_tbd.tb_load_tbd_name = id_nome
                    obj_hist_tbd.tb_load_tbd_id_eap = tb_id_eap
                    obj_hist_tbd.tb_load_tbd_id_cl = tb_load_id_cl
                    obj_hist_tbd.tb_load_tbd_id_level = tb_cargo_id_level
                    obj_hist_tbd.tb_load_tbd_id_disc = tb_areas_id_disc
                    obj_hist_tbd.tb_load_tbd_id_tipo = tb_custo_id_tipo
                    obj_hist_tbd.tb_load_tbd_week = week
                    obj_hist_tbd.tb_load_tbd_year = year
                    obj_hist_tbd.tb_load_tbd_aloc = aloc
                    obj_hist_tbd.tb_load_tbd_obs = observ
                    obj_hist_tbd.save()
                else:
                    obj_hist_tbd = TbLoadTbdWeek(tb_load_tbd_hist=obj_hist,
                                                 tb_load_tbd_name=id_nome,
                                                 tb_load_tbd_id_eap=tb_id_eap,
                                                 tb_load_tbd_id_cl=tb_load_id_cl,
                                                 tb_load_tbd_id_level=tb_cargo_id_level,
                                                 tb_load_tbd_id_disc=tb_areas_id_disc,
                                                 tb_load_tbd_id_tipo=tb_custo_id_tipo,
                                                 tb_load_tbd_week=week,
                                                 tb_load_tbd_year=year,
                                                 tb_load_tbd_aloc=aloc,
                                                 tb_load_tbd_obs=observ)
                    obj_hist_tbd.save()
            else:
                # Cria Objetos acessiveis no models.
                obj_hist_cg = TbLoadPersonWeek.objects.filter(tb_load_id_hist=obj_hist,
                                                              tb_load_id_cg=tb_id_cg,
                                                              tb_load_week=week)
                if obj_hist_cg.exists():
                    obj_hist_cg = obj_hist_cg[0]
                    obj_hist_cg.tb_load_id_cg = tb_id_cg
                    obj_hist_cg.tb_load_id_eap = tb_id_eap
                    obj_hist_cg.tb_load_id_cl = tb_load_id_cl
                    obj_hist_cg.tb_load_id_level = tb_cargo_id_level
                    obj_hist_cg.tb_load_id_disc = tb_areas_id_disc
                    obj_hist_cg.tb_load_id_tipo = tb_custo_id_tipo
                    obj_hist_cg.tb_load_week = week
                    obj_hist_cg.tb_load_year = year
                    obj_hist_cg.tb_load_aloc = aloc
                    obj_hist_cg.tb_load_obs = observ
                    obj_hist_cg.save()
                else:
                    obj_hist_cg = TbLoadPersonWeek(tb_load_id_hist=obj_hist,
                                                   tb_load_id_cg=tb_id_cg,
                                                   tb_load_id_eap=tb_id_eap,
                                                   tb_load_id_cl=tb_load_id_cl,
                                                   tb_load_id_level=tb_cargo_id_level,
                                                   tb_load_id_disc=tb_areas_id_disc,
                                                   tb_load_id_tipo=tb_custo_id_tipo,
                                                   tb_load_week=week,
                                                   tb_load_year=year,
                                                   tb_load_aloc=aloc,
                                                   tb_load_obs=observ)
                    obj_hist_cg.save()


def netx_status_a1hist(status, tipo_usuario):

    if status == status_hist_hold:
        return status_hist_liberado
    elif status == status_hist_liberado:
        return status_hist_hold
    elif status == status_hist_aprv:
        return status_hist_aprv
    elif status == status_hist_reprv and tipo_usuario == tipo_usuario_PMO:
        return status_hist_hold
    elif status == status_hist_reprv and tipo_usuario == tipo_usuario_GESTOR:
        return status_hist_reprv


@shared_task(bind=True, name='weba1.a1hist.create_excel_hist')
def create_excel_hist(self, IdHist, debug=False):
    """
    Função onde unimos tudo que precisamos para a criação do arquivo xlsx, limpa o desnecessario,
    cria colunas de datas e preenche os dados conforme no banco
    return dir_file_finished: String que indica o diretorio de onde foi salvo o arquivo
    """
    ObjHist = TbHistogramas.objects.get(pk=IdHist)
    if not debug:
        progress = ProgressRecorder(create_excel_hist)
        progress.set_progress(1, 5, 'Preparando os diretórios')
    if not os.path.isdir(os.path.join(dir_path_htdocs, name_path_hist_in_htdocs)): # verifica se a pasta de histogramas ja ta criada, se não tiver ja cria
        create_path_hist()
    dir_path_hist = os.path.join(dir_path_htdocs, name_path_hist_in_htdocs)
    if not os.path.isdir(os.path.join(dir_path_hist, ObjHist.tb_hist_id_os.tb_so_num)):
        create_path_project(dir_path_hist, ObjHist.tb_hist_id_os.tb_so_num)
    dir_path_project = os.path.join(dir_path_hist, ObjHist.tb_hist_id_os.tb_so_num)
    if not debug:
        progress.set_progress(2, 5, 'Preparando o arquivo excel para ser sobreescrito')
    file_xlxs = adjust_columns_in_xlsx_default(file_default_xlsx) # ja abre o arquivo tirando tudo o que vai ser feito novamente!!
    if not debug:
        progress.set_progress(3, 5, 'Pesquisando dados...')
    df_hist_proj = dataframe_front([ObjHist.pk])
    create_dates_columns(file_xlxs, list(df_hist_proj.columns))  # cria as colunas de data baseado no df
    if not debug:
        progress.set_progress(4, 5, 'Preenchendo tudo no arquivo')
    insert_content_file_xlsx_hist(df_hist_proj, file_xlxs)
    if not debug:
        progress.set_progress(5, 5, 'Formatando tamanho de celulas')
    format_width_cells(file_xlxs)
    LastRevExcel = get_last_rev_hist(ObjHist)
    name_file_save = os.path.join(dir_path_project, f'{ObjHist.tb_hist_id_os.tb_so_num}-rev-{ObjHist.tb_hist_rev}_{LastRevExcel+1}.xlsx')
    file_xlxs.save(name_file_save)
    RegisterExcelView = TbExcelView(tb_ex_vw_path=name_file_save, tb_ex_vw_rev=LastRevExcel+1, tb_ex_vw_id_hist=ObjHist,
                                    tb_ex_vw_type_excel='HIST')
    RegisterExcelView.save()
    return True


def format_width_cells(file_xlsx):
    """
    Funçãozinha marota para dar uma largura padrão na coluna
    param file_xlsx: (WorkBook) arquivo excel aberto pelo script
    """
    for i in range(1, len(list(file_xlsx[sheet_name_hist].columns))):
        file_xlsx[sheet_name_hist].column_dimensions[openpyxl.utils.get_column_letter(i)].width = get_max_width_in_col(file_xlsx, i)


def get_max_width_in_col(file_xlsx, col):
    """
    Descobre o tamanho que vai ser dado para a coluna de acordo com sua maior celula
    param file_xlsx: (WorkBook) arquivo excel aberto pelo script
    param col: Número da coluna que vai ser usada para identificar o maior valor
    return: O tamanho que vai ser a coluna
    """
    max_width = 13
    if col > index_column_first_date_header:
        line_start = index_row_first_date_header
    else:
        line_start = index_line_start_fix_header
    for index_row in range(line_start, len(list(file_xlsx[sheet_name_hist].rows))):
        cell = file_xlsx[sheet_name_hist][openpyxl.utils.get_column_letter(col)][index_row]
        try:
            if max_width < len(cell.value):
                max_width = len(cell.value)
        except TypeError:
            ...  # da esse er
    return max_width

def get_last_rev_hist(ObjHist: TbHistogramas):
    """
    Pega a ultima revisão da TbExcelView filtrado pelo histograma
    param ObjHist: Objeto da TbHistogramas
    return: O numero da ultima revisão do histograma na TbExcelView
    """
    SearchExcelView = TbExcelView.objects.filter(tb_ex_vw_id_hist=ObjHist)
    if SearchExcelView:
        all_revs = []
        for obj_search_view in SearchExcelView:
            all_revs.append(int(obj_search_view.tb_ex_vw_rev))
        return max(all_revs)
    else:
        return 0

def create_path_hist():
    """
    Cria pasta A1Hist dentro do htdocs caso não tenha
    """
    os.mkdir(os.path.join(dir_path_htdocs, name_path_hist_in_htdocs))


def create_path_project(dir_path_hist, Os):
    """
    Cria a pasta da Os dentro da pasta A1Hist caso ela ja não exista
    """
    os.mkdir(os.path.join(dir_path_hist, Os))


def get_loc_in_xls(index_column, index_row):
    return {row_name: index_row + 9, column_name: index_column + 1}


def insert_content_file_xlsx_hist(df, file_xlsx):
    """
    Utilizada para encontrar a localização do item no dataframe e preencher dentro do excel com as formatações
    ja sendo aplicadas nas celulas
    param df: DataFrame com todos os dados que vão ser jogados pra dentro da planilha
    param file_xlsx: (Workbook) Arquivo excel aberto que estamos utilizando para sobrescrever
    return: None
    """
    for index_column, column_value in enumerate(df.columns):
        for index_row, row_value in enumerate(df[column_value]):
            loc = get_loc_in_xls(index_column, index_row)
            align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
            format_borders = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                    right=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                    top=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                    bottom=openpyxl.styles.Side(style='thin', color='BFBFBF'))
            if column_value == column_item_df:  # ITEMS é em negrito tudo
                format_str = openpyxl.styles.Font(name="Tahoma", sz=10, bold=True)
            else:
                format_str = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False)
            file_xlsx[sheet_name_hist][loc[row_name]][loc[column_name]].border = format_borders
            file_xlsx[sheet_name_hist][loc[row_name]][loc[column_name]].font = format_str
            file_xlsx[sheet_name_hist][loc[row_name]][loc[column_name]].alignment = align_cells
            file_xlsx[sheet_name_hist][loc[row_name]][loc[column_name]].value = row_value


def adjust_columns_in_xlsx_default(file_dir):
    """
    Função abre o arquivo default, retira e formata as datas que estão ali dentro.
    param file_dir: Diretorio que está localizado o arquivo default
    return: o arquivo aberto com openpyxl e formatado sem as datas e cores
    """
    file_xlsx = openpyxl.load_workbook(file_dir)
    for row in range(index_row_first_date_header, index_row_finish_header):
        for cell in range(index_column_first_date_header, file_xlsx[sheet_name_hist].max_column):
            file_xlsx[sheet_name_hist][row][cell].value = None
            format_color_white = openpyxl.styles.PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type='solid')
            format_not_borders = openpyxl.styles.Border(left=openpyxl.styles.Side(),
                                                        right=openpyxl.styles.Side(),
                                                        top=openpyxl.styles.Side(), bottom=openpyxl.styles.Side(),
                                                        diagonal=openpyxl.styles.Side())
            file_xlsx[sheet_name_hist][row][cell].fill = format_color_white
            file_xlsx[sheet_name_hist][row][cell].border = format_not_borders
    return file_xlsx


def create_dates_columns(File_xlsx, columns_df):
    """
    Funçãozada que cria e formata as colunas de datas/semanas baseado no dataframe
    param File_xlsx: (Workbook) Arquivo excel aberto que estamos utilizando para sobrescrever
    param columns_df: Todas as colunas do dataframe
    return: None.
    """
    only_columns_date = [columns_df[i] for i in range(index_first_date_in_df_header, len(columns_df))]
    cont_for_index_date = 0
    for col in range(index_column_first_date_header, len(only_columns_date) + index_column_first_date_header):
        File_xlsx[sheet_name_hist].insert_cols(col + 13, 1)
        for row in range(index_row_first_date_header, index_row_last_date_header + 1):
            format_str_white_and_bold = openpyxl.styles.Font(name="Tahoma", sz=10, bold=True, color='F2F2F2')
            format_str_white_not_bold = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False, color='F2F2F2')
            align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
            format_with_borders = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                         right=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                         top=openpyxl.styles.Side(style='thin', color='BFBFBF'),
                                                         bottom=openpyxl.styles.Side(style='thin', color='BFBFBF'))
            format_color_red = openpyxl.styles.PatternFill(start_color="C65911", end_color="C65911", fill_type='solid')
            File_xlsx[sheet_name_hist][row][col].fill = format_color_red
            File_xlsx[sheet_name_hist][row][col].border = format_with_borders
            File_xlsx[sheet_name_hist][row][col].alignment = align_cells
            if row == index_row_first_date_header:
                File_xlsx[sheet_name_hist][row][col].font = format_str_white_and_bold
                File_xlsx[sheet_name_hist][row][col].value = only_month_and_year(only_columns_date[cont_for_index_date])
            elif row == index_row_first_date_header + 1:
                File_xlsx[sheet_name_hist][row][col].font = format_str_white_not_bold
                File_xlsx[sheet_name_hist][row][col].value = first_day_week_and_last(only_columns_date[cont_for_index_date], 'first')
            elif row == index_row_first_date_header + 2:
                File_xlsx[sheet_name_hist][row][col].font = format_str_white_not_bold
                File_xlsx[sheet_name_hist][row][col].value = first_day_week_and_last(only_columns_date[cont_for_index_date], 'last')
            elif row == index_row_last_date_header - 1:
                File_xlsx[sheet_name_hist][row][col].font = format_str_white_and_bold
                File_xlsx[sheet_name_hist][row][col].value = only_week(only_columns_date[cont_for_index_date])
            elif row == index_row_last_date_header:
                File_xlsx[sheet_name_hist][row][col].font = format_str_white_and_bold
                File_xlsx[sheet_name_hist][row][col].value = only_columns_date[cont_for_index_date]
        cont_for_index_date += 1


def only_week(date):
    """
    Transforma a string que veio como coluna no df e retorna somente a semana
    param date: A string do df
    """
    week = date.split('_')
    only_week = week[first_element]
    return int(only_week)


def only_month_and_year(date):
    """
    Transforma a string que veio como coluna no df e retorna somente o mes e o ano
    param date: A string do df
    """
    date_final = date.split('_')
    return date_final[second_element]


def first_day_week_and_last(date, first_or_last):
    """
    Pega a string que veio como coluna do df, separa o ano e a semana para descobrir o dia de começo da semana e o dia de fim da mesma
    param date: A string do df
    param first_or_last: Onde ela decide se vai pegar o primeiro dia da semana ou o ultimo, para primeiro
    so basta passar 'first' como parametro
    """
    week = date.split('_')
    only_week = week[first_element]
    year = week[second_element].split('/')
    only_year = year[second_element]
    if first_or_last == 'first':
        data_request = datetime(int(only_year), 1, 1).date() + relativedelta(weeks=int(only_week)) - relativedelta(days=6)
    else:
        data_request = datetime(int(only_year), 1, 1).date() + relativedelta(weeks=int(only_week))
    data_format_excel = datetime.strftime(data_request, "%m-%d")
    date_broken = data_format_excel.split('-')
    month_in_str = month_to_string(int(date_broken[first_element]))
    return f'{date_broken[second_element]}/{month_in_str}'

def increment_month_in_date(str_date):
    """
    Adiciona o mes na string de cabeçalho para exibição completa das datas
    param str_date: Data q vai usar no cabeçalho sem o mes
    """
    week, year = str_date.split('/')
    data = datetime(int(year), 1, 1).date() + relativedelta(weeks=int(week)) - relativedelta(days=6)
    month = datetime.strftime(data, '%m')
    month_formated = month_to_string(int(month))
    return f'{week}_{month_formated}/{year}'


def verify_if_name_person_is_valid_in_import(Classific, NamePerson, IdPerson):
    IdClass = None
    if 'TBD' in NamePerson:
        SearchIdClass = TbHistClassificacao.objects.filter(tb_cl_desc=Classific)
        if SearchIdClass:
            IdClass = SearchIdClass[first_element].pk
    else:
        SearchObjPerson = TbPerson.objects.filter(pk=IdPerson)
        if SearchObjPerson:
            ObjPerson = SearchObjPerson[first_element]
            ObjCg = TbCadastroGeral.objects.get(pk=ObjPerson.tb_per_id_cg)
            SearchContrato = TbCgContrato.objects.filter(tb_cg_c_id_cg=ObjCg)
            if SearchObjPerson:
                for ObjCgContrato in SearchContrato:
                    if not ObjCgContrato.tb_cg_c_data_fim:
                        IdClass = ObjCgContrato.tb_cg_c_id_funcao.pk
                        break
    return IdClass


def verify_if_exists_file_xlsx_comp_hist(ObjHistograma: TbHistogramas):
    verificator = 0
    SearchRegisterFileComp = TbExcelView.objects.filter(tb_ex_vw_id_hist=ObjHistograma,
                                                        tb_ex_vw_rev=ObjHistograma.tb_hist_rev,
                                                        tb_ex_vw_type_excel='COMP')
    if SearchRegisterFileComp:
        verificator = 1
    return verificator

def verify_if_object_exist(obj):
    if obj:
        return obj.pk
    else:
        return 0