# -*- coding: utf-8 -*-
"""
Created on Tue Jul  9 16:06:49 2019

@author: luiz.rocha
"""
from os import listdir, getcwd, remove, path as ospath
from win32com.client import Dispatch, DispatchEx
from numpy import nan
from pyodbc import connect
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from pandas import ExcelFile, DataFrame
from time import strftime, sleep
from ezdxf import readfile
from shutil import copyfile, rmtree
from pythoncom import CoInitialize, CLSCTX_SERVER
from celery import shared_task
from celery_progress.backend import ProgressRecorder


from .a1ferramentas_a1rev import (format_dim, reformat_dim, verifica_valor,
                                             verificar_valores, create_path, zip_path,
                                             revisar_excel)

def arredondar(qtd):
    """
    Arredonda se a primeira casa decimal for menor ou igual que 5.

    Parameters
    ----------
    qtd: float
        Valor que será arredondado.

    Returns
    -------
    rval : int
        Valor arredondado.

    """
    val1 = float(qtd)
    val2 = int(qtd)
    dval = val1 - val2
    rval = 0
    if round(dval,1) <= 0.5 and dval != 0:
        rval = val2+1
    else:
        rval = round(val1)
    return rval


def db_mat(material_code):
    """
    Verifica se o código está no banco de dados db_materials,
    retorna as informações do material caso encontrado.

    Parameters
    ----------
    material_code : str
        Código A1 para materiais pertencente a tabela tb_materials.

    Returns
    -------
    key : tuple
        Tupla contendo as informações do material.

    """
    #Verificação no banco de dados do A1Mat.
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    cursor.execute("select material_code from tb_material where material_code=?",material_code)
    if cursor.fetchone():
        #Seleciona tudo de tb_material e de tb_family
        cursor.execute("select * from tb_material inner join tb_family on  tb_material.family_id = tb_family.family_id where material_code=?",material_code)
        key = cursor.fetchone()
        con.close()
        return key
    else:
        return


