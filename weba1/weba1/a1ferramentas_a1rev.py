# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 16:07:08 2019

@author: luiz.rocha
"""
from openpyxl.utils import column_index_from_string as cifs, get_column_letter as gcl
from openpyxl.styles import PatternFill, Font
from openpyxl import load_workbook
from pandas import ExcelFile, DataFrame, isnull
from copy import copy
from win32com.client import Dispatch
from os import listdir, mkdir, remove, path as ospath
from tempfile import NamedTemporaryFile
from zipfile import ZipFile
from datetime import datetime
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from .models import TbTools, TbRegisters, TbReports, TbDocuments, TbErrors

def fc_extrato(template):
    """
    Prepara o template para revisar fc e extrato.

    Parameters
    ----------
    template : str
        Caminho do arquivo que será revisado.

    Raises
    ------
    Exception
        Caso não tenha um template.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo de FC.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo de Extrato.

    """
    if not template:
        raise Exception("Arquivo está faltando!")
    pyxl_wb, pd_wb = load_workbook(template), ExcelFile(template)
    for title in pyxl_wb.sheetnames:
        if "FC" in title:
            pyxl_sheet = pyxl_wb[title]
            pyxl_sheet.insert_cols(2, 1)
    return pyxl_wb, pd_wb      


def remove_dup_str(remove_list, text):
    """
    Função para remover substrings de uma string apartir de uma lista com as substrings que devem ser removidas.

    Parameters
    ----------
    remove_list : list
        Lista com as strings que serão removidas.
    text : str
        Texto base.

    Returns
    -------
    text : str
        Texto após as remoções.

    """
    for remove_str in remove_list:
        if text.count(remove_str) > 1:
            text = text.replace(remove_str, "", 1)
    return text


def verifica_valor(valor, tipo):
    """
    Verifica se o valor pode ser de outro tipo.

    Parameters
    ----------
    valor : float, str
        Valor que será convertido.
    tipo : TYPE
        Tipo que será aplicado.

    Returns
    -------
    valor : float, str
        Valor convertido.

    """
    try:
        valor = tipo(valor)
    except:
        valor = str(valor)
    
    if type(valor) == str:
        if not valor.isalpha():
            #String com número.
            try:
                if tipo != str:
                    valor = float(valor.replace(",","."))
                    if tipo == int:
                        valor = int(valor)
            except:
                return valor
        elif valor == 'None' or valor == "nan":
            valor = None
    return valor


def verificar_valores(valor1, valor2):
    """
    Verifica se dois valores são diferentes utilizando a
    função verifica_valor().

    Parameters
    ----------
    valor1 : float, str
        Primeiro valor.
    valor2 : float, str
        Segundo valor.

    Returns
    -------
    bool
        retorna True quando os valores são diferentes.

    """
    if isnull(valor1):
        valor1 = None
    if isnull(valor2):
        valor2 = None
    if valor1 == None and valor2 == None:
        return False
    if valor1 != None and valor2 == None:
        return True
    elif valor2 != None and valor1 == None:
        return True

    valor1 = verifica_valor(valor1, float)
    valor2 = verifica_valor(valor2, float)
    if type(valor1) != float or type(valor2) != float:
        valor1 = verifica_valor(valor1, str)
        valor2 = verifica_valor(valor2, str)

    if type(valor1) == float and type(valor2) == float:
        if valor1 != valor2:
            return True
    elif type(valor1) == str and type(valor2) == str:
        if valor1.replace(" ", "").lower() != valor2.replace(" ", "").lower():
            return True
    elif type(valor1) != type(valor2):
        return False
    return False


def carregar_excel(file1, file2):
    """
    Carrega os arquivos de revisão.

    Parameters
    ----------
    file1 : str
        Caminho do arquivo da revisão anterior.
    file2 : str
        Caminho do arquivo da revisão atual.

    Raises
    ------
    Exception
        Caso algum arquivo não possa ser lido.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo da revisão anterior.

    """
    try:
        pd_wb = ExcelFile(file1)
    except:
        raise Exception('Arquivo de revisão anterior deve ter a extensão .xlsx')
    try:
        pyxl_wb = load_workbook(file2)
    except:
        raise Exception('Arquivo de revisão atual deve ter a extensão .xlsx')
    return pyxl_wb, pd_wb


def revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, **kwargs):
    """
    Realiza a revisão entre dois arquivos xlsx.

    Parameters
    ----------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo da revisão anterior.
    key1 : str
        Primeira coluna com ou sem repetição de valores.
    key2 : str
        Segunda coluna sem repetição, caso a primeira tenha repetição.
    rev : int
        Valor da revisão atual.
    **kwargs :
        new_template : bool
            Opção para não revisar independente da revisão.
        linha_inicial : int
            ìndice da linha para começar a revisão.
        dict_keys : dict
            Dicionário contendo os índice da aba e as colunas chave.
        sequential : bool
            Opção para comparar os documentos pela sequência das abas.
        tipo_lista : str
            Tipo da lista que está sendo revisada.
        title_list : list
            Lista com as abas que precisam ser revisadas.
        eng : bool
            Opção para revisar em inglês quando aplicável.
        

    Raises
    ------
    Exception
        Caso alguma chave esteja faltando ou a revisão.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual com as devidas marcações.

    """
    if not key1:
        raise Exception("Chave 1 está faltando!")
    if not key2:
        key2 = key1
    
    key1 = verifica_valor(key1, str)
    if key1 == None:
        raise Exception("Chave 1 deve ser uma letra!")
    key2 = verifica_valor(key2, str)
    if key2 == None:
        raise Exception("Chave 2 deve ser uma letra!")   
    try:
        rev = int(rev)
    except:
        raise Exception("Revisão deve ser um valor inteiro!")
    key1 = cifs(key1)
    key2 = cifs(key2)
    new_template = kwargs.get("new_template")
    lini = kwargs.get("linha_inicial")
    dict_keys = kwargs.get("dict_keys")
    sequential = kwargs.get("seq")
    tipo_lista = kwargs.get("tipo_lista")
    title_list = kwargs.get("title_list")
    eng = kwargs.get("eng")    
    if not title_list:
        if tipo_lista != 'controladoria':
            title_list = pyxl_wb.sheetnames
            ignore_title = ["CAPA", "LEGEND1", "MODELO DE PREENCHIMENTO", "COVER"]
        else:
            ignore_title = pyxl_wb.sheetnames
            ignore_title.remove("FC")
        title_list = [x for x in pyxl_wb.sheetnames if x not in ignore_title]
    if not lini:
        lini=1
    if not sequential:
        #Verifica se o arquivo atual tem todas as planilhas da revisão anterior.
        for title in pd_wb.sheet_names:
            if title not in pyxl_wb.sheetnames:
                raise Exception(f"A planilha {title} está faltando no documento da revisão atual!")
    #print(title_list)
    ignore_index = ['mat_sec', 'lst_sec', 'lst_pri', 'lst_iso']
    for title in pyxl_wb.sheetnames:
        if title not in ignore_title:
            #print(title)
            if tipo_lista == "controladoria":
                pd_title = 'Extrato'
            else:
                if sequential:
                    ind = pyxl_wb.sheetnames.index(title)
                    pd_title = pd_wb.sheet_names[ind]
                else:
                    if title in pd_wb.sheet_names:
                        pd_title = title
                    else:
                        pd_title = pyxl_wb.sheetnames[0]
            pd_sheet = pd_wb.parse(sheet_name=pd_title, skiprows=lini-1, header=None)#Revisão anterior.
            if not pd_sheet.empty:
                if dict_keys:
                    ind = title_list.index(title)
                    key1, key2 = dict_keys[ind][0], dict_keys[ind][1]
                #pd_sheet.dropna(axis=1, how="all", inplace=True)
                pyxl_sheet = pyxl_wb[title]
                pyxl_sheet.sheet_view.view ="pageBreakPreview"
                if rev !=0 and not new_template:
                    del_list = []
                    if key1-1 in pd_sheet.columns:
                        pd_sheet[key1-1] = pd_sheet[key1-1].astype(str)
                        pd_sheet[key2-1] = pd_sheet[key2-1].astype(str)
                        for m in range(lini, pyxl_sheet.max_row+1):
                            #Separa por área e depois verifica se a sequência está na área.
                            #Converte as colunas chaves e os valores de comparação para string.
                            #verificar se tem repetição na coluna no caso de key1=key2
                            area = pd_sheet[pd_sheet[key1-1]==str(pyxl_sheet.cell(row=m, column=key1).value)]
                            new_row = None
                            #pd_sheet[pd_sheet[column]==value] Separa a parte dos dados em quem o valor na coluna é o mesmo do valor informado.
                            if area[key2-1].isin([str(pyxl_sheet.cell(row=m, column=key2).value)]).any() == False and pyxl_sheet.cell(row=m, column=key2).value != None:
                                new_row = True
                            elif pyxl_sheet.cell(row=m, column=key2).value != None:
                                new_row = False
                                loc = area[area[key2-1]==str(pyxl_sheet.cell(row=m, column=key2).value)].index[0]                   
                            for n in range(1, pyxl_sheet.max_column+1):
                                if (n-1) == pd_sheet.shape[1]:
                                    break
                                if new_row == True:
                                    #Pinta a linha inteira de amarelo (linha nova).
                                    pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                                elif new_row == False:
                                    #Pinta o que mudou de amarelo (valor novo).
                                    #print(f"Rev(n+1) {len(pyxl_sheet.cell(row=m, column=4).value)} : Rev(n) {len(pd_sheet[pd_sheet.columns[3]].iloc[loc])}")
                                    if pyxl_sheet.cell(row=m,column=n).fill.fgColor.rgb == 'FFFFFF00':
                                        pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFFFF",end_color="FFFFFFFF",fill_type='solid')
                                    if verificar_valores(pyxl_sheet.cell(row=m,column=n).value, pd_sheet[n-1].iloc[loc]):
                                        paint_cell = True
                                    else:
                                        paint_cell = False
                                    if tipo_lista == 'lst_iso':
                                        if pyxl_sheet.cell(row=m,column=10).value == '-':
                                            #Se não houve alteração então não precisa pintar.
                                            paint_cell = False
                                        elif n==10 and verificar_valores(pyxl_sheet.cell(row=m,column=9).value, pd_sheet[8].iloc[loc]):
                                            #Se a coluna 9 mudou então a coluna 10 também é pintada.
                                            paint_cell = True
                                        elif n==10 and (pyxl_sheet.cell(row=m,column=10).value == 'COMPRA' or pyxl_sheet.cell(row=m,column=10).value == 'PURCHASE'):
                                            #Compra sempre pinta    
                                            paint_cell = True
                                    if paint_cell:
                                        pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                            if new_row == False:
                                del_list.append(loc)                
                    #Linhas apagadas devem ser tachadas e inseridas em sequênia.
                    row_height = pyxl_sheet.row_dimensions[lini].height
                    if del_list:
                        pd_sheet = pd_sheet.drop(index=del_list)
                    pd_sheet.dropna(subset=[key1-1, key2-1], inplace=True)
                    pd_sheet.sort_values(by=[key1-1, key2-1], inplace=True)
                    pd_sheet.reset_index(inplace=True, drop=True)
                    new_sheet = DataFrame(pyxl_sheet.values)
                    #new_sheet.fillna(value=np.nan, inplace=True)
                    #new_sheet = new_sheet.dropna(subset=[key1-1, key2-1])
                    new_sheet[key1-1] = new_sheet[key1-1].astype(str)
                    new_sheet[key2-1] = new_sheet[key2-1].astype(str)
                    #new_sheet.sort_values(by=[key1-1, key2-1], inplace=True)
                    #new_sheet.reset_index(inplace=True, drop=True)
                    plin=0
                    for values in pd_sheet.values:
                        if values[key1-1] != "nan" and values[key2-1] != "nan":
                            by_index = True
                            if tipo_lista in ignore_index:
                                by_index = False
                            if by_index:
                                if new_sheet[key1-1].isin([values[key1-1]]).any():
                                    #Chave 1 com repetição de valores e chave 2 com valores em sequência.
                                    area = new_sheet[new_sheet[key1-1] == values[key1-1]]
                                    row = area[area[key2-1] < values[key2-1]]
                                    
                                else:
                                    #Chave 1 sem repetição de valores e com valores em sequência, chave 2 não informada.
                                    row = new_sheet[new_sheet[key1-1] < values[key1-1]]
                                if row.empty:
                                    row = new_sheet[new_sheet[key1-1] > values[key1-1]]
                                    if row.empty:
                                        m = pyxl_sheet.max_row+1
                                    else:
                                        m = row.index[0]+3+plin
                                else:
                                    m = row.index[-1]+2+plin
                                pyxl_sheet.insert_rows(m, 1)
                                plin+=1
                            else:
                                m = pyxl_sheet.max_row+1
                            #Texto e coluna da linha cancelada
                            if eng:
                                cancel_text = 'REMAINING/LEFTOVERS'
                            else:
                                cancel_text = 'SOBRA'
                            #Faz o balanço dos cancelados.
                            cancel_column = 0
                            if tipo_lista == 'mat_sec':
                                if title == title_list[0]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1*values[5]
                            elif tipo_lista == 'lst_pri':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = max(values[9], values[10])
                                    values[10] = 0
                                    values[11] = -1*values[9]
                                elif title == title_list[1]:
                                    old_value = 0
                                    for k in range(9, 29):
                                        qtd = 0
                                        if not isnull(values[k]):
                                             qtd = values[k]
                                        else:
                                            break
                                        old_value += qtd
                                    values[k] = -1*old_value
                            elif tipo_lista == 'lst_sec':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = 1
                                    values[10] = 0
                                    values[11] = -1
                                elif title == title_list[1]:
                                    cancel_column = len(values)
                                    if values[-3] == 1:
                                        values[-2] = -1
                                    else:
                                        values[-2] = 0
                                cancel_text = 'CANCELADO'
                            elif tipo_lista == 'mat_lst':
                                if title == title_list[0]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1*values[5]
                                elif title == title_list[3]:
                                    cancel_column = 13
                                    values[9] = 1
                                    values[10] = 0
                                    values[11] = -1                                   
                            elif title == 'Lista Instrumentos':
                                cancel_column, cancel_text = 29, 'CANCELADA'
                            elif title == 'Lista de Linhas':
                                cancel_column, cancel_text = 17, 'CANCELADA'
                            elif title == 'Lista Valv. Manuais':
                                cancel_column, cancel_text = 13, 'CANCELADA'
                            #Formata as linhas canceladas.
                            n=1
                            pyxl_sheet.row_dimensions[pyxl_sheet.max_row].height = row_height
                            for value in values:
                                pyxl_sheet.cell(row=m, column=n).alignment = copy(pyxl_sheet.cell(row=m-1, column=n).alignment)
                                pyxl_sheet.cell(row=m, column=n).border =copy(pyxl_sheet.cell(row=m-1, column=n).border)
                                pyxl_sheet.cell(row=m, column=n).font = copy(pyxl_sheet.cell(row=m-1, column=n).font)
                                pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                                pyxl_sheet.cell(row=m, column=n).font = Font(strikethrough=True)
                                pyxl_sheet.cell(row=m, column=n).value = value
                                n+=1
                            if cancel_column:
                                pyxl_sheet.cell(row=m, column=cancel_column).value = cancel_text
                                pyxl_sheet.cell(row=m, column=cancel_column).font = Font(strikethrough=False)                   
            #pyxl_sheet.print_area = "A1:"+gcl(pyxl_sheet.max_column)+str(pyxl_sheet.max_row)
    return pyxl_wb


def create_path():
    """
    Cria uma pasta temporária.

    Returns
    -------
    tmp : str
        Caminho da pasta criada.

    """
    base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
    dir = ospath.join(base_dir, 'Temp')
    if 'Temp' not in listdir(base_dir):
        mkdir(dir)
    while True:
        tmp = NamedTemporaryFile(dir=dir).name
        if ospath.split(tmp)[-1] not in listdir(ospath.dirname(tmp)):
            break
    mkdir(tmp)
    return tmp


def zip_path(tmp):
    """
    Compacta uma pasta.

    Parameters
    ----------
    tmp : str
        Caminho da pasta que será compactada.

    """
    zip_file = tmp+'.zip'
    with ZipFile(zip_file, 'w') as zip:
        for file in listdir(tmp):
            zip.write(ospath.join(tmp,file), arcname=file)
    return zip_file


def rec_sheet(old_file, new_file):
    """
    Recupera as abas do arquivo anterior

    Parameters
    ----------
    old_file : str
        Caminho do arquivo da revisão anterior.
    new_file : TYPE
        Caminho do arquivo da revisão atual.

    """
    titles = ("CAPA", "LEGEND1", "MODELO DE PREENCHIMENTO", "COVER")
    excel1 = Dispatch("Excel.Application")
    excel2 = Dispatch("Excel.Application")
    wb_excel1 = excel1.Workbooks.open(old_file)
    wb_excel2 = excel2.Workbooks.open(new_file)
    #Apaga as abas na revisão atual.
    for title in [sheet.Name for sheet in wb_excel2.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(title)
            sheet_template.Delete()
    #Recupera as aba da revisão anterior.
    for title in [sheet.Name for sheet in wb_excel1.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(1)    
            sheet_file = wb_excel1.Worksheets(title)
            sheet_file.Copy(Before=sheet_template)
    wb_excel1.Save()
    wb_excel1.Close()
    wb_excel2.Save()
    wb_excel2.Close()


def format_dim(str_num):
    """
    Retorna o diâmetro formatado. 1.1/2" -> 1.5in

    Parameters
    ----------
    str_num : str
        String com a dimenção que sera formatada.

    Returns
    -------
    dim : str
        String formatada.

    """
    str_num = str_num.replace("DN ", "").replace('"', "")
    int_num = str_num.split(".")
    if "/" in str_num:
        if len(int_num) == 2:
            float_num = int_num[1].split("/")
            float_num = float(float_num[0])/float(float_num[1])
            int_num = float(int_num[0])
        else:
            float_num = int_num[0].split("/")
            float_num = float(float_num[0])/float(float_num[1]) 
            int_num = 0.0
        dim = str(round(int_num+float_num, 2))+"in"
    else:
        int_num = float(int_num[0])
        float_num = 0
        dim = str(int(int_num+float_num))+"in"
    return dim


def reformat_dim(str_num):
    """
    Retorna o diâmetro formatado. 1.5in -> DN 1.1/2"
    faz o inverso da função format_dim

    Parameters
    ----------
    str_num : str
        String com a dimenção que será formatada.

    Returns
    -------
    dim : str
        String formatada.

    """
    str_num = str_num.replace('in', '')
    int_num = str_num.split(".")
    float_num = ''
    if "." in str_num:
        if int_num[0] == '0':
            int_num[0] = ''
        else:
            int_num[0] += '.'
        if int_num[1] == '5':
            float_num = '1/2' 
        elif int_num[1] == '75':
            float_num = '3/4'
        elif int_num[1] == '25':
            float_num = '1/4'
    int_num = int_num[0]
    dim = 'DN '+int_num+float_num+'"'
    return dim


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def rev_xlsx(self, arq1, arq2, key1, key2=None, tipo_lista=None, seq=None):
    """
    Revisa o arquivo xlsx. Em amarelo aparecem as mudanças, demais cores são da revisão atual que não são removidas.

    Parameters
    ----------
    self: shared_task
        Acompanha o processo de modo assíncrono.
    arq1 : str
        Caminho do arquivo da revisão anterior.
    arq2 : str
        Caminho do arquivo da revisão atual.
    key1 : str
        Primeira coluna com ou sem repetição de valores.
    key2 : str, optional
        Segunda coluna sem repetição, caso a primeira tenha repetição.
    tipo_lista : str, optional
        Tipo da lista que está sendo revisada, controladoria ou outra.
    seq : bool, optional
        Opção para comparar os documentos pela sequência das abas.

    Returns
    -------
    zip_file : str
        Caminho do arquivo zipado.

    """
    tmp = create_path()
    progress_recorder = ProgressRecorder(self)
    if tipo_lista == 'controladoria':
        pyxl_wb, pd_wb = fc_extrato(arq2)
    else:
        pyxl_wb, pd_wb = carregar_excel(arq1, arq2)
    progress_recorder.set_progress(1, 2, 'Revisando documentos')
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, 2, seq=seq, tipo_lista=tipo_lista)
    new_template = ospath.join(tmp, f'revisado-' + ospath.basename(arq2))
    pyxl_wb.save(new_template)
    progress_recorder.set_progress(2, 2, 'Revisando documentos')
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file


def new_report(name, version, environment):
    date = datetime.now().date()
    time = datetime.now()
    #Verifica se a ferramenta já foi criada se não cria a ferramenta.
    query = TbTools.objects.filter(tool_name=name, tool_version=version)
    if not query:
        query = TbTools(tool_name=name, tool_version=version)
        query.save()
    else:
        query = query[0]
    tool_id = int(query.tool_id)
    #Verifica se o registro já foi criado se não cria o registro.
    query = TbRegisters.objects.filter(register_date=date, tool_id=tool_id)
    if not query:
        query = TbRegisters(register_date=date, tool_id=tool_id)
        query.save()
    else:
        query = query[0]
    register_id = int(query.register_id)
    # Cria o report.
    query = TbReports(report_time=time, report_enviroment=environment,
                      register_id=register_id)
    query.save()
    report_id = query.report_id
    return report_id


def new_document(report_id, ext, doc_name, file, os, status, reason, text_error):
    #Cria o documento.
    query = TbDocuments(document_ext = ext, document_name = doc_name,
                        document_file = file, document_os = os,
                        document_status = status, document_reason = reason,
                        report_id = report_id)
    query.save()
    document_id = int(query.document_id)
    #Cria os erros
    for x in text_error:
        query = TbErrors(error_desc=text_error[x][0], error_expected_value=text_error[x][0],
                         error_item = x, document_id=document_id)
        query.save()
    return


def update_report(report_id, ratio):
    report_id = int(report_id)
    #Busca as informações cadastradas
    query = TbReports.objects.filter(report_id=report_id)
    if query:
        query = query[0]
    else:
        raise Exception('O Report ainda não foi criado')
    report_time = query.report_time
    report_environment = query.report_environment
    register_id = int(query.register_id)
    time = datetime.now()
    duration = time - report_time
    #Atualiza o report
    query = TbReports(report_id = report_id, report_time = report_time,
                      report_duration = duration, report_ratio = ratio,
                      report_environment = report_environment, register_id = register_id)
    query.save()
    return