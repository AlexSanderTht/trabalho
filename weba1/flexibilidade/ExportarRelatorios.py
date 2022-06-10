import string
from os import path as ospath
from difflib import SequenceMatcher
import pandas as pd
from a1hub.models import *
from a1hub.utils import Query, return_regex, regex_to_area
from django.db import IntegrityError
from django.utils import timezone
from flexibilidade.models import *
from intranet.utils import Person
from tubulacao.models import TbStatus
from tubulacao.utils import Pipe
from a1hub.utils import env_mail
from datetime import timedelta, datetime
import celery
import pytz
import openpyxl
from celery_progress.backend import ProgressRecorder
from celery import Celery, Task, shared_task
app = Celery()
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment


def RetornaCorStatus(Status):
    CorF0 = "e7eb9d"
    CorF1 = "f8b65e"
    CorF1R = "cea774"
    CorF2 = "ff6060"
    CorF3 = "6efa75"
    CorF4 = "6e90fa"
    if Status.tb_st_description=="Aguardando Tubulação":
        return CorF0
    elif Status.tb_st_description=="Liberado para cálculo":
        return CorF1
    elif Status.tb_st_description=="Para revisão":
        return CorF1R
    elif Status.tb_st_description=="Em análise":
        return CorF2
    elif Status.tb_st_description=="Calculado":
        return CorF3
    else:
        return CorF4

def CriarRelatorioOS(OS):
    caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/OS_{}/OS_{}.xlsx".format(OS.tb_so_num, OS.tb_so_num)


    Linhas = TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OS).order_by("tb_pf_id_sf__tb_sf_name", "tb_pf_tag_flex")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.sheet_view.showGridLines = False
    ws.title = "Dashboard da " + OS.tb_so_type + OS.tb_so_num
    LinhasCol = [3]
    ColunasCol = [1,2,3,4,5,6,7,8,9,10,11,12,13]
    for lin in LinhasCol:
        for col in ColunasCol:
            ws.cell(row=lin, column=col).fill = PatternFill(start_color="009900", end_color="009900", fill_type = "solid")

    FillLinhas = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type = "solid")

    ws.cell(row=1, column=1,value = "Relatório de linhas e sistemas da {} - {}".format(OS.tb_so_type + OS.tb_so_num, datetime.today().strftime('%d/%m/%Y %H:%M:%S'))).font = Font(size = "22")
    ws.cell(row=3, column=1,value = "Sistema").font = Font(size = "12", color="FFFFFF")
    ws.cell(row=3, column=1).alignment = Alignment(horizontal='center')
    ws.cell(row=3, column=4,value = "Linha").font = Font(size = "12", color="FFFFFF")
    ws.cell(row=3, column=4).alignment = Alignment(horizontal='center')
    ws.cell(row=3, column=11,value = "Status").font = Font(size = "12", color="FFFFFF")
    ws.cell(row=3, column=11).alignment = Alignment(horizontal='center')
    ws.cell(row=3, column=8,value = "Área").font = Font(size = "12", color="FFFFFF")
    ws.cell(row=3, column=8).alignment = Alignment(horizontal='center')
    ws.cell(row=3, column=13,value = "(%)").font = Font(size = "12", color="FFFFFF")
    ws.cell(row=3, column=13).alignment = Alignment(horizontal='center')
    thin = Side(border_style="thin", color="336600")
    ws.cell(row=3, column=1).border = Border(top=thin, left=thin, right=thin, bottom=thin)
    ws.cell(row=3, column=2).border = Border(top=thin, left=thin, bottom=thin)
    ws.cell(row=3, column=3).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=4).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=5).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=6).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=7).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=8).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=9).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=10).border = Border(top=thin, left=thin, bottom=thin)
    ws.cell(row=3, column=11).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=12).border = Border(top=thin, bottom=thin)
    ws.cell(row=3, column=13).border = Border(top=thin, right=thin, bottom=thin)

    LinhaAtual = 4
    for lin in Linhas:
        if('cancelado' not in str(lin.tb_pf_id_sf.tb_sf_name).lower()):  # Condição para não pegar as linhas do sistema "cancelado"
            ws.cell(row=LinhaAtual, column=1,value = lin.tb_pf_id_sf.tb_sf_name).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=1).border = Border(top=thin, left=thin, right=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=1).alignment = Alignment(horizontal='center')
            ws.cell(row=LinhaAtual, column=2).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=2).font = Font(size = "10")
            ws.cell(row=LinhaAtual, column=2).border = Border(top=thin, left=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=3).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=3).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=4,value = lin.tb_pf_tag_flex).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=4).alignment = Alignment(horizontal='center')
            ws.cell(row=LinhaAtual, column=4).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=5).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=5).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=6).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=6).border = Border(top=thin, bottom=thin, right=thin)
            CorStatus = RetornaCorStatus(lin.tb_pf_id_st)
            FillStatus = PatternFill(start_color=CorStatus, end_color=CorStatus, fill_type = "solid")
            ws.cell(row=LinhaAtual, column=7).border = Border(top=thin, bottom=thin, left=thin)
            ws.cell(row=LinhaAtual, column=7).fill = FillLinhas
            Area = ""
            if lin.tb_pf_area:
                Area = lin.tb_pf_area
            ws.cell(row=LinhaAtual, column=8, value=Area).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=8).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=8).alignment = Alignment(horizontal='center')
            ws.cell(row=LinhaAtual, column=9).fill = FillLinhas
            ws.cell(row=LinhaAtual, column=9).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=10).fill = FillStatus
            ws.cell(row=LinhaAtual, column=10).border = Border(top=thin, bottom=thin, left=thin)
            ws.cell(row=LinhaAtual, column=11, value=lin.tb_pf_id_st.tb_st_work_status).fill = FillStatus
            ws.cell(row=LinhaAtual, column=11).alignment = Alignment(horizontal='center')
            ws.cell(row=LinhaAtual, column=11).border = Border(top=thin, bottom=thin)
            ws.cell(row=LinhaAtual, column=12).fill = FillStatus
            ws.cell(row=LinhaAtual, column=12).border = Border(top=thin, bottom=thin, right=thin)
            ws.cell(row=LinhaAtual, column=13).border = Border(top=thin, bottom=thin, right=thin)
            ws.cell(row=LinhaAtual, column=13, value=lin.tb_pf_id_st.tb_st_weitgh*100).fill = FillStatus
            ws.cell(row=LinhaAtual, column=13).alignment = Alignment(horizontal='center')
            LinhaAtual += 1



    wb.save(caminho)
    return caminho