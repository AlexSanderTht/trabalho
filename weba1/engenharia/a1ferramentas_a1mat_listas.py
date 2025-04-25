# -*- coding: cp1252 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
import json
from os import remove, listdir, path as ospath
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, isnull, ExcelFile, ExcelWriter, read_excel
from numpy import nan
from time import strftime
from pyodbc import connect
import pyodbc
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from datetime import datetime
from zipfile import BadZipfile
from weba1.settings import host_intra, password_intra, user_intra
from a1hub.utils import (create_path, zip_path, env_mail)
from .defines import *
from geral.utils import revisar_excel, verificar_valores, format_dim, reformat_dim, f_float_string, verifica_valor
from pandas import concat
import pandas as pd
import traceback
version = '2.0.11'
email_err = ''


def new_revision(template, rev, tipo_lista, two_rev_col=False, error_pd=False):
    """
    Prepara o template para receber a nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o.
    Seleciona as abas, cria a coluna da nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o e insere o cÃƒÂ¯Ã‚Â¿Ã‚Â½digo da linha
    caso nÃƒÂ¯Ã‚Â¿Ã‚Â½o exista.

    Parameters
    ----------
    template : str
        caminho completo do template, arquivo xlsx.
    rev : int
        valor da nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o.
    tipo_lista : str
        tipo da lista que serÃƒÂ¯Ã‚Â¿Ã‚Â½ preparada.

    Raises
    ------
    Exception
        Caso o template nÃƒÂ¯Ã‚Â¿Ã‚Â½o possa ser lido.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo ajustado com revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo anterior.
    title_list : list
        Lista de abas.
    rev_column : int
        Coluna da nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o.

    """
    # tenta abrir o template excel
    try:
        pyxl_wb = load_workbook(template)
    except:
        raise Exception("Arquivo de template selecionado deve ser do tipo .xlsx")
    #Remove a CAPA e o COVER A1 se tiver.
    title_list = pyxl_wb.sheetnames[1:]
    print(title_list)
    if "COVER A1" in title_list:
        title_list.remove("COVER A1")
    if "COVER ARAUCO" in title_list:
        title_list.remove("COVER ARAUCO")
    #Cria a aba DC para lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios caso nÃƒÂ¯Ã‚Â¿Ã‚Â½o exista
    if tipo_lista == 'lst_pri' and len(title_list) == 3:
        #pyxl_wb.create_sheet(title='DC')
        #title_list.append('DC')
        pass
    #Encontra a coluna onde os novos valores serÃƒÂ¯Ã‚Â¿Ã‚Â½o inseridos na planilha Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es.
    rev_column = 0
    rev_column_s2 = 0
    # a mÃƒÂ¯Ã‚Â¿Ã‚Â½gica da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o acontece aqui ################################################
    if tipo_lista == 'new_lst_sec':
        pyxl_sheet2 = pyxl_wb[title_list[1]]
        for j in range(1, pyxl_sheet2.max_column + 1):  # percorre todos os nomes de coluna para verificar as revisoes
            value = str(pyxl_sheet2.cell(row=11, column=j).value)
            if "REV" in value:  # se tiver rev no nome da coluna
                rev_column_s2 = j + 1  # guarda o index da coluna somando 1 a mais
        rev_column_s2 = create_column_revision(pyxl_sheet2, rev, rev_column_s2)
    # padrao 3
    if tipo_lista != 'lst_iso':  # :qa
        # for diferente de lista de isolamento
        if tipo_lista == 'new_lst_sec':
            pyxl_sheet = pyxl_wb[title_list[3]]
        else:
            pyxl_sheet = pyxl_wb[title_list[1]]  # pega a segunda folha da title_list
        for j in range(1, pyxl_sheet.max_column + 1):  # percorre todos os nomes de coluna para verificar as revisoes
            value = str(pyxl_sheet.cell(row=11, column=j).value)
            if "REV" in value:  # se tiver rev no nome da coluna
                rev_column = j + 1  # guarda o index da coluna somando 1 a mais
        # Cria a coluna revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
        rev_column = create_column_revision(pyxl_sheet, rev, rev_column)
    #Cria a coluna dos IDS nas listas  de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios e de isolamento.
    bk_template = template.replace('.xlsx', '_bk.xlsx')
    # a mÃƒÂ¯Ã‚Â¿Ã‚Â½gica da inserÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o acontece aqui ##########################################################################
    pd_writer = ExcelWriter(bk_template, engine='openpyxl')  # arquivo excel existente
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]  # abrindo arquivo excel por folha
        if rev != 0:
            for i in range(12, pyxl_sheet.max_row+1):
                if pyxl_sheet.cell(row=i,column=1).value == None:
                    break
                old_code = {}
                index_column = 1
                if tipo_lista == 'lst_pri':
                    #Insere o ID para lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
                    sep = '-'
                    if title == title_list[0]:
                        index_column = 37
                        old_code = {1: str, 8: format_dim, 4: f_float_string, 3: f_float_string, 2: str, 5: str}
                    elif title == title_list[1]:
                        index_column = 30
                        old_code = {1: str, 8: format_dim, 4: f_float_string, 3: f_float_string, 2: str, 5:str}
                    elif title == title_list[2]:
                        index_column = 12
                        old_code = {1: lambda x: str(x).replace('"', ''), 2: str, 6: str, 7: str, 9: f_float_string, 8:f_float_string, 10:f_float_string}
                    elif title == title_list[3]:
                        index_column = 9
                        old_code = {1: str, 8: f_float_string, 7: f_float_string, 4: str}
                elif tipo_lista == 'lst_iso':
                    #Insere o ID para lista de isolamento.
                    sep = ', '
                    if title == title_list[0]:
                        index_column = 13
                        old_code = {2: str, 3: str, 6: str}
                    elif title == title_list[1]:
                        index_column = 9
                        old_code = {1: str, 3: str, 4: str}
                    elif title == title_list[2]:
                        index_column = 5
                        old_code = {2: str, 3: str}
                if old_code:
                    code = ''
                    for key, ttype in old_code.items():
                        code += f'{sep}{ttype(pyxl_sheet.cell(row=i,column=key).value)}'
                    pyxl_sheet.cell(row=i, column=index_column).value = code[len(sep):]
        else:  # quando a revisÃƒÂ¯Ã‚Â¿Ã‚Â½o for 0 entra aqui
            for j in range(1, 38):  # Maior coluna entre todas as listas.
                try:
                    pyxl_sheet.cell(row=12,column=j).value = '-'
                except:
                    pass
        df = DataFrame(pyxl_sheet.values)
        if tipo_lista == 'lst_pri':
            df_header = df.iloc[:11]
            df = df.iloc[11:]
            # Remove os duplicados.
            if title == title_list[0]:
                agg_dict = {x: ('sum' if x in [9, 10, 11] else 'first') for x in range(37)}
                df = df.groupby(36, as_index=False).agg(agg_dict)
            elif title == title_list[1]:
                sum_columns = [x for x in range(9, rev_column - 1)]
                agg_dict = {x: ('sum' if x in sum_columns else 'first') for x in range(30)}
                df = df.groupby(29, as_index=False).agg(agg_dict)
            df = df_header.append(df, ignore_index=True)
            df.reset_index(drop=True, inplace=True)
        df.to_excel(pd_writer, sheet_name=title, index=False, header=None)

    ###############################################################################################
    pd_writer.save()
    pd_wb = ExcelFile(bk_template, engine='openpyxl')
    if error_pd:
        pd_wb = bk_template
    #remove(bk_template)
    #Remove as linhas.
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    if two_rev_col:
        return pyxl_wb, pd_wb, title_list, rev_column, rev_column_s2
    else:
        return pyxl_wb, pd_wb, title_list, rev_column


def get_ind(pd_sheet, ref_column, ref_id):
    """
    Pega o ÃƒÂ¯Ã‚Â¿Ã‚Â½ndice no pandas com base em um valor ÃƒÂ¯Ã‚Â¿Ã‚Â½nico para a linha.

    Parameters
    ----------
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    ref_column : int
        indice da coluna para busca.
    ref_id : 
        Valor procurado.

    Returns
    -------
    ind : int
        indice da linha encontrada.

    """
    if pd_sheet[ref_column].isin([ref_id]).any():
        ind = pd_sheet[pd_sheet[ref_column]==ref_id].index[0]
    else:
        ind = None
    return ind
    

def get_max_value(pd_sheet, ref_column, ref_id, column1, column2):
    """
    Pega o valor mÃƒÂ¯Ã‚Â¿Ã‚Â½ximo entro duas colunas, a linha ÃƒÂ¯Ã‚Â¿Ã‚Â½ encontrada com base
    na funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o get_id

    Parameters
    ----------
    pd_sheet : DataFrame
       Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    ref_column : int
        indice da coluna para busca.
    ref_id : 
        Valor procurado.
    column1 : int
        Primeira coluna.
    column2 : int
        Segunda coluna.

    Returns
    -------
    max_value : float
        Maior valor entre a primeira e a segunda coluna.

    """
    ind = get_ind(pd_sheet, ref_column, ref_id)
    if ind != None:
        max_value = max(float(pd_sheet[column1].iloc[ind]), float(pd_sheet[column2].iloc[ind]))
    else:
        max_value = 0
    return max_value


def get_rev_value(pd_sheet, ref_column, ref_id, column1, column2):
    """
    Pega o histÃƒÂ¯Ã‚Â¿Ã‚Â½rico de revisÃƒÂ¯Ã‚Â¿Ã‚Â½es. [column1, column2)

    Parameters
    ----------
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    ref_column : int
        indice da coluna para busca.
    ref_id : 
        Valor procurado.
    column1 : int
        Inicio da busca.
    column2 : int
        Fim da busca.

    Returns
    -------
    rev_value : float
        soma do histÃƒÂ¯Ã‚Â¿Ã‚Â½rico de revisÃƒÂ¯Ã‚Â¿Ã‚Â½es.
    old_values : dict
        histÃƒÂ¯Ã‚Â¿Ã‚Â½rico de revisÃƒÂ¯Ã‚Â¿Ã‚Â½es.

    """
    global email_err
    email_err = ''
    rev_value = 0
    if pd_sheet[ref_column].isin([ref_id]).any():
        ind = pd_sheet[pd_sheet[ref_column] == ref_id].index[0]
        old_values = {j: form_val(pd_sheet[j-1].iloc[ind], j) if not(isnull(pd_sheet[j-1].iloc[ind])) else 0.0
                      for j in range(column1, column2)}
        rev_value = sum(old_values.values())
    else:
        old_values = {j: 0 for j in range(column1, column2)}

    if email_err:  # Se nÃƒÂ¯Ã‚Â¿Ã‚Â½o for vazio, envia email de erro
        subject = f'Email de erros da ferramenta A1MatListas, versÃƒÂ¯Ã‚Â¿Ã‚Â½o: {version}'
        email_err += f'\n\nEvento ocorrido em: {datetime.strftime(datetime.now(), "%d/%m/%Y ÃƒÂ¯Ã‚Â¿Ã‚Â½s %H:%M:%S")}\n\n'
        email_err += 'Verificar mais detalhes em: https://ferramentas.a1.ind.br/admin/django_celery_results/taskresult/'
        env_mail(['sea@a1.com.br'], subject, email_err)

    return rev_value, old_values