def soma_tip(loc_arq):
    """
    Recebe um diretório contendo arquivos em dwg e xlsx, 
    após retorna um dataframe com os típicos somados.

    Parameters
    ----------
    loc_arq : str
        Caminho da pasta com os documentos

    Raises
    ------
    Exception
        Caso o arquivo xlsx não possa ser lido.

    Returns
    -------
    df : DataFrame
        Dados com os materiais.
    """
    CoInitialize()
    df = DataFrame({"CODA1":[nan], "QUANT": [nan], "UNID": [nan],
                       "DESC": [nan], "EXT1": [nan], "EXT2": [nan]})
    list_dir = listdir(loc_arq)
    try:
        dsapp = DispatchEx('DraftSight.Application')
    except:
        pass
    #dsapp.AbortRunningCommand()
    #dsapp.Visible = False
    for arq in list_dir:
        if "~$" not in arq:
            file = ospath.join(loc_arq, arq)
            if ".dwg" in file.lower():
                #Típicos dentro de arquivos dwg.
                file = copyfile(file, file.replace(file[-4:], 'bk' + file[-4:]))
                dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
                dxf_file = file.replace(file[-4:], '.dxf')
                dsdoc.SaveAs2(dxf_file, 25, True)  # R2013_ASCII_DXF
                dsapp.CloseDocument(dsdoc.GetPathName(), True)
                # Recupera os textos pelo dxf
                doc = readfile(dxf_file)
                msp = doc.modelspace()
                sp = msp.query('INSERT[name=="Componente"]')
                for entity in sp.entities:
                    mat = {}
                    for attrib in entity.attribs:
                        if attrib.dxf.tag == 'CODA1':
                            coda1 = attrib.dxf.text.replace(" ", "")
                            key = db_mat(coda1)
                            if not key:
                                #Caso o código não esteja no banco.
                                pass
                            mat.update({'CODA1':[coda1], 'UNID': [key[4]], 'DESC': [key[2]],
                                        'EXT1': [key[11]], 'EXT2': [key[12]]})
                        elif attrib.dxf.tag == 'QUANT':
                            qtd_float = 0
                            qtd_str = attrib.dxf.text
                            if ',' in qtd_str:
                                qtd_str = qtd_str.replace(',', '.', 1)
                            if qtd_str.replace('.', '', 1).replace('-', '').isdigit():
                                qtd_float = arredondar(qtd_str)
                            mat.update({'QUANT':[qtd_float]})
                    #Verifica se o código já existe no dataframe.
                    if df['CODA1'].isin(mat['CODA1']).any():
                        #Soma a quantidade se já existe.
                        pos = df[df['CODA1']==mat['CODA1'][0]].index[0]
                        df.at[pos, 'QUANT'] = mat['QUANT'][0] + df['QUANT'].iloc[pos]
                    else:
                        #Incluir o material se não existe.
                        mat = DataFrame(mat)
                        df = df.append(mat, ignore_index=True)
            elif ".xlsx" in file:
                #Típicos dentro de arquivos do excel.
                try:
                    pd_wb = ExcelFile(file)
                except:
                    raise Exception(f"Não foi possível abrir o arquivo {file}!")
                if "Lista Materiais" in pd_wb.sheet_names:
                    pd_sheet = pd_wb.parse(sheetname="Lista Materiais", skiprows=9, header=None)
                    for index, row in pd_sheet.iterrows():
                        key = db_mat(row[1])
                        if not key:
                            # Caso o código não esteja no banco.
                            pass
                        # Verifica se o código já existe no dataframe.
                        if df['CODA1'].isin([row[1]]).any():
                            # Soma a quantidade se já existe.
                            pos = df[df['CODA1'] == row[1]].index[0]
                            df.at[pos, 'QUANT'] = row[12] + df['QUANT'].iloc[pos]
                        else:
                            # Incluir o material se não existe.
                            mat = DataFrame({"CODA1":[row[1]], "QUANT": [row[12]], "UNID": [key[4]], "DESC": [key[2]],
                            "EXT1": [row[11]], "EXT2": [row[12]]})
                            df = df.append(mat, ignore_index=True)
    df.dropna(subset=["CODA1"], inplace=True)
    df.sort_values(by=["CODA1"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df


def imprimir_tip(df, rev, ext1=False, ext2=False, template=None):
    """
    Divide os materias por abas atribuindo uma familia para cada aba.

    Parameters
    ----------
    df : DataFrame
        Dados com os materiais.
    rev: int
        Revisão atual do documento.
    ext1: bool, optional
        Opção para incluir SAP.
    ext2 : bool, optional
        Opção para incluir REF e FAB.
    template: str, optional
        Caminho do arquivo de template, um template padrão será utilizado caso template igual a None.

    Raises
    ------
    Exception
        Erro caso o template fornecido não seja um xlsx.

    Returns
    -------
    pyxl_wb : openpyxl.workbook
        Aba do arquivo da revisão atual.
    pd_wb : ExcelFile
        Aba do arquivo da revisão anterior.
    template : str
        Caminho do template utilizado
    """
    CoInitialize()
    title_list = {"JA": "ATERRAMENTO E ACESSÓRIOS", "JC": "CABOS", "JD": "DUTOS-ELETROCALHAS E ACESSÓRIOS",
                  "JE": "ELETRODUTOS E ACESSÓRIOS", "JI": "ILUMINAÇÃO E ACESSÓRIOS", "JL": "LEITOS E ACESSÓRIOS",
                  "JM": "MANGUEIRAS", "JP": "PERFILADO E ACESSÓRIOS", "JS": "SECC-BOTOEIRAS E ACESSÓRIOS",
                  "JT": "TERMINAIS", "JB": "PAINÉIS E ACESSÓRIOS", "MP": "PERFIS E ELEMENTOS DE FIXAÇÃO",
                  "OU": "OUTROS"}
    #Lista das abas que precisam ser criadas no documento
    new_list = {row['CODA1'][:2] for index, row in df.iterrows()}
    new_list.discard("KW")
    #Verifica se precisa utilizar o template padrão
    if not template:
        base_dir = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
        template = ospath.join(base_dir, 'static', "Template_LME.xlsx")
        tmp_path = create_path()
        template = copyfile(template, ospath.join(tmp_path, ospath.basename(template)))
    else:
        template = copyfile(template, template.replace(".xlsx", "_bk.xlsx"))
    #Cria as abas que não estão no documento.
    excel = DispatchEx("Excel.Application")
    wb = excel.Workbooks.open(template)
    name_list = [sheet.Name for sheet in wb.Worksheets]
    sheet = wb.Worksheets[1]
    for key in new_list:
        title = title_list.get(key, 'OUTROS')
        if title not in name_list:
            sheet.Copy(Before=wb.Worksheets[1])
            wb.Worksheets[1].Name = title
    if "Lista Materiais" in name_list:
        excel.DisplayAlerts = False
        wb.Worksheets["Lista Materiais"].Delete()
    wb.Save()
    wb.Close()
    #Carrega o arquivo com as abas que serão utilizadas.
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        raise Exception("Arquivo selecionado deve ser do tipo .xlsx")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None
    #Obtem a coluna da revisão
    if rev == 0:
        rev_column = 6
    elif rev == 1:
        rev_column = 8
    elif rev == 2:
        rev_column = 9
    elif rev == 3:
        rev_column = 10
    elif rev == 4:
        rev_column = 12
    #Verifica a familia do material e separa por abas.
    for index, row in df.iterrows():
        #Verifica a família do típico e criar uma nova planilha caso ela não exista.
        key = row['CODA1'][:2]
        title = title_list.get(key, 'OUTROS')
        #Verifica se a planilha já existia, se não formata a nova planilha.
        pyxl_sheet = pyxl_wb[title]
        if title not in name_list:
            pyxl_sheet.delete_rows(10, pyxl_sheet.max_row)
            pyxl_sheet.cell(row=5, column=3).value = title
            pyxl_sheet.print_options.horizontalCentered = True
            pyxl_sheet.print_title_rows = "1:9"
            pyxl_sheet.page_setup.orientation = pyxl_sheet.ORIENTATION_LANDSCAPE
            pyxl_sheet.page_setup.paperSize = pyxl_sheet.PAPERSIZE_A4
            pyxl_sheet.page_margins.__init__(left=0.23,right=0.19,top=0.19,bottom=0.58,header=0.19,footer=0.38)#Pixels
            for j in range(1,14):
                pyxl_sheet.cell(row=9,column=j).border = Border(left=Side(style="medium"), right=Side(style="medium"), bottom=Side(style="medium"))
            name_list.append(title)
        #Verificar se a planilha existe, se não utiliza a primeira planilha.
        if title in pd_wb.sheet_names:
            pd_sheet = pd_wb.parse(sheet_name=title)
        else:
            pd_sheet = DataFrame({})
        #Soma os típicos separados por famílias, típicos novos são adicionados ao final da lista.
        #Se o dataframe for vaziu ou o código não exister, então cria novo material
        pd_loc = False
        if not pd_sheet.empty:
            if pd_sheet[pd_sheet.columns[1]].isin([row["CODA1"]]).any():
                pd_loc = True
        if pd_loc:
            loc = pd_sheet[pd_sheet[pd_sheet.columns[1]] == row["CODA1"]].index[0] + 2
            pyxl_sheet.cell(row=loc, column=rev_column).value = row["QUANT"]
            pyxl_sheet.cell(row=loc, column=13).value += row["QUANT"]
        else:
            loc = pyxl_sheet.max_row + 1
            pyxl_sheet.cell(row=loc, column=1).value = loc - 9
            pyxl_sheet.cell(row=loc, column=2).value = row["CODA1"]
            if ext1:
                pyxl_sheet.cell(row=loc, column=3).value = row["EXT1"]
            if ext2:
                pyxl_sheet.cell(row=loc, column=4).value = row["DESC"] + " -" + row["EXT2"]
            else:
                pyxl_sheet.cell(row=loc, column=4).value = row["DESC"]
            pyxl_sheet.cell(row=loc, column=5).value = row["UNID"]
            pyxl_sheet.cell(row=loc, column=rev_column).value = row["QUANT"]
            pyxl_sheet.cell(row=loc, column=13).value = row["QUANT"]
        #Formatação da tabela.
        pyxl_sheet.cell(row=9, column=rev_column).value = strftime("%d/%m/%y")
        pyxl_sheet.print_area = "A1:M"+str(pyxl_sheet.max_row)
        for j in range(1,14):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            if j==6:
                pyxl_sheet.merge_cells("F"+str(loc)+":G"+str(loc))
            if j==10:
                pyxl_sheet.merge_cells("J"+str(loc)+":K"+str(loc))
            if j == 4:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
            else:
                pyxl_sheet.cell(row=loc,column=j).alignment = Alignment(horizontal="center", vertical="center")
    return pyxl_wb, pd_wb, template


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def tip(self, path, rev, **kwargs):
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 3, 'Carregando os arquivos de entrada')
    if ospath.isfile(path):
        path = ospath.dirname(path)
    df = soma_tip(path)
    progress_recorder.set_progress(1, 3, 'Criando o documento')
    pyxl_wb, pd_wb, file = imprimir_tip(df, rev, **kwargs)
    progress_recorder.set_progress(2, 3, 'Revisando o documento')
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'B', None, rev)
    progress_recorder.set_progress(3, 3, 'Concluido')
    tmp = create_path()
    new_template = ospath.join(tmp, f'rev{rev}-' + ospath.split(file)[-1])
    pyxl_wb.save(new_template)
    zip_file = zip_path(tmp)
    return zip_file
