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
import zipfile
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from a1hub.utils import create_path, zip_path
from .utils import revisar_excel, carregar_excel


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


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def rev_xlsx(self, arq1, arq2, key1, key2=None, tipo_lista=None, seq=None, debug=False):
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
    if not debug:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, 2, 'Carregando documentos')
    if tipo_lista == 'controladoria':
        pyxl_wb, pd_wb = fc_extrato(arq2)
    else:
        pyxl_wb, pd_wb = carregar_excel(arq1, arq2)
    if not debug:
        progress_recorder.set_progress(1, 2, 'Revisando documentos')
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, 2, seq=seq, tipo_lista=tipo_lista)
    new_template = ospath.join(tmp, 'revisado-' + ospath.basename(arq2))
    pyxl_wb.save(new_template)
    if not debug:
        progress_recorder.set_progress(2, 2, 'Enviando documentos')
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file