def form_val(val, j):
    """
    Essa funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o formata o valor recebido, caso seja necessÃƒÂ¯Ã‚Â¿Ã‚Â½rio
    @input val: (str, int, float, None)
        Valor a ser formatado para float com duas casas.
    @input j: (int)
        NÃƒÂ¯Ã‚Â¿Ã‚Â½mero da linha da=o valor em questÃƒÂ¯Ã‚Â¿Ã‚Â½o
    @output: valor formatado ou nota de reformataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para retrabalho
    """
    global email_err
    try:
        if type(val) == str:
            val = val.replace(',', '.')
        return round(float(val), 2)
    except:
        email_err += f'\nRevisar Linha: {j}, por conta do valor: {val}\n'
        return 0.0


def get_status(value, list_status):
    """
    Seleciona um status com base no valor de referÃƒÂ¯Ã‚Â¿Ã‚Â½ncia.

    Parameters
    ----------
    value : float
        Valor de referÃƒÂ¯Ã‚Â¿Ã‚Â½ncia.
    list_status : list
        Lista com os trÃƒÂ¯Ã‚Â¿Ã‚Â½s status possÃƒÂ¯Ã‚Â¿Ã‚Â½veis.

    Returns
    -------
    status : str
        status obtido.

    """
    if value == 0:
        status = list_status[0]
    elif value > 0:
        status = list_status[1]
    else:
        status = list_status[2]
    return status


def update_cells(pyxl_sheet, loc, dict_values):
    """
    Atualiza o valor da cÃƒÂ¯Ã‚Â¿Ã‚Â½lula.

    Parameters
    ----------
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    loc : int
        Linha que serÃƒÂ¯Ã‚Â¿Ã‚Â½ atualizada.
    dict_values : dict
        DicionÃƒÂ¯Ã‚Â¿Ã‚Â½rio contendo a coluna e o valor.

    """
    for j, value in dict_values.items():
        pyxl_sheet.cell(row=loc, column=j).value = value


def format_cells(pyxl_sheet, loc, max_column, cell_height, left_list):
    """
    Formata as cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas no padrÃƒÂ¯Ã‚Â¿Ã‚Â½o. [1, max_column]

    Parameters
    ----------
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    loc : int
        Linha que serÃƒÂ¯Ã‚Â¿Ã‚Â½ atualizada.
    max_column : int
        Coluna final.
    cell_height : int
        Altura da cÃƒÂ¯Ã‚Â¿Ã‚Â½lula.
    left_list : list
        Lista de colunas que o alinhamento deve ser a esquerda.
    """
    pyxl_sheet.row_dimensions[loc].height = cell_height
    for j in range(1, max_column+1):
        pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                           right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=loc, column=j).font = Font(name="Tahoma", sz=12)
        pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center",
                                                                 wrapText=False)
        if j in left_list:
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center",
                                                                     wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"


def input_mat_sec(file, tmp, df=DataFrame({}), eng=False):
    """
    Arquivo de entrada para gerar materiais secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios.

    Parameters
    ----------
    file : str
        Caminho do arquivo .txt com os materiais.
    df : DataFrame, optional
        Dados de arquivos anteriores. The default is DataFrame({}).
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar os dados em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    Raises
    ------
    Exception
        Caso o arquivo nÃƒÂ¯Ã‚Â¿Ã‚Â½o possa ser lido.

    Returns
    -------
    df : DataFrame
        Dados do arquivo.

    """
    try:
        try:
            arq_rows = open(file, encoding='UTF-8').readlines()
        except:
            arq_rows = open(file).readlines()
        rows = [[y.replace('\ufeff', '') for y in x.split(";") if y != "\n"] for x in arq_rows]
        arq_rows = DataFrame(rows)
    except:
        raise Exception(f"Arquivo {file} nÃƒÂ¯Ã‚Â¿Ã‚Â½o pode ser lido!")
    #Coleta dos dados
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+";CHARSET=latin1", ansi=True)
    cursor = con.cursor()
    if not df.empty:
        if list(df.columns) != ['TAG', 'CODA1', 'QUANT', 'UNID', 'DESC', 'DIM', 'FAM', 'PESO']:
            raise Exception("CabeÃƒÂ¯Ã‚Â¿Ã‚Â½alho errado, o esperado seria ['TAG', 'CODA1', 'QUANT', 'UNID', 'DESC', 'DIM', 'FAM', 'PESO']")
    else:
        df = DataFrame({"TAG": [nan], "CODA1": [nan], "QUANT": [nan], "UNID": [nan], "DESC": [nan], "DIM": [nan],
                        "FAM": [nan], "PESO": [nan]})
    verificator = verify_tags_to_proced(cursor, arq_rows, tmp)  # executa a funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que verifica todas as tags
    if type(verificator) == str:  # se retornar uma string sabemos que o retorno ÃƒÂ¯Ã‚Â¿Ã‚Â½ o diretorio do arquivo txt
        return verificator  # retorna o diretorio
    for index, values in arq_rows.iterrows():
        #Seleciona as trÃƒÂ¯Ã‚Â¿Ã‚Â½s primeiras colunas e remove os espaÃƒÂ¯Ã‚Â¿Ã‚Â½os da string.
        values = values[:3]
        values[0] = values[0].replace(" ", "").replace('"', "")
        values[1] = values[1].replace(" ", "")
        values[2] = values[2].replace(" ", "")
        #Verifica se ÃƒÂ¯Ã‚Â¿Ã‚Â½ um cÃƒÂ¯Ã‚Â¿Ã‚Â½digo.
        cursor.execute("select material_id from tb_material where material_code=?", values[1])
        if not cursor.fetchone():
            cursor.execute("select group_id from tb_group where group_code=?", values[1])
            key = cursor.fetchone()
            #Verifica se ÃƒÂ¯Ã‚Â¿Ã‚Â½ um conjunto.
            if not key:
                raise Exception(f"CÃƒÂ¯Ã‚Â¿Ã‚Â½digo {values} nÃƒÂ¯Ã‚Â¿Ã‚Â½o estÃƒÂ¯Ã‚Â¿Ã‚Â½ cadastrado no banco!")
            else:
                #Adiciona os ids enquanto o indice i for menor que o tamanho da lista.
                id_list = [(key[0], float(values[2]))]
                i=0
                while i < len(id_list):
                    cursor.execute("""select tb_group_sub.group_id, sub_qty 
                                   from tb_group inner join tb_group_sub on tb_group.group_id = tb_group_sub.sub_owner 
                                   where tb_group.group_id=?""", id_list[i][0])
                    for ids, qty in cursor.fetchall():
                        id_list.append((ids, qty*id_list[i][1]))
                    i+=1
            #pega os materiais dos conjuntos multiplicados pela quantidade.
            new_values = []
            for ids, qty in id_list:
                cursor.execute("""select material_code, item_qty
                               from tb_group_item inner join tb_material
                               on tb_group_item.material_id = tb_material.material_id
                               where group_id=?""", ids)
                for key in cursor.fetchall():
                    new_values.append((values[0], key[0], key[1]*qty))
        else:
            new_values = [(values[0], values[1], values[2])]
        #Pega os descritivos dos ids encontrados.
        for values in new_values:
            key = False
            #Descritivos em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s.
            cursor.execute("""select material_unit, tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family, material_weight 
            from tb_material inner join tb_material_eng on tb_material.material_id = tb_material_eng.tb_material_eng_tb_material_fk
            where material_code=?""", values[1])
            key1 = cursor.fetchone()
            #Descritivos em portuguÃƒÂ¯Ã‚Â¿Ã‚Â½s.
            cursor.execute("""select material_unit, material_long_desc, material_dimension, family_name, material_weight 
            from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id
            where material_code=?""", values[1])
            key2 = cursor.fetchone()
            if key1 and eng:
                #Lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s e tem o descritivo.
                key = key1
            elif key2:
                #Caso nÃƒÂ¯Ã‚Â¿Ã‚Â½o tenha descritivo em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s ou a opÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s nÃƒÂ¯Ã‚Â¿Ã‚Â½o foi marcada.
                key = key2
            else:
                key = key1
            #Caso o CODA1 esteja no banco de dados.
            new_row = True
            if df["TAG"].isin([values[0]]).any():
                area = df[df["TAG"]==values[0]]
                if area["CODA1"].isin([values[1]]).any():
                    new_row = False
                    pos = area[area["CODA1"]==values[1]].index[0]
            if new_row:
                mat = DataFrame({"TAG":[values[0]], "CODA1":[values[1]], "QUANT":[float(values[2])],
                                 "UNID":[key[0]], "DESC":[key[1]],
                                "DIM":[key[2]], "FAM":[key[3]], "PESO":[key[4]]})
                df = df.append(mat, ignore_index=True)
            else:
                df.at[pos, "QUANT"] = float(values[2]) + df["QUANT"].iloc[pos]
    con.close()
    df.dropna(subset=["TAG", "CODA1"], inplace=True)
    df.sort_values(by=["CODA1"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df

def verify_tags_to_proced(cursor, df, tmp):
    """
    FunÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que verifica se todas as tags se encontram no banco de dados, se nÃƒÂ¯Ã‚Â¿Ã‚Â½o encontrar cria adiciona a uma lista a tag, para depois criar um arquivo de texto.
    param cursor: Conexao com o banco que vem de fora da funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
    param df: Todos os dados do arquivo txt de lista de materiais
    param tmp: Pasta temp criada no comeÃƒÂ¯Ã‚Â¿Ã‚Â½o do codigo
    return: Retorna uma string com o diretorio do arquivo txt criado
    """
    tags_not_db = []
    for i, row in df.iterrows():
        row = row[:3]
        row[0] = row[0].replace(" ", "").replace('"', "")
        row[1] = row[1].replace(" ", "")
        row[2] = row[2].replace(" ", "")
        # Verifica se ÃƒÂ¯Ã‚Â¿Ã‚Â½ um cÃƒÂ¯Ã‚Â¿Ã‚Â½digo.
        cursor.execute("select material_id from tb_material where material_code=?", row[1])
        if not cursor.fetchone():
            cursor.execute("select group_id from tb_group where group_code=?", row[1])
            key = cursor.fetchone()
            # Verifica se ÃƒÂ¯Ã‚Â¿Ã‚Â½ um conjunto.
            if not key:
                if not row[1] + '\n' in tags_not_db:
                    tags_not_db.append(row[1] + '\n')
    if tags_not_db:
        file_dir = ospath.join(tmp, 'codigos_nao_cadastrados.txt')
        arq = open(file_dir, mode="a", encoding="UTF-8")
        arq.write("CÃƒÂ¯Ã‚Â¿Ã‚Â½DIGOS NÃƒÂ¯Ã‚Â¿Ã‚Â½O CADASTRADOS NO BANCO: \n")
        arq.writelines(tags_not_db)
        arq.close()
        return file_dir
    else:
        return True


def output_mat_sec_sheet0(df, pyxl_sheet, pd_sheet, eng=False):
    """
    Primeira aba de materiais secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios. (General Report, RelatÃƒÂ¯Ã‚Â¿Ã‚Â½rio Geral)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar a lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.
    return: None
    """
    max_column = 11
    if eng:
        status_list = ("-", "PURCHASE", "REMAINING/LEFTOVERS")
    else:
        status_list = ("-", "COMPRA", "SOBRA")
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row + 1
        max_value = get_max_value(pd_sheet, 0, row["CODA1"], 5, 6)
        dif_value = round(float(row["QUANT"]) - float(max_value), 2)
        status = get_status(dif_value, status_list)
        dict_values = {1: row["CODA1"], 2: row["DESC"], 3: row["UNID"], 4: row["DIM"], 5: row["FAM"], 6: max_value,
                       7: round(row["QUANT"], 2), 8: dif_value, 9: status, 10: round(row["PESO"], 2),
                       11: round(row["QUANT"]*row["PESO"], 2)}
        update_cells(pyxl_sheet, loc, dict_values)
        format_cells(pyxl_sheet, loc, max_column, 30, [2])  #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o da planÃƒÂ¯Ã‚Â¿Ã‚Â½lhe e retorna none


def output_mat_sec_sheet1(df, pyxl_sheet, pd_sheet, rev_column):
    """
    Segunda aba de materiais secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Appendix I Review Report, Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    rev_column : int
        Coluna da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = rev_column+2
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row + 1
        rev_value, old_values = get_rev_value(pd_sheet, 0, row["CODA1"], 6, rev_column)
        dict_values = {1: row["CODA1"], 2: row["DESC"], 3: row["UNID"], 4: row["DIM"], 5: row["FAM"],
                       rev_column: round(row["QUANT"] - float(rev_value), 2), rev_column+1: round(row["PESO"], 2),
                       rev_column+2: round(float(row["QUANT"])*float(row["PESO"]), 2)}
        dict_values.update(old_values)
        update_cells(pyxl_sheet, loc, dict_values)
        format_cells(pyxl_sheet, loc, max_column, 30, [2]) #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.


def output_mat_sec_sheet2(df, pyxl_sheet):
    """
    Terceira aba de materiais secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Appendix II Total Support Report, Anexo II Relat Total Suporte)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    df.sort_values(by=["TAG"], inplace=True)
    max_column = 8
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row+1
        dict_values = {1: row["TAG"], 2: row["CODA1"], 3: row["DESC"], 4: row["UNID"], 5: row["DIM"],
                       6: round(row["QUANT"], 2), 7: round(row["QUANT"]*row["PESO"], 2), 8: '-'}
        update_cells(pyxl_sheet, loc, dict_values)
        format_cells(pyxl_sheet, loc, max_column, 30, [5])  # FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.



def input_lst_prim_linhas(file, tmp):
    """
    Arquivo de entrada para gerar lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    LISTA-PRIM-LINHAS

    Parameters
    ----------
    file : str
        Local do arquivo.

    Raises
    ------
    Exception
        Caso o arquivo nÃƒÂ¯Ã‚Â¿Ã‚Â½o possa ser lido.

    Returns
    -------
    df2 : DataFrame
        Dados do arquivo.

    """
    try:
        try:
            arq_rows = open(file, encoding='UTF-8').readlines()
        except:
            arq_rows = open(file).readlines()
        rows = [[y.replace('"', '').replace('\ufeff', '').strip() for y in x.split(";")[:10] if y != "\n"] for x in arq_rows if x != arq_rows[0]]
        df2 = DataFrame(rows[:], columns=["NAME","ID","DESC","NOTAS","","TIPO","DIM","L","H","DESP"])
    except:
        raise Exception(f"Arquivo {file} nÃƒÂ¯Ã‚Â¿Ã‚Â½o pode ser lido!")
    verify_h = verify_column_H(df2)
    if verify_h != True:
        file_txt_dir = create_txt_file(tmp, verify_h, 'ENCONTRAMOS ERROS DE ARREDONDAMENTO:\n', 'error_rounding.txt')
        return file_txt_dir
    #Coleta dos dados
    df2["CODE"] = [f"{row['NAME']}-{row['ID']}-{row['TIPO']}-{row['DIM']}-{row['H']}-{row['L']}-{row['DESP']}"
                   for index, row in df2.iterrows()]
    df2.dropna(subset=["CODE"], inplace=True)
    df2.sort_values(by=["CODE"], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    return df2


def input_lst_prim(file, tmp, eng=False):
    """
    Arquivo de entrada para gerar lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    LISTA-PRIM

    Parameters
    ----------
    file : str
        Local do arquivo.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar os dados em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    Raises
    ------
    Exception
        Caso o arquivo nÃƒÂ¯Ã‚Â¿Ã‚Â½o possa ser lido.

    Returns
    -------
    df : DataFrame
        Dados do arquivo.
    new_code : list
        Lista com cÃƒÂ¯Ã‚Â¿Ã‚Â½digos nÃƒÂ¯Ã‚Â¿Ã‚Â½o cadastrados se houver.

    """
    try:
        try:
            arq_rows = open(file, encoding='UTF-8').readlines()
        except:
            arq_rows = open(file).readlines()
        rows = [[y.replace(" ", "").replace('"', '') for y in x.split(";") if y != "\n"] for x in arq_rows if x != arq_rows[0]]
        fix_header = ['CODE', 'Tipo', 'SpecFRP', 'Diam.', 'H(mm)', 'L(mm)', 'DESP3', 'QTD', 'PesoUnit.(Kg)', 'PesoTotal(kg)']
        header = [y.replace(" ", "").replace('"', '').replace('\ufeff', '').replace('\n','')  for y in arq_rows[0].split(";") if y != "\n"]
        if header != fix_header:  # verifica se os headers sÃƒÂ¯Ã‚Â¿Ã‚Â½o diferentes
            str_header_error = ', '.join(header)
            str_header_correct = ', '.join(fix_header)
            file_error_dir = create_txt_file(tmp, f'Header errado: {str_header_error}', f'HEADER ERRADO:\nO modelo de header correto ÃƒÂ¯Ã‚Â¿Ã‚Â½: {str_header_correct}\n', 'header_errado.txt')
            return file_error_dir
        arq_rows = DataFrame(rows[:], columns=header)
        arq_rows.replace('mm', '', regex=True, inplace=True)
        arq_rows['QTD'] = arq_rows['QTD'].astype(float)
        agg_dict = {x: ('sum' if x == 'QTD' else 'first') for x in arq_rows.columns}
        print(arq_rows.keys())
        arq_rows = arq_rows.groupby('CODE', as_index=False).agg(agg_dict)
    except Exception as ex:
        raise Exception(f"Arquivo {file} nÃƒÂ¯Ã‚Â¿Ã‚Â½o pode ser lido! Devido ao erro: {ex}")
    #Coleta dos dados
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
    cursor = con.cursor()
    df = DataFrame({"CODE":[nan], "TIPO":[nan], "SFRP":[nan], "L":[nan], "H":[nan], "DESP":[nan], "DESC":[nan], "UNID":[nan],
                     "DIM":[nan], "FAM":[nan], "QUANT":[nan], "PESOU":[nan], "PESOT":[nan]})
    new_code = ['tb_psup_code;tb_psup_pt_desc;tb_psup_eng_desc;tb_psup_h;tb_psup_l;tb_psup_weight;tb_psup_dimension\n']
    for index, values in arq_rows.iterrows():
        #Verifica se tem a descriÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s e se ela foi habilitada.
        values["QTD"] = verifica_valor(values["QTD"], float)
        values["PesoTotal(kg)"] = verifica_valor(values["PesoTotal(kg)"], float)
        values["H(mm)"] = str(int(values["H(mm)"].replace('mm', '')))
        values["L(mm)"] = str(int(round(float(values["L(mm)"].replace('mm', '')),0)))
        values["CODE"] = values["Tipo"]+"-"+values["Diam."]+"-"+values["H(mm)"]+"-"+values["L(mm)"]
        cursor.execute("""select tb_psup_eng_desc, tb_psup_pt_desc, tb_psup_weight from tb_primary_suports where tb_psup_code=?""", values["CODE"])
        key = cursor.fetchone()
        if not key:

            code_value = str(values['CODE']).split('-')[0]
            if "@" in values['CODE']:
                code_value = str(code_value).split('&')[0]
            cursor.execute(f"""select tb_psup_pt_desc, tb_psup_eng_desc,  tb_psup_weight from tb_primary_suports where tb_psup_code LIKE '%{code_value}%'""")
            key = cursor.fetchone()
            if key:
                string_new_codes = f'{values["CODE"]};{key[0]};{key[1]};{values["H(mm)"]};{values["L(mm)"]};-;{values["Diam."]}\n'
            else:
                string_new_codes = f'{values["CODE"]};-;-;{values["H(mm)"]};{values["L(mm)"]};-;{values["Diam."]}\n'

            #CÃƒÂ¯Ã‚Â¿Ã‚Â½digo nÃƒÂ¯Ã‚Â¿Ã‚Â½o cadastrado deve ser incluido no log.
            new_code.append(string_new_codes)
        else:
            #Insere os dados no dataframe
            values["Diam."] = reformat_dim(values["Diam."])
            values["CODE"] += "-"+values["SpecFRP"]+"-"+values["DESP3"]
            description, weight = key[0], verifica_valor(key[2], float)
            if key[0] and eng:
                #Lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s e tem o descritivo.
                description = key[0]
            elif key[1]:
                #Caso nÃƒÂ¯Ã‚Â¿Ã‚Â½o tenha descritivo em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s ou a opÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s nÃƒÂ¯Ã‚Â¿Ã‚Â½o foi marcada.
                description = key[1]
            mat = DataFrame({"CODE":[values["CODE"]], "TIPO":[values["Tipo"]], "SFRP":[values["SpecFRP"]],
                             "L":[values["L(mm)"]], "H":[values["H(mm)"]], "DESP":[values["DESP3"]],
                             "DESC":[description], "UNID":["PÃƒÂ¯Ã‚Â¿Ã‚Â½"], "DIM":[values["Diam."]], "FAM":["SUPORTE"],
                             "QUANT":[values["QTD"]], "PESOU":[weight], "PESOT":[values["QTD"]*weight]})
            df = df.append(mat, ignore_index=True)
    con.close()
    df.dropna(subset=["CODE"], inplace=True)
    df.sort_values(by=["CODE"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df, new_code

def verify_column_H(df):
    """
    FunÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que verifica todos os itens da coluna H para garantir que nÃƒÂ¯Ã‚Â¿Ã‚Â½o teremos nenhum erro
    param df: Todas as linhas do arquivo txt em forma de dataframe
    return: Se tiver algum com erro retorna uma string com os codigos e o valores que estÃƒÂ¯Ã‚Â¿Ã‚Â½o com erro, se nÃƒÂ¯Ã‚Â¿Ã‚Â½o tiver sÃƒÂ¯Ã‚Â¿Ã‚Â½ retorna True
    """
    codes_with_errors = []
    for index, values in df.iterrows():
        try:
            values["H"] = str(int(values["H"].replace('mm', '')))
        except ValueError:
            codes_with_errors.append(f'TAG DO SECUNDARIO: {values["NAME"]}, TAG DA LINHA: {values["ID"]}, CÃƒÂ¯Ã‚Â¿Ã‚Â½DIGO A1: {values["TIPO"]}, DIMENSÃƒÂ¯Ã‚Â¿Ã‚Â½O: {values["DIM"]}, L: {values["L"]}, H: {values["H"]}, DESP: {values["DESP"]}')
    if codes_with_errors:
        return ';\n'.join(codes_with_errors)

    else:
        return True


def output_lst_pri_sheet0(df, pyxl_sheet, pd_sheet, eng=False):
    """
    Primeira aba da lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (General Report, RelatÃƒÂ¯Ã‚Â¿Ã‚Â½rio Geral)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar a lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    Returns
    -------
    df3 : DataFrame
        Dados dos dcs.

    """
    max_column = 15
    df3 = DataFrame({"CODE":[nan], "DESC":[nan], "UNID":[nan], "TAM":[nan], "QNT":[nan], "SUP":[nan],
                     "L":[nan], "H":[nan]})
    if eng:
        status_list = ('-', "PURCHASE", "REMAINING/LEFTOVERS")
    else:
        status_list = ('-', "COMPRA", "SOBRA")
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
    cursor = con.cursor()
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row+1
        max_value = get_max_value(pd_sheet, 36, row["CODE"], 9, 10)
        dif_value = round(row["QUANT"] - max_value, 2)
        status = get_status(dif_value, status_list)
        dict_values = {1:row["TIPO"], 2:row["SFRP"], 3:row["L"], 4:row["H"],
                       5:row["DESP"], 6:row["DESC"], 7:row["UNID"], 8:row['DIM'],
                       9:row["FAM"], 10:round(max_value,2), 11:round(row["QUANT"],2),
                       12:dif_value, 13:status, 14:round(row["PESOU"],2),
                       15:round(row["PESOT"],2), 37:row["CODE"]}
        update_cells(pyxl_sheet, loc, dict_values)
        #Contabiliza os DCs no relatÃƒÂ¯Ã‚Â¿Ã‚Â½rio geral.
        cursor.execute(f"""
        select tb_supdc_supplied, tb_supdc_code, tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_supdc_pt_desc, tb_supdc_eng_desc 
        from tb_primary_suports inner join (tb_rel_primary_suports_dc inner join tb_suports_dc 
        on tb_rel_primary_suports_dc.tb_rel_psup_supdc_supdc_fk = tb_suports_dc.tb_supdc_pk) 
        on tb_primary_suports.tb_psup_pk = tb_rel_primary_suports_dc.tb_rel_psup_supdc_psup_fk
        where tb_primary_suports.tb_psup_code like '{row['TIPO']}-{format_dim(row['DIM'])}%'""")
        key = cursor.fetchall()
        j=16
        for values in key:
            if values[0] == "In Pieces" and j < 25:
                j = 25
            update_cells(pyxl_sheet, loc, {j:values[1],j+1:values[2],j+2:values[3]})
            j+=3
            #Contabiliza os DCs.
            dc_code = values[1]+"-"+row["H"]+"-"+row["L"]+'-'+str(values[2])
            qnt = values[3]*row["QUANT"]
            if values[5] and eng:
                #Lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s e tem o descritivo.
                desc = values[5]
            elif values[4]:
                #Caso nÃƒÂ¯Ã‚Â¿Ã‚Â½o tenha descritivo em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s ou a opÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s nÃƒÂ¯Ã‚Â¿Ã‚Â½o foi marcada.
                desc = values[4]
            else:
                desc = values[5]
            if df3["CODE"].isin([dc_code]).any():
                pos = df3[df3["CODE"]==dc_code].index[0]
                df3.at[pos, "QNT"] = df3["QNT"].iloc[pos] + qnt
            else:
                mat = DataFrame({"CODE":[dc_code], "DESC":[desc], "UNID":["UN."], "TAM":[values[2]], "QNT":[qnt],
                                 "SUP":[values[0]], "L":[row["L"]], "H":[row["H"]]})
                df3 = df3.append(mat, ignore_index=True)
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o.
        format_cells(pyxl_sheet, loc, max_column, 30, [6])
    con.close()
    df3.dropna(subset=["CODE"], inplace=True)
    df3.sort_values(by=["SUP", "CODE"], inplace=True)
    df3.reset_index(inplace=True, drop=True)
    return df3


def output_lst_pri_sheet1(df, pyxl_sheet, pd_sheet, rev_column):
    """
    Segunda aba da lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Appendix I Revision Report, Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    rev_column : int
        Coluna da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = rev_column+2
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row+1
        rev_value, old_values = get_rev_value(pd_sheet, 29, row["CODE"], 10, rev_column)
        dict_values = {1:row["TIPO"], 2:row["SFRP"], 3:row["L"], 4:row["H"],
                       5:row["DESP"], 6:row["DESC"], 7:row["UNID"], 8:row['DIM'],
                       9:row["FAM"], rev_column:round(row["QUANT"] - rev_value,2),
                       rev_column+1:round(row["PESOU"],2), rev_column+2:round(row["PESOT"],2),
                       30:row["CODE"]}
        dict_values.update(old_values)
        update_cells(pyxl_sheet, loc, dict_values)
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o.
        format_cells(pyxl_sheet, loc, max_column, 30, [6])


def output_lst_pri_sheet2(df2, pyxl_sheet):
    """
    Terceira aba da lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Appendix II Primary per line, Anexo II PrimÃƒÂ¯Ã‚Â¿Ã‚Â½rios por linha)


    Parameters
    ----------
    df2 : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = 11
    for index, row in df2.iterrows():
        #AtualizaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o dos campos.
        loc = pyxl_sheet.max_row+1
        dict_values = {1: row["NAME"], 2: row["ID"], 3: row["DESC"], 6: row["TIPO"], 7: row["DIM"], 8: row["L"],
                       9: row["H"], 10: row["DESP"], 11: row["NOTAS"] if row["NOTAS"] else '-', 12: row["CODE"]}
        update_cells(pyxl_sheet, loc, dict_values)  #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.
        pyxl_sheet.merge_cells("C"+str(loc)+":E"+str(loc))
        format_cells(pyxl_sheet, loc, max_column, 30, [2])


def output_lst_pri_sheet3(df3, pyxl_sheet):
    """
    Quarta aba da lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Support CD, DC)

    Parameters
    ----------
    df3 : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = 8
    for index, row in df3.iterrows():
        loc = pyxl_sheet.max_row+1
        dict_values = {j: row[j-1].split("-")[0] if j == 1 else row[j-1] for j in range(1, 9)}
        dict_values.update({9: row[0]})
        update_cells(pyxl_sheet, loc, dict_values)  # FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.
        format_cells(pyxl_sheet, loc, max_column, 30, [2])


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def lst_pri(self, path, template, rev, eng=False, debug=False):
    """
    Gera a nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o da lista de primÃƒÂ¯Ã‚Â¿Ã‚Â½rios.

    Parameters
    ----------
    self: shared_task
        Acompanha o processo de modo assÃƒÂ¯Ã‚Â¿Ã‚Â½ncrono.
    path : str
        Caminho da pasta com os arquivos de entrada.
    template : str
        Caminho do arquivo de template.
    rev : int
        Valor da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.


    """
    new_code = []
    tmp = create_path()
    if not debug:
        progress_recorder = ProgressRecorder(self)
    if ospath.isfile(path):
        path = ospath.dirname(path)
    list_dir = [ospath.join(path, x) for x in listdir(path)]
    tam = len(list_dir)
    if not debug:
        progress_recorder.set_progress(0, tam, 'Carregando os arquivos de entrada')
    c = 0
    # Ordenando lista parar fazer o arquivo lista-prim-linhas por primeiro
    position_file_prim = 0
    file_prim = ''
    for file in list_dir:
        if 'LISTA-PRIM-LINHAS' in file:
            file_prim = file
            break
        position_file_prim += 1
    list_dir.pop(position_file_prim)
    list_dir.insert(0, file_prim)
    # Fim da ordenaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
    for file in list_dir:
        if 'LISTA-PRIM-LINHAS' in file:
            df2 = input_lst_prim_linhas(file, tmp)
            if type(df2) == str:
                return zip_path(tmp)
        elif 'LISTA-PRIM' in file:
            try:
                df, new_code = input_lst_prim(file, tmp, eng=eng)
            except ValueError:
                return zip_path(tmp)
        c += 1
        if not debug:
            progress_recorder.set_progress(c, tam, 'Carregando os arquivos de entrada')
    if len(new_code) > 1:
        with open(ospath.join(tmp, 'new_codes.txt'), 'w') as new_file:
            new_file.writelines(new_code)
        # Faz um zip da pasta com os cÃƒÂ¯Ã‚Â¿Ã‚Â½digos novos.
        zip_file = zip_path(tmp)
        return zip_file
    pyxl_wb, pd_wb, title_list, rev_column = new_revision(template, rev, 'lst_pri')
    df3 = DataFrame({})
    tam = len(title_list)
    if not debug:
        progress_recorder.set_progress(0, tam, 'Atualizando as abas do documento')
    c = 0
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
        if pd_sheet.empty:
            pd_sheet = DataFrame(columns=[x for x in range(37)])
        if title == title_list[0]:
            df3 = output_lst_pri_sheet0(df, pyxl_sheet, pd_sheet, eng=eng)
        elif title == title_list[1]:
            output_lst_pri_sheet1(df, pyxl_sheet, pd_sheet, rev_column)
        elif title == title_list[2]:
            output_lst_pri_sheet2(df2, pyxl_sheet)
        elif title == title_list[3]:
            output_lst_pri_sheet3(df3, pyxl_sheet)
        c += 1
        if not debug:
            progress_recorder.set_progress(c, tam, 'Atualizando as abas do documento')
    #Revisa os doumentos.
    if not debug:
        progress_recorder.set_progress(0, 1, 'Revisando as abas do documento')
    dict_keys = {0: [37, 37], 1: [30, 30], 2: [12, 12], 3: [9, 9]}
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'A', None, rev, eng=eng, dict_keys=dict_keys, linha_inicial=12,
                            title_list=title_list, tipo_lista='lst_pri')
    if not debug:
        progress_recorder.set_progress(1, 1, 'Revisando as abas do documento')
    new_template = ospath.join(tmp, f'rev{rev}-'+ospath.split(template)[-1])
    pyxl_wb.save(new_template)
    # Faz um zip da pasta
    zip_file = zip_path(tmp)
    return zip_file


def cad_new_code(file):
    """
    FunÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que cadastra novos cÃƒÂ¯Ã‚Â¿Ã‚Â½digos para o a1matlistas
    @input file: str
        Caminho do arquivo new_codes.txt ou .xlsx
    """

    try:
        if not 'xlsx' in file:
            try:
                arq_rows = open(file, encoding='UTF-8').readlines()
            except:
                arq_rows = open(file).readlines()
            rows = [[y.strip().replace('\ufeff', '') for y in x.split(";") if y != "\n"] for x in arq_rows if x != arq_rows[0]]
            pd_sheet = DataFrame(rows[:], columns=None)
        elif 'xlsx' in file:
            pd_wb = ExcelFile(file)
            pd_sheet = pd_wb.parse(sheet_name=0,skiprows=1, header=None)
        else:
            return 'Arquivo invÃƒÂ¯Ã‚Â¿Ã‚Â½lido'
    except Exception as ex:
        return ex
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_intra + ";DATABASE=db_materials;USER=" +
                  user_intra + ";PASSWORD=" + password_intra + "")
    cursor = con.cursor()

    # Lista de suportes primÃƒÂ¯Ã‚Â¿Ã‚Â½rios faltantes.
    for index, row in pd_sheet.iterrows():
        cursor.execute("select tb_psup_pk from tb_primary_suports where tb_psup_code =?", row[0])
        key = cursor.fetchone()
        peso = verifica_valor(row[5], float)

        if type(peso) != float:
            peso = 0.0
        peso = round(peso, 2)
        if not key:
            cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_pt_desc, tb_psup_eng_desc,
                           tb_psup_h, tb_psup_l, tb_psup_weight, tb_psup_dimension) values ('{row[0]}', '{row[1]}',
                           '{row[2]}', {int(row[3])}, {int(row[4])}, {float(peso)}, '{row[6]}')""")
        else:
            cursor.execute(f"""update tb_primary_suports set tb_psup_pt_desc = '{row[1]}', 
                           tb_psup_eng_desc = '{row[2]}', tb_psup_weight = {peso} where tb_psup_code = '{row[0]}'""")
        con.commit()


def input_lst_sec_esp(file, tmp, df=DataFrame({}), eng=False):
    """
    Arquivo de entrada para gerar a lista de secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios
    LISTA-SECUNDÃƒÂ¯Ã‚Â¿Ã‚Â½RIOS_ESPECIAIS

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    df : DataFrame, optional
        Dados de arquivos anteriores. The default is DataFrame({}).
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar os dados em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    Raises
    ------
    Exception
        Caso o arquivo nÃƒÂ¯Ã‚Â¿Ã‚Â½o possa ser lido.

    Returns
    -------
    df : DataFrame
        Dados do arquivo.

    """
    try:
        try:
            arq_rows = open(file, encoding='UTF-8').readlines()
        except:
            arq_rows = open(file).readlines()
        rows = [[y.replace('\ufeff', '') for y in x.split(";") if y != "\n"] for x in arq_rows]
        arq_rows = DataFrame(rows[1:], columns=rows[0])
    except Exception as Ex:
        raise Exception("Aviso", f"Arquivo {file} nÃƒÂ¯Ã‚Â¿Ã‚Â½o pode ser lido! Por conta do erro: {Ex}")
    if not df.empty:
        if list(df.columns) != ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'D', 'E', 'F', 'ELEV', 'NOTA', 'QUANT']:
            cab = "CabeÃƒÂ¯Ã‚Â¿Ã‚Â½alho padrÃƒÂ¯Ã‚Â¿Ã‚Â½o: ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'D', 'E', 'F', 'ELEV', 'NOTA', 'QUANT']"
            raise Exception(cab)
    else:
        df = DataFrame({"TAG": [nan], "STS": [nan], "TIPI": [nan], "TIPO": [nan], "REV": [nan], "A": [nan], "B": [nan],
                        "C": [nan], 'D': [nan], 'E': [nan], 'F': [nan], "ELEV": [nan], "NOTA": [nan], "QUANT": [nan]})
    if eng:
        desc = "SEE DRAWING"
    else:
        desc = "VER DESENHO"
    for index, values in arq_rows.iterrows():
        try:
            values["Numero do Suporte"] = values["Numero do Suporte"].replace("/", "")
            values["DESENHO"] = values["DESENHO"].replace("\n", "").replace('/', '')
            mat = DataFrame({"TAG": [values["Numero do Suporte"]], "STS": [values["Status"]], "TIPI": [values["DESENHO"]],
                             "TIPO": [values["TIPO"]], "REV": ["-"], "A": ["-"], "B":["-"], "C": ["-"], "D": ["-"], "E": ["-"], "F": ["-"],
                             "ELEV": [desc], "NOTA": ["-"], "QUANT": [1]})
            df = df.append(mat, ignore_index=True)
        except KeyError:
            try:
                values["NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte"] = values["NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte"].replace("/", "")
                values["DESENHO"] = values["DESENHO"].replace("\n", "").replace('/', '')
                mat = DataFrame(
                    {"TAG": [values["NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte"]], "STS": [values["Status"]], "TIPI": [values["DESENHO"]],
                     "TIPO": [values["TIPO"]], "REV": ["-"], "A": ["-"], "B": ["-"], "C": ["-"], "D": ["-"], "E": ["-"],
                     "F": ["-"],
                     "ELEV": [desc], "NOTA": ["-"], "QUANT": [1]})
                df = df.append(mat, ignore_index=True)
            except KeyError:
                dir_file_txt = create_txt_file(tmp, ';'.join(list(arq_rows.columns)), 'CABEÃƒÂ¯Ã‚Â¿Ã‚Â½ALHO DO ARQUIVO ESTÃƒÂ¯Ã‚Â¿Ã‚Â½ ERRADO: O correto ÃƒÂ¯Ã‚Â¿Ã‚Â½ NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte;TIPO;Status;DESENHO;\nE vocÃƒÂ¯Ã‚Â¿Ã‚Â½ enviou:', 'header_errado.txt')
                return dir_file_txt
    df.dropna(subset=["TAG"], inplace=True)
    df.sort_values(by=["TIPO", "TAG"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df

def create_txt_file(tmp, content_file, file_header, name_file):
    """
    Cria um arquivo txt na pasta temp e retorna o diretorio do mesmo
    param tmp: Pasta tmp criado no comeÃƒÂ¯Ã‚Â¿Ã‚Â½o do codigo
    param content_file: Os dados que quer mandar no corpo do arquivo txt
    param file_header: Um cabeÃƒÂ¯Ã‚Â¿Ã‚Â½alho para o arquivo txt
    param name_file: nome que quer dar para o arquivo txt, sempre colocar .txt no final do nome do arquivo
    return: Retorna o diretÃƒÂ¯Ã‚Â¿Ã‚Â½rio do arquivo criado
    """
    dir_file = ospath.join(tmp, name_file)
    arq = open(dir_file, mode="a", encoding="UTF-8")
    arq.write(file_header)
    arq.write(content_file)
    arq.close()
    return dir_file

def input_lst_sec(file, tmp, df=DataFrame({})):
    """
    Arquivo de entrada para gerar a lista de secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios
    LISTA-SECUNDÃƒÂ¯Ã‚Â¿Ã‚Â½RIOS

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    df : DataFrame, optional
        Dados de arquivos anteriores. The default is DataFrame({}).

    Raises
    ------
    Exception
        DESCRIPTION.

    Returns
    -------
    df : DataFrame
        Dados do arquivo.

    """
    # abre o arquivo e pega as linhas, se nÃƒÂ¯Ã‚Â¿Ã‚Â½o abrir gera erro
    try:
        # tenta abrir o arquivo de 2 formas para pegar seus dados
        try:
            arq_rows = open(file, encoding='UTF-8').readlines()
        except:
            arq_rows = open(file).readlines()
        rows = [[y for y in x.replace(';=', '=').replace('\ufeff', '').split(";") if y != "\n"] for x in arq_rows]  # tira todos
        # os bugs q vieram ao abrir o arquivo e deixa tudo organizado em listas cada linha
        fix_header = ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'D', 'E', 'F', 'ELEV', 'NOTA', 'QUANT']
        arq_rows = DataFrame(rows[1:], columns=rows[0])  # separa o cabeÃƒÂ¯Ã‚Â¿Ã‚Â½alho do conteudo e deixa no formato de DataFrame
    except:
        raise Exception("Aviso", f"Arquivo {file} nÃƒÂ¯Ã‚Â¿Ã‚Â½o pode ser lido!")
    if not df.empty:  # se o dataframe nÃƒÂ¯Ã‚Â¿Ã‚Â½o estiver vazio
        if list(df.columns) != fix_header:  # vai verificar se as colunas estÃƒÂ¯Ã‚Â¿Ã‚Â½o corretas
            raise Exception("CabeÃƒÂ¯Ã‚Â¿Ã‚Â½alho errado, o esperado seria ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'D', 'E', 'F', ELEV', 'NOTA', 'QUANT']")
    else:  # entra aqui se o dataframe vir como vazio
        # prepara o dataframe com o nome das colunas
        df = DataFrame({"TAG":[nan], "STS":[nan], "TIPI":[nan], "TIPO":[nan], "REV":[nan], "A":[nan], "B":[nan],
                        "C":[nan], 'D':[nan], 'E':[nan], 'F':[nan], "ELEV":[nan], "NOTA":[nan], "QUANT":[nan]})
    for index, values in arq_rows.iterrows():  # percorre o df formado pelos dados que veio do arquivo txt
        if values["NOTAS"] == " ":
            values["NOTAS"] = "-"
        try:
            mat = DataFrame({"TAG":[values["NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte"]], "STS":[values["Status"]], "TIPI":[values["TÃƒÂ¯Ã‚Â¿Ã‚Â½pico"]],
                             "TIPO":[values["Tipo"]], "REV":[values["REVISÃƒÂ¯Ã‚Â¿Ã‚Â½O DO SUPORTE"]], "A":[values["A"]],
                             "B":[values["B"]], "C":[values["C"]], "D": [values["D"]], "E": [values["E"]], "F": [values["F"]], "ELEV":[values["ElevaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o"]],
                            "NOTA":[values["NOTAS"]], "QUANT":[1]})
        except KeyError:
            try:
                mat = DataFrame(
                    {"TAG": [values["Numero do Suporte"]], "STS": [values["Status"]], "TIPI": [values["Tipico"]],
                     "TIPO": [values["Tipo"]], "REV": [values["REVISAO DO SUPORTE"]], "A": [values["A"]],
                     "B": [values["B"]], "C": [values["C"]], "D": [values["D"]], "E": [values["E"]], "F": [values["F"]],
                     "ELEV": [values["Elevacao"]],
                     "NOTA": [values["NOTAS"]], "QUANT": [1]})
            except KeyError:
                dir_file_txt = create_txt_file(tmp, ';'.join(list(arq_rows.columns)), 'CORRIJA O CABEÃƒÂ¯Ã‚Â¿Ã‚Â½ALHO DO SEU ARQUIVO\nO correto ÃƒÂ¯Ã‚Â¿Ã‚Â½: ITEM;NÃƒÂ¯Ã‚Â¿Ã‚Â½mero do Suporte;Status;TÃƒÂ¯Ã‚Â¿Ã‚Â½pico;Tipo;REVISÃƒÂ¯Ã‚Â¿Ã‚Â½O DO SUPORTE;A;B;C;D;E;F;ElevaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o;NOTAS;\ne vocÃƒÂ¯Ã‚Â¿Ã‚Â½ enviou: ', 'header_errado.txt')
                return dir_file_txt
        df = df.append(mat, ignore_index=True)  # vai jogando os dados pro dataframe
    # ORGANIZAÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½O DE DATAFRAME
    df.dropna(subset=["TAG"], inplace=True)
    df.sort_values(by=["TIPO", "TAG"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df


def verify_rev_sup(rev_sup, pd_series, dict_check):
    """
    Atualiza o numero da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o do suporte.

    Parameters
    ----------
    rev_sup : int, str
        Int para revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual, str para suporte especial.
    pd_series : Series
        Linha da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    dict_check : dict
        DicionÃƒÂ¯Ã‚Â¿Ã‚Â½rios com a coluna e o valor que devem ser verificados.

    Returns
    -------
    rev_sup : int, str
        RevisÃƒÂ¯Ã‚Â¿Ã‚Â½o atualizada.
    check : int
        DESCRIPTION.

    """
    check = 0
    if type(rev_sup) == int:
        for j, value in dict_check.items():
            if verificar_valores(pd_series[j], value):
                rev_sup += 1
                check = 1
                break
    return rev_sup, check
    

def output_lst_sec_sheet0(df, pyxl_sheet, pd_sheet, eng=False, only_dif=False, **kwargs):
    """
    Primeira aba da lista de secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios. (General Report, RelatÃƒÂ¯Ã‚Â¿Ã‚Â½rio Geral)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar a lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    """
    max_column = 17
    if eng:  # se for em ingles a lista de status fica em ingles
        status_list = ('-', 'REVIEW', 'MANUFACTURE', 'SEE DRAWING')
    else:
        status_list = ('-', 'REVISA', 'FABRICA', 'VER DESENHO')
    dict_all_weigth = {}
    changes = {'ELEV': [], 'PESO': []}
    try:
        if kwargs.get('df_weigth').size:
            df_weigth = kwargs['df_weigth']  # dicionario com que tem todos os dados relacionado a peso por tag
            for i, row in df_weigth.iterrows():  # cria uma lista por cada tag
                dict_all_weigth[row['TAG']] = []
            if df_weigth.size:  # sÃƒÂ¯Ã‚Â¿Ã‚Â½ verificando se o dicionario ÃƒÂ¯Ã‚Â¿Ã‚Â½ existente mesmo
                for i, row in df_weigth.iterrows():  # se for guarda os pesos por tag para depois somar
                    dict_all_weigth[row['TAG']].append(round(row["QUANT"]*row["PESO"], 2))  # adiciona o peso de acordo com a tag do dicionario
    except AttributeError:
        print("nada de peso")
    for index, row in df.iterrows():  # percorre o df com todos os dados do arq txt
        loc = pyxl_sheet.max_row+1  # ??
        ind = get_ind(pd_sheet, 0, row["TAG"])
        max_value = get_max_value(pd_sheet, 0, row["TAG"], 11, 12)
        dif_value = int(row['QUANT'] - max_value)
        rev_sup, check = 0, -1
        weigth = sum(dict_all_weigth[row['TAG']])
        if ind != None:
            if 'SPECIAL' in row['TIPO']:
                dict_check = {1:row['TIPI'], pd_sheet.shape[1] - 2: weigth}
                rev_sup, check = verify_rev_sup(0, pd_sheet.iloc[ind], dict_check)
                rev_sup = status_list[3]
            else:
                try:
                    rev_sup = int(pd_sheet[pd_sheet[0]==row["TAG"]][4].iloc[0])
                except:
                    rev_sup = 'Error'
                dict_check = {1:row['TIPI'], 2:row['TIPO'], 5:row['A'], 6:row['B'],
                              7:row['C'], 8:row['D'], 9:row['E'], 10:row['F'], pd_sheet.shape[1] - 2: weigth}
                rev_sup, check = verify_rev_sup(rev_sup, pd_sheet.iloc[ind], dict_check)
        else:
            rev_sup = row['REV']
        status = get_status(check, status_list)
        dif_weigth = differences_weigth_or_elev(pd_sheet, row['TAG'], weigth, 'weigth')
        if dif_weigth == 1:
            if not str(rev_sup) != str(row['REV']):
                rev_sup = rev_sup + 1
            changes['PESO'].append(row['TAG'])
        dif_elev = differences_weigth_or_elev(pd_sheet, row['TAG'], row['ELEV'], 'elev')
        if dif_elev == 1:
            if str(rev_sup) != str(row['REV']):
                ...
            else:
                rev_sup = rev_sup + 1
            changes['ELEV'].append(row['TAG'])
        dict_values = {1:row['TAG'], 2:row['TIPI'], 3:row['TIPO'], 4:row['ELEV'],
                       5:rev_sup, 6:row['A'], 7:row['B'], 8:row['C'], 9:row['D'],
                       10:row['E'], 11: row['F'],
                       12:max_value, 13:row['QUANT'], 14:dif_value, 15:status, 16: weigth,
                       17:row['NOTA']}
        update_cells(pyxl_sheet, loc, dict_values)
        update_cells(pyxl_sheet, loc, dict_values)
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.
        format_cells(pyxl_sheet, loc, max_column, 30, [])
    if only_dif:
        return changes


def output_lst_sec_sheet1(df, pyxl_sheet, pd_sheet, rev_column, revision, changes, eng=False):
    """
    Segunda aba da lista secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios.
    (Appendix I Review Report, Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es)

    Parameters
    ----------
    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    rev_column : int
        Coluna da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar a lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    """
    max_column = rev_column+1
    if eng:
        status = 'SEE DRAWING'
    else:
        status = 'VER DESENHO'
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row+1  # linha que estÃƒÂ¯Ã‚Â¿Ã‚Â½ sendo preenchida no template
        ind = get_ind(pd_sheet, 0, row["TAG"])  # indice do df do template antigo
        rev_value, old_values = discover_rev(pd_sheet, row['TAG'], rev_column, row, 11, revision=revision)
        if old_values:
            if old_values[rev_column - 1] != '-':
                if int(rev_value) == int(old_values[rev_column - 1]):  # se a revisÃƒÂ¯Ã‚Â¿Ã‚Â½o foi a mesma que a ultima verifica se mudou peso e elevaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
                    for types in changes:
                        if row['TAG'] in changes[types]:
                            rev_value = rev_value + 1
        if 'SPECIAL' in row['TIPO']:
            rev_sup = status
        else:
            if ind != None:  # se tiver indice do df do template antigo pega a revisÃƒÂ¯Ã‚Â¿Ã‚Â½o do suporte que vem dele
                try:
                    rev_sup = int(pd_sheet.iloc[ind][3])
                    if int(rev_value) != int(old_values[rev_column - 1]):
                        rev_sup = rev_sup + 1
                except ValueError:
                    rev_sup = pd_sheet.iloc[ind][3]
            else:  # se nÃƒÂ¯Ã‚Â¿Ã‚Â½o tiver indÃƒÂ¯Ã‚Â¿Ã‚Â½ce no antigo, pega a revisÃƒÂ¯Ã‚Â¿Ã‚Â½o que veio do arquivo txt mesmo
                rev_sup = row['REV']
        dict_values = {1:row['TAG'], 2:row['TIPI'], 3:row['TIPO'], 4:rev_sup,
                       5:row['A'], 6:row['B'], 7:row['C'], 8:row['D'], 9:row['E'], 10:row['F'],
                       rev_column: rev_value, rev_column+1:row['NOTA']}
        dict_values.update(old_values)
        update_cells(pyxl_sheet, loc, dict_values)
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.
        format_cells(pyxl_sheet, loc, max_column, 30, [])


def differences_weigth_or_elev(sheet_old, tag_current, element, type_element):
    """
    FunÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o de comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o de elevaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o, antiga/nova.

    Parameters
    ---------

    sheet_old: df da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior
    tag_current: tag usada para pesquisa no df de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior para comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
    elev: dado usado para comparar a elevaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
    """
    if type_element == 'elev':
        index = 3
    else:
        index = sheet_old.shape[1] - 2
    pick_line_verif = sheet_old.loc[sheet_old[0]==tag_current]
    if not pick_line_verif.empty:
        if str(pick_line_verif[index].values[0]) != str(element):
            return 1
        else:
            return 0
    else:
        return 0


def discover_rev(sheet_old, tag, column_rev_finish, line, column_rev_initial, revision):
    """
    Nova funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que descobre o nÃƒÂ¯Ã‚Â¿Ã‚Â½mero da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual e entrega os valores das revisÃƒÂ¯Ã‚Â¿Ã‚Â½es passadas para
    colocar no template de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atualizado.

    Parameters
    ---------
    sheet_old: dataframe com os dados da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior
    tag: tag atual que estÃƒÂ¯Ã‚Â¿Ã‚Â½ sendo percorrido para efetuar a pesquisa no df de rev anterior
    column_rev_finish: coluna da nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o
    column_rev_initial: coluna padrÃƒÂ¯Ã‚Â¿Ã‚Â½o que estÃƒÂ¯Ã‚Â¿Ã‚Â½ a primeira revisÃƒÂ¯Ã‚Â¿Ã‚Â½o
    revision: nÃƒÂ¯Ã‚Â¿Ã‚Â½mero de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o que foi selecionado no front
    """
    rev = 0
    old_values = {}
    if revision != 0:
        sheet_old = sheet_old.rename(columns={0: 'TAG', 1: 'TIPI', 2: 'TIPO', 3: 'REV_SUP', 4: 'A', 5: 'B', 6: 'C', 7: 'D', 8: 'E', 9: 'F'})
        pick_line = sheet_old.query(f"TAG == '{tag}' ")
        if pick_line.empty:
            for j in range(column_rev_initial - 1, column_rev_finish - 1):
                old_values[j + 1] = '-'
            rev = 0
        else:
            for i, row in pick_line.iterrows():
                if str(line['TAG']) != str(row['TAG']):
                    rev = 1
                if str(line['TIPI']) != str(row['TIPI']):
                    rev = 1
                if str(line['TIPO']) != str(row['TIPO']):
                    rev = 1
                if line['A'] != row['A']:
                    rev = 1
                if line['B'] != row['B']:
                    rev = 1
                if line['C'] != row['C']:
                    rev = 1
                if line['D'] != row['D']:
                    rev = 1
                if line['E'] != row['E']:
                    rev = 1
                if line['F'] != row['F']:
                    rev = 1
                for j in range(column_rev_initial - 1, column_rev_finish - 1):
                    old_values[j + 1] = row[j]
            rev = old_values[column_rev_finish - 1] + rev
    return rev, old_values


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def new_lst_sec(self, path, template, rev, eng=False, celery=False):
    """
        Gera a nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o de materiais secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios + lista de secundÃƒÂ¯Ã‚Â¿Ã‚Â½rios com coluna de Peso

        Parameters
        ----------
        self: shared_task
            Acompanha o processo de modo assÃƒÂ¯Ã‚Â¿Ã‚Â½ncrono.
        path : str
            Caminho da pasta com os arquivos de entrada.
        template : str
            Caminho do arquivo de template.
        rev : int
            Valor da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
        eng : bool, optional
            OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    """
    df = DataFrame({})
    df2 = DataFrame({})
    tmp = create_path()
    if ospath.isfile(path):
        path = ospath.dirname(path)
    list_dir = [ospath.join(path, x) for x in listdir(path)]
    tam = len(list_dir)
    if celery:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, tam, 'Carregando os arquivos de entrada')
    c = 1
    for file in list_dir:
        if 'LISTA-SECUNDARIOS_ESPECIAIS' in file:
            df2 = input_lst_sec_esp(file, tmp=tmp, df=df2, eng=eng)
            if type(df2) == str:
                return zip_path(tmp)
        elif 'LISTA-SECUNDARIOS' in file:
            # entra na funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que transforma os dados do arquivo txt em um dataframe organizado
            df2 = input_lst_sec(file, tmp, df=df2)
            if type(df2) == str:
                return zip_path(tmp)
        elif '.txt' in file:
            # entra na funÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o que faz um dataframe dos materiais
            df = input_mat_sec(file, df=df, eng=eng, tmp=tmp)
            if type(df) == str:  # se o retorno for uma string ÃƒÂ¯Ã‚Â¿Ã‚Â½ pq ÃƒÂ¯Ã‚Â¿Ã‚Â½ o diretorio de um arquivo txt
                return zip_path(tmp)  # retorna o arquivao zipado
        if celery:
            progress_recorder.set_progress(c, tam, 'Carregando os arquivos de entrada')
    error_in_pecas = verify_pecas_quant_int(df, tmp)
    if type(error_in_pecas) == str:
        return zip_path(tmp)
    df1_2 = df.copy()
    sum_df = df.groupby(['CODA1'], as_index=False).sum()
    df.drop_duplicates(['CODA1'], inplace=True)
    df.reset_index(inplace=True, drop=True)
    df['QUANT'] = sum_df['QUANT']
    pyxl_wb, pd_wb, title_list, rev_column_mat, rev_column_sec = new_revision(template, rev, 'new_lst_sec',
                                                                              error_pd=True, two_rev_col=True)
    tam = len(title_list)
    if celery:
        progress_recorder.set_progress(0, tam, 'Atualizando as abas do documento')
    c = 1
    pd_wb = ExcelFile(pd_wb, engine='openpyxl')
    changes_p_e = {}
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
        if pd_sheet.empty:
            pd_sheet = DataFrame(columns=[x for x in range(37)])
        if title == title_list[0]:
            # preenche a folha general report sec
            changes_p_e = output_lst_sec_sheet0(df2, pyxl_sheet, pd_sheet, eng=eng, only_dif=True, df_weigth=df1_2)
        elif title == title_list[1]:
            # preenche a folha Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es sec
            output_lst_sec_sheet1(df2, pyxl_sheet, pd_sheet, rev_column_sec, revision=rev, changes=changes_p_e, eng=eng)
        elif title == title_list[2]:
            # preenche a folha de general report mat
            output_mat_sec_sheet0(df, pyxl_sheet, pd_sheet, eng=eng)
        elif title == title_list[3]:
            # preenche a folha Anexo I Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es mat
            output_mat_sec_sheet1(df, pyxl_sheet, pd_sheet, rev_column_mat)
        elif title == title_list[4]:
            # preenche a folha Anexo II Relat RevisÃƒÂ¯Ã‚Â¿Ã‚Â½es mat
            output_mat_sec_sheet2(df1_2, pyxl_sheet)
        if celery:
            progress_recorder.set_progress(c, tam, 'Atualizando as abas do documento')
        c += 1
    if celery:
        progress_recorder.set_progress(0, 1, 'Revisando as abas do documento')
    dict_keys = {0: [1, 1], 1: [1, 1], 2: [1, 1], 3: [1, 1], 4: [1, 2]}
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'A', 'B', rev, eng=eng, dict_keys=dict_keys, linha_inicial=12,
                            title_list=title_list, tipo_lista='new_lst_sec')
    if celery:
        progress_recorder.set_progress(1, 1, 'Revisando as abas do documento')
    new_template = ospath.join(tmp, f'rev{rev}-' + ospath.split(template)[-1])  # muda nome do arquivo para o numero da rev atual
    pyxl_wb.save(new_template)
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file


def verify_pecas_quant_int(df, tmp):
    """
    Verifica se a quantidade de peÃƒÂ¯Ã‚Â¿Ã‚Â½as estÃƒÂ¯Ã‚Â¿Ã‚Â½ em numeros inteiros
    @param df: pandas.DataFrame
    @return: True se conseguiu converter, False se deu erro na conversÃƒÂ¯Ã‚Â¿Ã‚Â½o
    """
    list_pecas_error = []
    for index, row in df.iterrows():
        if 'P' in row['UNID']:
            if not float(row['QUANT']).is_integer():
                list_pecas_error.append(f"Suporte: {row['TAG']}  |  CÃƒÂ¯Ã‚Â¿Ã‚Â½digo do material: {row['CODA1']}")
    if len(list_pecas_error) > 0:
        dir_file_txt = create_txt_file(tmp, ', \n'.join(list_pecas_error), 'CONTEM CÃƒÂ¯Ã‚Â¿Ã‚Â½DIGOS QUE TEM UNIDADE PEÃƒÂ¯Ã‚Â¿Ã‚Â½A MAS A QUANTIDADES NÃƒÂ¯Ã‚Â¿Ã‚Â½O ÃƒÂ¯Ã‚Â¿Ã‚Â½ INTEIRA\n', 'pecas_com_erro.txt')
        return dir_file_txt
    else:
        return True


def input_lst_iso(file):
    """
    Arquivo de entrada para gerar a lista de isolamento.

    Parameters
    ----------
    file : str
        Caminho do arquivo .xlsx

    Raises
    ------
    Exception
        Caso o arquivo fornecido nÃƒÂ¯Ã‚Â¿Ã‚Â½o seja xlsx.

    Returns
    -------
    mat1 : DataFrame
        Dados do arquivo.

    """
    try:
        pd_wb = ExcelFile(file)
    except:
        raise Exception('Arquivo precisa ser um excel!')
    mat1 = pd_wb.parse(sheet_name=pd_wb.sheet_names[0], skiprows=1, header=None) 
    mat1[4] = mat1[4].astype("str")
    for index, row in mat1.iterrows():
        mat1[0].at[index] = row[0].replace('/', '')
        mat1[1].at[index] = row[1]
        mat1[4].at[index] = row[4].replace('degC', '')
        mat1[7].at[index] = verifica_valor(row[7], float)
    mat1[8] = [row[5]+", "+row[4]+", "+row[6] for index, row in mat1.iterrows()]
    mat1[9] = [str(row[1])+", "+str(row[5])+", "+str(row[4]) for index, row in mat1.iterrows()]
    mat1[10] = [str(row[1])+", "+str(row[3]) for index, row in mat1.iterrows()]
    return mat1


def output_lst_iso_sheet0(df, pyxl_sheet, pd_sheet, eng=False):
    """
    Primeira aba da lista de isolamento.
    (General Report, RelatÃƒÂ¯Ã‚Â¿Ã‚Â½rio Geral)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    pd_sheet : DataFrame
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar a lista em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    """
    max_column = 12
    if eng:
        status_list = ("-", "PURCHASE", "REMAINING/LEFTOVERS")
    else:
        status_list = ("-", "COMPRA", "SOBRA")
    df2 = df.copy()
    df2.sort_values(by=[8], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    sum_df = df2.groupby([8], as_index=False).sum()
    df2.drop_duplicates([8], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    df2[7] = sum_df[7]
    for index, row in df2.iterrows():
        loc = pyxl_sheet.max_row + 1
        max_value = get_max_value(pd_sheet, 12, row[8], 6, 7)
        dif_value = round(row[7] - max_value, 2)
        if "Tub" in row[5]:
            unid = 'm'
        else:
            unid = 'pÃƒÂ¯Ã‚Â¿Ã‚Â½'
        status = get_status(dif_value, status_list)
        dict_values = {1:'-', 2:row[5], 3:row[4], 4:unid, 5:'-', 6:row[6],
                       7:round(max_value, 2), 8:round(row[7],2), 9:dif_value,
                       10:status, 11:'-', 12:'-', 13:row[8]}
        update_cells(pyxl_sheet, loc, dict_values) 
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.        
        format_cells(pyxl_sheet, loc, max_column, 30, [2])


def output_lst_iso_sheet1(df, pyxl_sheet):
    """
    Segunda aba da lista de isolamento.
    (Appendix II Line Report, Anexo II Relat Total Linha)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = 8
    df2 = df.copy()
    df2.sort_values(by=[9], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    sum_df = df2.groupby([9], as_index=False).sum()
    df2.drop_duplicates([9], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    df2[7] = sum_df[7]
    for index, row in df2.iterrows():
        loc = pyxl_sheet.max_row+1
        if "Tub" in row[5]:
            unid = 'm'
        else:
            unid = 'pÃƒÂ¯Ã‚Â¿Ã‚Â½'
        dict_values = {1:row[1], 2:'-', 3:row[5], 4:row[4], 5:unid, 6:row[7],
                       7:'-', 8:row[6], 9:row[9]}
        update_cells(pyxl_sheet, loc, dict_values) 
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.        
        format_cells(pyxl_sheet, loc, max_column, 30, [3])


def output_lst_iso_sheet2(df, pyxl_sheet):
    """
    Terceira aba da lista de isolamento.
    (Appendix III Iso List, Anexo III Lista Iso)

    Parameters
    ----------
    df : DataFrame
        Dados de entrada.
    pyxl_sheet : openpyxl.worksheet.worksheet.Worksheet
        Aba do arquivo da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.

    """
    max_column = 4
    df2 = df.copy()
    df2.sort_values(by=[10], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    sum_df = df2.groupby([10], as_index=False).sum()
    df2.drop_duplicates([10], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    df2[7] = sum_df[7]
    for index, row in df2.iterrows():
        loc = pyxl_sheet.max_row+1
        dict_values = {1:index+1, 2:row[1], 3:row[3], 5:row[10]}
        update_cells(pyxl_sheet, loc, dict_values) 
        #FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o das cÃƒÂ¯Ã‚Â¿Ã‚Â½lulas.        
        format_cells(pyxl_sheet, loc, max_column, 30, [])


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def lst_iso(self, in_file, template, rev, eng=False):
    """
    Gera a nova revisÃƒÂ¯Ã‚Â¿Ã‚Â½o da lista de isolamento.

    Parameters
    ----------
    self: shared_task
        Acompanha o processo de modo assÃƒÂ¯Ã‚Â¿Ã‚Â½ncrono.
    in_file : str
        Caminho do arquivo .xlsx que serÃƒÂ¯Ã‚Â¿Ã‚Â½ utilizado como entrada.
    template : str
        Caminho do arquivo serÃƒÂ¯Ã‚Â¿Ã‚Â½ utilizado como template.
    rev : int
        Valor da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual.
    eng : bool, optional
        OpÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o para gerar em inglÃƒÂ¯Ã‚Â¿Ã‚Â½s. The default is False.

    """
    tmp = create_path()
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 1, 'Carregando o arquivo de entrada')
    df = input_lst_iso(in_file)#(ospath.join(in_file,listdir(in_file)[0]))
    progress_recorder.set_progress(1, 1, 'Carregando o arquivo de entrada')
    pyxl_wb, pd_wb, title_list, rev_column = new_revision(template, rev, 'lst_iso')
    tam = len(title_list)
    progress_recorder.set_progress(0, tam, 'Atualizando as abas do documento')
    c = 1
    for title in title_list:
       pyxl_sheet = pyxl_wb[title]
       pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
       if pd_sheet.empty:
           pd_sheet = DataFrame(columns=[x for x in range(37)])
       if title == title_list[0]:
           output_lst_iso_sheet0(df, pyxl_sheet, pd_sheet, eng=eng)
       elif title == title_list[1]:
           output_lst_iso_sheet1(df, pyxl_sheet)
       elif title == title_list[2]:
           output_lst_iso_sheet2(df, pyxl_sheet)
       progress_recorder.set_progress(c, tam, 'Atualizando as abas do documento')
       c += 1
    dict_keys = {0:[13,13], 1:[9,9], 2:[5,5]}
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'A', None, rev, eng=eng, dict_keys=dict_keys, linha_inicial=12,
                            title_list=title_list, tipo_lista='lst_iso')
    new_template = ospath.join(tmp, f'rev{rev}-'+ospath.split(template)[-1])
    pyxl_wb.save(new_template)
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file


def create_column_revision(sheet, rev, rev_column):
    """
    FunÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½ozinha que cria a coluna da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o atual ou so arruma a data da mesma
    sheet = Folha do template que estÃƒÂ¯Ã‚Â¿Ã‚Â½ sendo verificada a revisÃƒÂ¯Ã‚Â¿Ã‚Â½o
    rev = NÃƒÂ¯Ã‚Â¿Ã‚Â½mero da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o que o usuario alertou no front end da ferramenta
    rev_column = NÃƒÂ¯Ã‚Â¿Ã‚Â½mero da coluna que esta localizada a de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o
    """
    if rev > 0:
        # FormataÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o da coluna de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o.
        if rev_column != 0:
            sheet.insert_cols(rev_column, 1)
            sheet.column_dimensions[gcl(rev_column)].width = 13
            sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"),
                                                                      bottom=Side(style="thin"))
            sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"),
                                                                       bottom=Side(style="thin"))
            sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
            sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center",
                                                                             wrapText=True)
            sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
            sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                                       right=Side(style="thin"),
                                                                       bottom=Side(style="thin"))
    else:
        rev_column -= 1
        sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    return rev_column

@shared_task(bind=True, name='engenharia.lst_mont')
def lst_mont(self, path, template, rev, debug=False):
    """
    Gera a lista de montagem do matlist
    Parameters
    ----------
    path: diretorio do arquivo txt
    template: diretorio do template excel
    rev: numero de revisao

    Returns
    -------
    diretorio da pasta temp
    """
    if not debug:
        progress = ProgressRecorder(lst_mont)
        progress.set_progress(1, 4, 'Iniciando a geraÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o da lista')
    tmp = create_path()
    if not debug:
        progress.set_progress(2, 4, 'Organizando os dados do arquivo txt')
    df = read_txt_list_mont_to_df(path, tmp)
    if not type(df) == str:
        if not debug:
            progress.set_progress(3, 4, 'Fazendo comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o dos dados')
        df_compare = compare_lst_mont(template, df, rev, tmp)
        if not type(df_compare) == str:
            if not debug:
                progress.set_progress(4, 4, 'Preenchendo o arquivo')
            fill_excel_new_revision(df_compare, tmp)
    return zip_path(tmp)


def compare_lst_mont(template, df, rev, tmp):
    """
    Faz a comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o dos dados atuais com os dados do excel da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior
    Parameters
    ----------
    template: template excel com os dados da revisÃƒÂ¯Ã‚Â¿Ã‚Â½o anterior
    df: DataFrame com os dados do arquivo txt atual
    rev: numero de revisÃƒÂ¯Ã‚Â¿Ã‚Â½o selecionada
    tmp: pasta temp para guardar arquivo de erro caso tenha

    Returns
    -------
    DataFrame com as comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½es feitas ou diretorio de um arquivo txt que estÃƒÂ¯Ã‚Â¿Ã‚Â½ avisando os erros
    """
    df_rev_ant = read_excel(template, sheet_name='Horizontal', header=9, usecols='A:P').replace({nan: None})
    if len(df_rev_ant.columns) == len(all_cols_in_df):
        df_rev_ant.columns = all_cols_in_df
        new_df = DataFrame(columns=all_cols_in_df + [col_unique])
        new_rows = DataFrame(columns=all_cols_in_df + [col_unique])
        df_rev_ant[col_unique] = [f'{row[col_tag_secundario]}-{row[col_tipo]}-{row[col_dc]}-{int(round(float(row[col_l]), 0))}-' \
                                  f'{int(round(float(row[col_h]), 0))}-{row[col_diam_sup]}-{row[col_isometrico]}'
                                  for index, row in df_rev_ant.iterrows()]
        for index, row in df.iterrows():
            if rev == 0:
                for col in all_cols_in_df:
                    row[col] = json.dumps({key_status_comp_lst_mont: status_same, key_value_comp_lst_mont: row[col]})
                new_df = new_df.append(row)
            else:
                search = df_rev_ant.query(f"{col_unique} == '{row[col_unique]}'")
                if not search.empty:
                    row_search = search.iloc[0]
                    value_status = '-' if row_search[col_status] != 'CANCELADO' else 'COMPRA'
                    status = status_same if row_search[col_status] != 'CANCELADO' else status_update
                    row[col_status] = json.dumps(
                        {key_status_comp_lst_mont: status, key_value_comp_lst_mont: value_status})
                    for col in cols_verify_update:
                        if col in cols_used_unique:
                            status = status_same
                        else:
                            # Comparar como strings diretamente
                            status = status_update if str(row[col]) != str(row_search[col]) else status_same
                        row[col] = json.dumps({key_status_comp_lst_mont: status, key_value_comp_lst_mont: row[col]})
                    new_df = new_df.append(row)
                    df_rev_ant.drop([row_search.name], axis=0, inplace=True)
                else:
                    for col in all_cols_in_df:
                        row[col] = json.dumps({key_status_comp_lst_mont: status_new, key_value_comp_lst_mont: row[col]})
                    new_rows = new_rows.append(row)
        if rev > 0:
            for index, row in df_rev_ant.iterrows():
                row[col_status] = json.dumps({key_status_comp_lst_mont: status_cancel, key_value_comp_lst_mont: 'CANCELADO'})
                for col in cols_verify_update:
                    row[col] = json.dumps({key_status_comp_lst_mont: status_cancel, key_value_comp_lst_mont: row[col]})
                new_df = new_df.append(row)
            new_df = concat([new_rows, new_df], ignore_index=False)
        return new_df
    else:
        return create_txt_file(tmp, f'REVEJA SEU TEMPLATE POIS O NÃƒÂ¯Ã‚Â¿Ã‚Â½MERO DE COLUNAS NÃƒÂ¯Ã‚Â¿Ã‚Â½O BATE COM O PADRÃƒÂ¯Ã‚Â¿Ã‚Â½O\n', 'ERRO DE TEMPLATE:\n',
                               'error_template.txt')


def fill_excel_new_revision(df_comp, tmp):
    """
    Preenche o excel com os dados do dataframe de comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o
    Parameters
    ----------
    df_comp: DataFrame com a comparaÃƒÂ¯Ã‚Â¿Ã‚Â½ÃƒÂ¯Ã‚Â¿Ã‚Â½o dos dados ja feita

    Returns
    -------
    None
    """
    wb_template = load_workbook(dir_template_lst_xlsx)
    sheet = wb_template['Horizontal']
    align_cells = Alignment(horizontal='center', vertical='center', wrap_text=True)
    border_format = Border(top=Side(style="thin"),
                           left=Side(style="thin"),
                           right=Side(style="thin"),
                           bottom=Side(style="thin"))
    font_cells = Font(name='Verdana', size=12)
    font_format_strike = Font(strikethrough=True, name='Verdana', size=12)
    line_insert_datas = line_start_content_template_lst_mont
    for index, row in df_comp.iterrows():
        sheet.row_dimensions[line_insert_datas].height = 30
        for col in all_cols_in_df:
            datas_cell = json.loads(str(row[col]))
            font_format = font_cells if datas_cell[key_status_comp_lst_mont] != status_cancel else font_format_strike
            color_bg = 'FFFFFF' if datas_cell[key_status_comp_lst_mont] == status_same else 'FFFF00'
            cell = sheet.cell(column=map_index_cols_lst_mont[col], row=line_insert_datas)
            cell.value = datas_cell[key_value_comp_lst_mont]
            cell.border = border_format
            cell.fill = PatternFill(start_color=color_bg,
                                    end_color=color_bg,
                                    fill_type='solid')
            cell.font = font_format
            cell.alignment = align_cells
        line_insert_datas += 1
    dir_file = ospath.join(tmp, 'teste.xlsx')
    wb_template.save(dir_file)


from typing import Union, Tuple
import json
import os
from pathlib import Path

col_tag_secundario = 'Tag do Secundario'
col_tipo = 'Tipo'
col_dc = 'DC'
col_l = 'L(mm)'
col_h = 'H(mm)'
col_diam_sup = 'Diam. Suporte'
col_isometrico = 'Isometrico'
col_unique = 'Unique_ID'

def read_txt_list_mont_to_df(file_path: str, tmp_dir: str) -> Union[pd.DataFrame, str]:
    """
    LÃª um arquivo TXT de lista de montagem e converte para DataFrame.
    
    Args:
        file_path: Caminho do arquivo TXT de entrada
        tmp_dir: Diretario temporÃ¡rio para salvar arquivos de erro
        
    Returns:
        DataFrame com os dados formatados ou caminho para arquivo de erro
    """
    # Verificações iniciais
    if not os.path.exists(file_path):
        return _create_error_file(tmp_dir, "Arquivo nÃ£o encontrado", "ERRO:", "error_file_not_found.txt")
    
    if os.path.getsize(file_path) == 0:
        return _create_error_file(tmp_dir, "Arquivo vazio", "ERRO:", "error_empty_file.txt")

    # Tentativas de leitura com diferentes encodings
    encodings = ['utf-8', 'latin-1', 'cp1252']
    rows = None
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                rows = [line.strip().split(';') for line in f if line.strip()]
            break
        except UnicodeDecodeError:
            continue
    
    if rows is None:
        return _create_error_file(tmp_dir, "NÃ£o foi possível ler o arquivo com os encodings testados",
                                "ERRO DE CODIFICAÃ‡ÃƒO:", "error_encoding.txt")

    # Validação do cabeçalho
    header = [col.strip() for col in rows[0]]
    expected_cols = ['Tag do Secundario', 'Numero Doc', 'Tipo', 'DC', 'Descrição',
                    'L(mm)', 'H(mm)', 'DESP(mm)', 'Diam. Suporte', 'Tag Pipe',
                    'Isometrico', 'X', 'Y', 'Z', '-']
    
    if len(header) != len(expected_cols) or not all(col in header for col in expected_cols):
        return _create_error_file(tmp_dir, 
                                f"Cabeçalho incorreto. Esperado: {expected_cols}\nEncontrado: {header}",
                                "ERRO DE CABEÃ‡ALHO:", "error_header.txt")

    # Processamento dos dados
    processed_data = []
    errors = []
    
    for i, row in enumerate(rows[1:], start=2):  # Linha 2 Ã© o primeiro dado
        if len(row) != len(header):
            errors.append(f"Linha {i}: NÃºmero de colunas incorreto (esperado: {len(header)}, encontrado: {len(row)})")
            continue
            
        try:
            processed_row = _process_row(row, header)
            processed_data.append(processed_row)
        except Exception as e:
            errors.append(f"Linha {i}: Erro ao processar - {str(e)}")

    if errors:
        error_content = "\n".join(errors)
        return _create_error_file(tmp_dir, error_content, "ERROS NO PROCESSAMENTO:", "processing_errors.txt")

    # Criação do DataFrame
    try:
        # Validação extra de estrutura
        if any(len(row) != len(processed_data[0]) for row in processed_data):
            return _create_error_file(tmp_dir,
                                    "Diferença de colunas entre os dados. Verifique se o arquivo estÃ¡ formatado corretamente.",
                                    "ERRO DE ESTRUTURA:", "structure_mismatch.txt")

        # IMPORTANTE: Usar dtype='object' para garantir que todos os dados permaneçam como strings
        df = pd.DataFrame(processed_data, dtype='object')
        
        # Adicionar chave Ãºnica sem tentar fazer conversÃµes numÃ©ricas
        df[col_unique] = df.apply(_generate_unique_key, axis=1)

        # Salva backup dos dados processados
        output_path = os.path.join(tmp_dir, 'processed_data.csv')
        df.to_csv(output_path, index=False)
        return df
    except Exception as e:
        return _create_error_file(tmp_dir, f"Erro ao criar DataFrame: {str(e)}", 
                                "ERRO DE DATAFRAME:", "dataframe_error.txt")


def clean_numeric_value(value: str) -> str:
    """Limpa o valor mantendo-o como string, removendo apenas espaços e caracteres indesejados."""
    if not isinstance(value, str):
        value = str(value)

    # Remove espaços extras e mantém o valor como string
    cleaned = value.strip()

    return cleaned


def _process_row(row: list, header: list) -> dict:
    """Processa uma linha individual do arquivo, mantendo TODOS os valores como strings."""
    row_dict = dict(zip(header, [str(cell).strip() for cell in row]))  # Garante que tudo seja string

    # Remove apenas espaços extras, mantendo valores originais como strings (incluindo unidades)
    for field in ['X', 'Y', 'Z', 'L(mm)', 'H(mm)', 'DESP(mm)', 'Diam. Suporte']:
        if field in row_dict:
            # Remove apenas espaços extras, mantendo o valor original
            row_dict[field] = row_dict[field].strip()
    
    # Campos adicionais - todos como strings
    row_dict['-'] = row_dict.get('-', '-') or '-'
    row_dict['Status'] = 'COMPRA'

    return row_dict


def _generate_unique_key(row: pd.Series) -> str:
    """Gera uma chave única usando os valores originais como strings."""
    # Trate possíves valores nulos/vazios para evitar erros
    tag_sec = str(row.get(col_tag_secundario, '')) or ''
    tipo = str(row.get(col_tipo, '')) or ''
    dc = str(row.get(col_dc, '')) or ''

    # Usar valores diretamente como strings, após limpeza
    l_mm = clean_numeric_value(row.get(col_l, '')) if col_l in row else ''
    h_mm = clean_numeric_value(row.get(col_h, '')) if col_h in row else ''

    diam_sup = str(row.get(col_diam_sup, '')) or ''
    isometrico = str(row.get(col_isometrico, '')) or ''

    return f"{tag_sec}-{tipo}-{dc}-{l_mm}-{h_mm}-{diam_sup}-{isometrico}"


def _create_error_file(tmp_dir: str, content: str, header: str, filename: str) -> str:
    """Cria um arquivo de erro na pasta temporÃ¡ria."""
    error_path = os.path.join(tmp_dir, filename)
    with open(error_path, 'w', encoding='utf-8') as f:
        f.write(f"{header}\n{content}")
    return error_path

