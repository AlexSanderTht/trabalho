# View EIA1Pro

# Render.
from .bornes_config import return_html_bornes_config, return_html_bornes_config_new

# Funcionalidades elétrica.
from .list_materials import *
from .bornes_config import render_bornes_config_info_dropdown, view_search_info_reguas_bornes, view_update_reguas_bornes_in_db

# DB.
from .models import TbQueueTaskCelery
import uuid


# Funcionalidades celery.
from weba1.celery_utils import * # Para handlers serem vistos pelo worker.
from django.views.decorators.http import require_POST


# Funcionalidade API
import json
from tempfile import template



import eletrica.add_a1_pro2
from django.http import FileResponse, JsonResponse, HttpResponse
from django.shortcuts import render
from django.views import View
from json import loads

from .define_tables_class import tb_area
# from .tables import Table
from .models import *
from weba1.utils import verify_user, upload
from rest_framework.decorators import api_view
from weba1.settings import BASE_DIR
from .defines import *
from .tipicos import *
from django_celery_results.models import TaskResult
from a1hub.models import TbServiceOrder, TbToolAccess
import os
from django.http import HttpResponse, Http404, JsonResponse
from .utils import import_cargas, export_plan
from openpyxl import load_workbook
import pandas as pd
import pathlib
import time
from django.db import IntegrityError
import calc_cabos.models as md_calccabos
from django.template.loader import render_to_string
from .utils import importa_lista_funcoes, exporta_lista_funcoes
from .bobinas import register_or_update_fab_geral, register_or_update_tc_folga, register_or_update_bobinas
import glob
from .import_ele import *
from .materiais_elet import *
from a1hub.models import TbPerson, TbTool, TbAccess
import base64  # -*- coding: utf-8 -*-

"""
Created on Thu Jul 18 17:17:32 2019

@author: luiz.rocha
"""
from pandas import read_excel, ExcelFile, isnull, Series
from openpyxl.utils import get_column_letter
from os import path as ospath
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from a1hub.utils import (create_path, zip_path)
from geral.utils import revisar_excel, verificar_valores, verificar_valores, format_dim, f_float_string

from .teste_tipicos import lista_tipicos
import random
from a1hub.utils import save_task_user_id
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.datavalidation import DataValidation
from django.forms.models import model_to_dict
from .plano_de_corte import cadastro_de_bobinas_plano_de_corte, download_plano_de_corte, busca_ultima_revisao_do_plano, \
    consolida_ou_restaura_revisao_plano_de_corte, export_list_material_plano_de_corte, gerar_plano_cortes, \
    func_consolida_livres, gerar_plano_de_corte_to_excel, func_create_df_pc, func_context_tela_pc, \
    func_search_info_for_id_coil, func_filtro_de_cria, saida_filtro, func_diff_corte
from eletrica.tipicos_forca import cadastrar_tipicos, cadastrar_tipicos_acessorios, gera_caderno_tipicos, \
    funcao_salva_materiais, cadastrar_tipicos_suportes, funcao_gera_dwg_materiais_planta, busca_comprimento
from calc_cabos.models import TbCalculos, TbMemorialCalculo
from .rev_lista_cabos import create_ponto_consolidado_lista_cabos, select_last_rev_lista_cabos, export_lista_cabos_rev, \
    export_rotas_padrao_a1pro, export_rotas_padrao_e3d
from eletrica.add_classificacao_dte import funcao_exibe_diametros_e_acessorios, funcao_pesquisa_infos_acessorios, \
    funcao_exibe_cadastrados, funcao_exibe_acessorios, funcao_retorna_diametros_eletroduto, \
    funcao_exibe_diacabo_carcada_desc, funcao_cria_info_area_motores, funcao_exibe_tag_acess, \
    funcao_exibe_tipicos_motores, funcao_gerar_indice
# from eletrica.diagrama_interligacao import function_save_dir_os_dwg, function_catch_dwg_capa_indice_logoa1_logocliente, function_generate_data_din, function_take_cabecalho, function_delete_template_geral_dwg, function_update_template_geral_dwg, function_update_template_dwg, function_delete_template_dwg, function_call_img_dwg, function_delete_sig_dwg, function_update_sinal_dwg, function_delete_equip_dwg, function_update_equip_dwg, function_equipamento_dia_inter, function_update_acess_dwg, function_delete_acessorio_dwg, function_context_tela_dados_din, function_context_tela_inicial_din, converter_lista_de_textos, ordenar_lista_e_mover_vd, funcao_confere_aplicacoes, function_update_cabecalho, function_show_cabecalho
from .diagrama_interligacao import *
from eletrica.add_classificacao_dte import funcao_exibe_diametros_e_acessorios, funcao_pesquisa_infos_acessorios, \
    funcao_exibe_cadastrados, funcao_exibe_acessorios, funcao_retorna_diametros_eletroduto, \
    funcao_exibe_diacabo_carcada_desc, funcao_cria_info_area_motores, funcao_exibe_tag_acess, \
    funcao_exibe_tipicos_motores, adaptacao_rev_lista_cabos
from eletrica.integracao_comos import importa_devices_motor, export_to_comos, salva_novas_posicoes
from .dwg_din import funcao_dwg_diagram_inter
from .utils_general import convert_str_to_bool
from .plano_de_corte import get_colors_cables_a1mat
from .defines_di import *
from django.core.files.storage import default_storage
from comos_a1pro.export_comos import rotina_exportacao_comos
from .task_views import *

def fstring(text):
    """
    Formata a string removendo todos os espaços e deixa ela em caixa baixa.

    Parameters
    ----------
    text: str
        Texto que será formatado.

    Returns
    -------
    text: str
        Texto formatado.
    """
    if type(text) == str:
        return text.lower().replace(' ', '')
    else:
        return ''


def cfind(p, lista):
    """
    Recebe uma posição e o tipo de lista,
    depois retorna a coluna correspondente da query a a atualização da posição.

    Parameters
    ----------
    p: int
        Posição da coluna atual no template.
    lista : str
        Tipo da lista.

    Returns
    -------
    p : int
        Correção da coluna atual no template.
    val : int
        Coluna atual da query.
    """
    val = p
    if lista == "instrumentos":
        if p > 1:
            val += 1
        if p > 20:
            val += 1
        if p > 29:
            val = 0
    elif lista == "linhas":
        val += 1
        if p > 2:
            p += 1
        if p >= 18:
            p += 1
            val = 0
    elif lista == "valvulas":
        val += 2
        if p > 13:
            val = 0
    return val, p


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def gerar_lista(self, lista, query, tipo_lista, rev):
    """
    Recebe em:
        - lista = arquivo da lista/template;
        - query = arquivo da query;
        - tipo_lista = string com o tipo de lista.
        - rev = revisão atual.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 3, 'Carregando documentos')
    try:
        pyxl_wb = load_workbook(lista)
        pd_wb = ExcelFile(lista)
    except:
        raise Exception("Selecione um arquivo da lista revisada ou template com a extensão .xlsx")
    try:
        qr_sheet = read_excel(query, sheet_name="Query", skiprows=1)
    except:
        raise Exception("Selecione um arquivo que possua a planilha Query")
    # key["Coluna na query", "Coluna na lista", "quantidade de colunas da query"], valor inicial é 0.
    if tipo_lista == "instrumentos":
        key = (qr_sheet.columns[3], 2, 44)
        key1, key2 = "C", "B"
        title = 'Lista Instrumentos'
    elif tipo_lista == "linhas":
        key = (qr_sheet.columns[6], 6, 27)
        key1, key2 = "G", None
        title = 'Lista de Linhas'
    elif tipo_lista == "valvulas":
        key = (qr_sheet.columns[3], 1, 18)
        key1, key2 = "B", None
        title = 'Lista Valv. Manuais'
    else:
        raise Exception("Selecione um tipo de lista!")
    if title not in pyxl_wb.sheetnames:
        raise Exception(f"A lista selecionada não tem a aba {title}")
    if qr_sheet.shape[1] != key[2]:
        raise Exception(f"A query não tem {key[2]} colunas para ser do tipo {tipo_lista}")
    progress_recorder.set_progress(1, 3, 'Atualizando o documento')
    # Converte a chave primaria para string para que evitar erros na comparação.
    pyxl_sheet = pyxl_wb[title]
    pd_sheet = pd_wb.parse(sheet_name=title)
    pd_sheet[pd_sheet.columns[key[1]]] = pd_sheet[pd_sheet.columns[key[1]]].astype(str)
    qr_sheet[key[0]] = qr_sheet[key[0]].astype(str)
    # qr_sheet.sort_values(by=[key[0]], inplace=True)
    # qr_sheet.reset_index(drop=True, inplace=True)
    lin = 11
    lini = 12
    new_temp = False
    if tipo_lista == "instrumentos":
        lin += 1
        lini = 14
        if pyxl_sheet.cell(row=14, column=1).value == None:
            # Caso especial quando a revisão está certificada.
            new_temp = True
        # Verifica se tem a tabela de sinais e desfaz a mescla.
        if pd_sheet[pd_sheet.columns[9]].isin(["SINAIS FÍSICOS - (SDCD)"]).any():
            dlin = pd_sheet[pd_sheet[pd_sheet.columns[9]] == "SINAIS FÍSICOS - (SDCD)"].index[0]
            for b in range(2, 14):
                if b != 8:
                    if b == 2 or b == 9:
                        pyxl_sheet.unmerge_cells("J" + str(dlin + b) + ":R" + str(dlin + b))
                    else:
                        pyxl_sheet.unmerge_cells("J" + str(dlin + b) + ":P" + str(dlin + b))
                        pyxl_sheet.unmerge_cells("Q" + str(dlin + b) + ":R" + str(dlin + b))
    pyxl_sheet.delete_rows(lini, pd_sheet.shape[0])  # Refaz a lista.
    for i in range(0, qr_sheet.shape[0]):
        if isnull(qr_sheet[qr_sheet.columns[0]].iloc[i]):
            break
        elif isnull(qr_sheet[qr_sheet.columns[4]].iloc[i]):
            # Caso que acontece na lista de instrumentos em que uma linha deve ser pulada.
            lin += 1
            for j in range(1, pyxl_sheet.max_column + 1):
                pyxl_sheet.cell(row=lin + 1, column=j).fill = PatternFill(start_color="B4B4B4", end_color="B4B4B4",
                                                                          fill_type='solid')
        # Verifica se a sequência da query está na lista e separa a sequência por malha.
        malha = DataFrame({})
        if pd_sheet[pd_sheet.columns[key[1]]].isin([qr_sheet[key[0]].iloc[i]]).any():
            malha = pd_sheet[pd_sheet[pd_sheet.columns[key[1]]] == qr_sheet[key[0]].iloc[i]]
            # Verifica se é lista de Instrumentos.
            if tipo_lista == "instrumentos":
                # Verifica se a malha está no lista.
                if malha[malha.columns[1]].isin([qr_sheet[qr_sheet.columns[2]].iloc[i]]).any():
                    malha = malha[malha[malha.columns[1]] == qr_sheet[qr_sheet.columns[2]].iloc[i]]
        lin += 1
        new_rev = False
        for j in range(1, qr_sheet.shape[1]):
            col, j = cfind(j, tipo_lista)
            if col == 0:
                break
            valor = qr_sheet[qr_sheet.columns[col - 1]].iloc[i]
            if valor == 1 and tipo_lista == "instrumentos":
                valor = "X"
            elif type(valor) == str and tipo_lista == "linhas":
                if "No" in valor:
                    valor = "N"
                elif "Yes" in valor:
                    valor = "S"
            elif isnull(valor):
                valor = "-"
            if malha.empty:
                old_value = ""
            else:
                old_value = malha[malha.columns[j - 1]].iloc[0]
            if verificar_valores(old_value, valor) and not new_rev and j > 1:
                new_rev = True
            pyxl_sheet.cell(row=lin, column=j).value = valor
        # Atualiza a revisão caso exista mudanças.
        if new_rev:
            pyxl_sheet.cell(row=lin, column=j).value = rev
        else:
            pyxl_sheet.cell(row=lin, column=j).value = malha[malha.columns[j - 1]].iloc[0]
    # Formatação
    for i in range(12, pyxl_sheet.max_row + 1):
        for j in range(1, pyxl_sheet.max_column + 1):
            pyxl_sheet.cell(row=i, column=j).font = Font(name="Tahoma")
            pyxl_sheet.cell(row=i, column=j).alignment = Alignment(horizontal="center", vertical="center")
            if tipo_lista == "instrumentos":
                pyxl_sheet.cell(row=i, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                                 right=Side(style="thin"), bottom=Side(style="thin"))
                max_width = len(str(pyxl_sheet.cell(row=i, column=j).value))
                if max_width > int(pyxl_sheet.column_dimensions["D"].width) and j == 4:
                    pyxl_sheet.column_dimensions["D"].width = max_width + 4
                if max_width > int(pyxl_sheet.column_dimensions["E"].width) and j == 5:
                    pyxl_sheet.column_dimensions["E"].width = max_width + 4
                if max_width > int(pyxl_sheet.column_dimensions["G"].width) and j == 7:
                    pyxl_sheet.column_dimensions["G"].width = max_width + 4
                if max_width > int(pyxl_sheet.column_dimensions["H"].width) and j == 8:
                    pyxl_sheet.column_dimensions["H"].width = max_width + 4
            elif tipo_lista == "linhas":
                pyxl_sheet.cell(row=i, column=j).border = Border(top=Side(style="hair"), left=Side(style="hair"),
                                                                 right=Side(style="hair"), bottom=Side(style="hair"))
                if j == 1:
                    pyxl_sheet.cell(row=i, column=j).value = i - 11
                if j == 2:
                    pyxl_sheet.merge_cells("B" + str(i) + ":C" + str(i))
                if j == 17:
                    pyxl_sheet.merge_cells("Q" + str(i) + ":R" + str(i))
            elif tipo_lista == "valvulas":
                pyxl_sheet.cell(row=i, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                                 right=Side(style="thin"), bottom=Side(style="thin"))
                if j == 1:
                    pyxl_sheet.cell(row=i, column=j).value = i - 11
    # Refaz a tabela de sinais para lista de instrumentos
    if tipo_lista == "instrumentos":
        lin = pyxl_sheet.max_row
        sinais = DataFrame({})
        for i in range(pd_sheet.shape[0]):
            if qr_sheet[qr_sheet.columns[3]].isin([pd_sheet[pd_sheet.columns[2]].iloc[i]]).any() == False:
                sinais = sinais.append(pd_sheet.loc[[i]])
        pyxl_sheet.cell(row=lin + 2, column=10).value = "SINAIS FÍSICOS - (SDCD)"
        pyxl_sheet.cell(row=lin + 3, column=10).value = "AI2 (2 fios)"
        pyxl_sheet.cell(row=lin + 3, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[10]] == 1].shape[0] + \
                                                        sinais[sinais[sinais.columns[9]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 4, column=10).value = "AI4 (4 fios)"
        pyxl_sheet.cell(row=lin + 4, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[11]] == 1].shape[0] + \
                                                        sinais[sinais[sinais.columns[10]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 5, column=10).value = "A0"
        pyxl_sheet.cell(row=lin + 5, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[12]] == 1].shape[0] + \
                                                        sinais[sinais[sinais.columns[11]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 6, column=10).value = "DI"
        pyxl_sheet.cell(row=lin + 6, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[13]] == 1].shape[0] + \
                                                        sinais[sinais[sinais.columns[12]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 7, column=10).value = "D0"
        pyxl_sheet.cell(row=lin + 7, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[14]] == 1].shape[0] + \
                                                        sinais[sinais[sinais.columns[13]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 9, column=10).value = "SINAIS REDE - (PROFIBUS DP)"
        pyxl_sheet.cell(row=lin + 10, column=10).value = "AI"
        pyxl_sheet.cell(row=lin + 10, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[15]] == 1].shape[0] + \
                                                         sinais[sinais[sinais.columns[14]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 11, column=10).value = "A0"
        pyxl_sheet.cell(row=lin + 11, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[16]] == 1].shape[0] + \
                                                         sinais[sinais[sinais.columns[15]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 12, column=10).value = "DI"
        pyxl_sheet.cell(row=lin + 12, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[17]] == 1].shape[0] + \
                                                         sinais[sinais[sinais.columns[16]] == 'X'].shape[0]
        pyxl_sheet.cell(row=lin + 13, column=10).value = "D0"
        pyxl_sheet.cell(row=lin + 13, column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[18]] == 1].shape[0] + \
                                                         sinais[sinais[sinais.columns[17]] == 'X'].shape[0]
        for b in range(2, 14):
            if b != 8:
                pyxl_sheet.cell(row=lin + b, column=10).font = Font(name="Tahoma", bold=True)
                pyxl_sheet.cell(row=lin + b, column=17).font = Font(name="Tahoma", bold=True)
                pyxl_sheet.cell(row=lin + b, column=10).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                                        right=Side(style="thin"),
                                                                        bottom=Side(style="thin"))
                pyxl_sheet.cell(row=lin + b, column=17).border = Border(top=Side(style="thin"), left=Side(style="thin"),
                                                                        right=Side(style="thin"),
                                                                        bottom=Side(style="thin"))

            if b == 2 or b == 9:
                pyxl_sheet.merge_cells("J" + str(lin + b) + ":R" + str(lin + b))
            else:
                pyxl_sheet.merge_cells("J" + str(lin + b) + ":P" + str(lin + b))
                pyxl_sheet.merge_cells("Q" + str(lin + b) + ":R" + str(lin + b))
                pyxl_sheet.cell(row=lin + b, column=17).alignment = Alignment(horizontal="center", vertical="center")
        lin += 14
    progress_recorder.set_progress(2, 3, 'Revisando o documento')
    tmp = create_path()
    pyxl_sheet.print_area = "A1:" + get_column_letter(pyxl_sheet.max_column) + str(lin)
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, new_template=new_temp, linha_inicial=lini,
                            tipo_lista=tipo_lista)
    new_template = ospath.join(tmp, 'revisado-' + ospath.basename(lista))
    pyxl_wb.save(new_template)
    zip_file = zip_path(tmp)
    progress_recorder.set_progress(3, 3, 'Revisando o documento')
    return zip_file


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def verificar_lista_compra(self, list_file, query_file):
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 3, 'Verificando a query')
    pyxl_wb = load_workbook(list_file)
    pyxl_sheet = pyxl_wb['LIST']
    # Prepara o arquivo da query
    pd_wb = ExcelFile(query_file)
    # Verifica se a query está certa
    query_sheet = pd_wb.parse()
    query_header = {x: fstring(x) for x in query_sheet.columns}
    query_sheet.rename(columns=query_header, inplace=True)
    dict_error = {}
    for title in pd_wb.sheet_names[2:]:
        pd_sheet = pd_wb.parse(sheet_name=title, header=None, usecols=[1, 6, 29])
        pd_sheet[6] = [row[6] if not isnull(row[6]) else row[1] for index, row in pd_sheet.iterrows()]
        del pd_sheet[1]
        pd_sheet.dropna(inplace=True)
        pd_index = ('identificação(tagnº)', 'linha(pipe)(diam/sch)/equip', 'serviço',
                    'conexãoaoprocesso', 'mediadescription', 'designpressure(ps)',
                    'designtemperature(ts)', 'pressurenorm', 'temperaturenorm',
                    'modelo', 'acessórios')
        pd_sheet = Series(
            {fstring(item[6]): item[29] for index, item in pd_sheet.iterrows() if fstring(item[6]) in pd_index})
        if pd_sheet.size != len(pd_index):
            raise Exception('Tamanho errado, a etapa de verificação da query não poderá continuar')
        if query_sheet['positionnocustomer'].isin([title]).any():
            row = query_sheet[query_sheet['positionnocustomer'] == title].iloc[0]
        for index in ('designpressure(ps)', 'designtemperature(ts)',
                      'pressurenorm', 'temperaturenorm'):
            pd_sheet[index] = verifica_valor(pd_sheet[index], float)
            row[index] = verifica_valor(row[index], float)
        for index, item in pd_sheet.iteritems():
            title_error = []
            if not row.isin([item]).any():
                title_error.append((index, item))
            if title_error:
                dict_error.update({title: title_error})
    progress_recorder.set_progress(1, 3, 'Verificando a lista')
    # Verifica se a lista está certa
    query_sheet['measuringrangemin'] = [row['faixadecalibrada'].split(' ')[0] for index, row in query_sheet.iterrows()]
    query_sheet['measuringrangemax'] = [row['faixadecalibrada'].split(' ')[2] for index, row in query_sheet.iterrows()]
    query_header = ('pressurenorm', 'consistencynorm', 'designtemperature(ts)',
                    'loopdescription', 'pipe/equip.no', 'measuringrangemin',
                    'temperaturenorm', 'densitynorm', 'mediadescription',
                    'designpressure(ps)', 'measuringrangemax', 'positionnocustomer')
    dict_header = {fstring(pyxl_sheet.cell(row=4, column=x).value): x
                   for x in range(1, pyxl_sheet.max_column + 1)
                   if fstring(pyxl_sheet.cell(row=4, column=x).value) in query_header}
    query_sheet.rename(columns=dict_header, inplace=True)
    del_columns = [x for x in query_sheet.columns if x not in dict_header.values()]
    for key in del_columns:
        del query_sheet[key]
    # Verificação
    for i in range(5, pyxl_sheet.max_row + 1):
        value_key = pyxl_sheet.cell(row=i, column=6).value
        if query_sheet[6].isin([value_key]).any():
            row = query_sheet[query_sheet[6] == value_key].iloc[0]
            for j, pd_value in row.iteritems():
                pyxl_value = pyxl_sheet.cell(row=i, column=j).value
                if verificar_valores(pyxl_value, pd_value):
                    pyxl_sheet.cell(row=i, column=j).fill = PatternFill(start_color="FFFFFF00", end_color="FFFFFF00",
                                                                        fill_type='solid')
        if value_key in dict_error:
            pyxl_sheet.cell(row=i, column=6).fill = PatternFill(start_color="FF0000", end_color="FF0000",
                                                                fill_type='solid')
    # Cria a pasta temporária.
    progress_recorder.set_progress(2, 3, 'Preparando para o download')
    tmp = create_path()
    new_template = ospath.join(tmp, 'revisado-' + ospath.basename(list_file))
    pyxl_wb.save(new_template)
    zip_file = zip_path(tmp)
    progress_recorder.set_progress(3, 3, 'Concluido')
    return zip_file

def a1pro_list_options(requests):
    """
    Lista as opções em função do id do campo selecionado pelo usuário no front-end via AJAX pelo método GET.
    """
    if requests.method == 'GET':
        return JsonResponse({'resposta': return_list(requests.GET.get('table'), requests.GET.get('find'))})


def a1pro_select_insert(requests):
    """
    Obtém os dados da opção selecionada ou insere dados no banco.
    """
    if requests.method == 'GET':
        return JsonResponse({'status': selected_opt(requests.GET.get('table'), requests.GET.get('find'))})


class A1Pro(View):
    """
    Classe para view do super aplicativo da elétrica, contendo as antigas telas em modais integrados por AJAX
    """

    @verify_user(tool='A1Pro')
    def get(self, request):
        """
        Método GET quando a página é aberta pela primeira vez,
        Input:
            request: Obj
                Enviado por urls.py, método builtin do Django
        returns:
            render HTML e envia {'nvl_acc': acesso} contendo o nível de acesso do usuário, caso esse seja menor que 4,
            caso contrário, o usuário não terá acesso à ferramenta
        """
        request.session['a1pro'] = {}
        acesso = request.session['user_info']['A1Pro']

        if acesso < 4:  # Convidados (nível 4) não podem acessar
            return render(request, 'eletrica/a1pro.html', {'nvl_acc': acesso, 'list_os': return_list('TbOsProjeto'),
                                                           'sustentacoes': sustentacoes_tipos_sus_fix_ct + [
                                                               'FIXAÇÃO DE ELETROCALHA']})
        else:
            return render(request, 'erros/error.html')


class A1ProControl(View):

    @verify_user(tool='A1ProControl')
    def get(self, request):
        persons = {obj.tb_to_ac_id_per.tb_per_id: obj.tb_to_ac_id_per.tb_per_name for obj in
                   TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1Pro')}
        return render(request, 'eletrica/a1procontrol.html',
                      {'list_os': return_list('TbOsProjeto'), 'list_persons': persons})


class RegisterOs(View):
    """
    View que registrar uma OS caso ela ainda não exista
    """

    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax and request.POST:
            # registra os formularios no banco
            data_register = {'num': request.POST.get('num'),  # pega os dados vindos do front end
                             'sep': request.POST.get('sep'),
                             'client': request.POST.get('client'),
                             'project': request.POST.get('project'),
                             'desc': request.POST.get('desc'),
                             'num_proj': request.POST.get('num_proj'),
                             'initials': request.POST.get('initials_client'),
                             'unid': request.POST.get('unid_fabril'),
                             'path': request.POST.get('path'),
                             'finish': request.POST.get('finish')}
            FKSO = None
            SearchFKSO = TbServiceOrder.objects.filter(tb_so_num=data_register['num'])  # pesquisa de chave estrangeira
            if SearchFKSO:
                FKSO = SearchFKSO[first_element_queryset]
            cad_model = TbOsProjeto(tb_os_p_num=data_register['num'], tb_os_p_cod_cliente=data_register['initials'],
                                    tb_os_p_projeto=data_register['project'],
                                    tb_os_p_uni_fabril=data_register['unid'],
                                    tb_os_p_cliente=data_register['client'],
                                    tb_os_p_desc=data_register['desc'],
                                    tb_os_p_caracter_tag=data_register['sep'], tb_os_p_id_os=FKSO.tb_so_num,
                                    tb_os_p_finish_proj=True if data_register['finish'] == 'true' else False)
            try:
                cad_model.save()
                msg_return = {'success': 'OS registrada com sucesso!'}
            except IntegrityError:
                msg_return = {'error': 'Não podemos criar essa OS pois ja temos uma com esse código!'}
            return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class SearchOs(View):
    """
    View que pega a OS digita e exibe todos seus campos nos formularios
    post: Usa o numero da os para fazer a pesquisa no banco e entregar para o front end
    """

    def post(self, request):
        num_os = request.POST.get('num_os')  # numero OS que veio do front end
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=num_os)  # pesquisa num OS para verificação
        datas = {
            'num': ObjOs.tb_os_p_num,
            'sep': ObjOs.tb_os_p_caracter_tag,
            'client': ObjOs.tb_os_p_cliente,
            'project': ObjOs.tb_os_p_projeto,
            'num_proj': ObjOs.tb_os_p_desc,
            'initials': ObjOs.tb_os_p_cod_cliente,
            'unid': ObjOs.tb_os_p_uni_fabril,
            'path': ObjOs.tb_os_p_path,
            'finish': bool(ObjOs.tb_os_p_finish_proj)
        }
        return HttpResponse(json.dumps(datas), content_type='application/json')


class UpdateOs(View):
    """
    View que atualiza os dados tirados da pesquisa feita na view SearchOs
    """

    def post(self, request):
        datas = {  # dados que vieram do front end
            'search': request.POST.get('num'),
            'sep': request.POST.get('sep'),
            'client': request.POST.get('client'),
            'project': request.POST.get('project'),
            'desc': request.POST.get('desc'),
            'num_proj': request.POST.get('num_proj'),
            'initials': request.POST.get('initials_client'),
            'unid': request.POST.get('unid_fabril'),
            'path': request.POST.get('path'),
            'finish': request.POST.get('finish')}

        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=datas['search'])  # pesquisa o objeto no banco
        if datas['sep']:
            ObjOs.tb_os_p_caracter_tag = datas['sep']
        if datas['client']:
            ObjOs.tb_os_p_cliente = datas['client']
        if datas['project']:
            ObjOs.tb_os_p_projeto = datas['project']
        if datas['desc']:
            ObjOs.tb_os_p_desc = datas['desc']
        if datas['initials']:
            ObjOs.tb_os_p_cod_cliente = datas['initials']
        if datas['unid']:
            ObjOs.tb_os_p_uni_fabril = datas['unid']
        if datas['path']:
            ObjOs.tb_os_p_path = datas['path']
        ObjOs.tb_os_p_finish_proj = datas['finish'] == 'true'
        ObjOs.save()
        return HttpResponse(json.dumps({'return': {'success': 'OS atualizada com sucesso!'}}),
                            content_type='application/json')


class DropOs(View):
    """
    View que exclui a OS caso ela não tenha cadastramento de area
    """

    def get(self, request):
        num_os = request.GET.get('num')  # numero OS que veio do front end
        SearchOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)  # pesquisa o numero OS no banco
        if SearchOs:
            ObjOs = SearchOs[first_element_queryset]
            ObjOs.delete()
            msg_return = 'Os deletada com sucesso!!'
        else:
            msg_return = 'Os não encontrada, selecione uma OS existente e tente novamente!!'
        return HttpResponse(json.dumps({'return': msg_return}))


class RegisterArea(View):
    """
    Classe que registrar os dados da Area no banco.
    """

    def post(self, request):
        data_register = {  # dados que vieram do front end
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'os': request.POST.get('os'),
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=data_register['os'])  # verifica FK
        reg_datas = TbArea(tb_area_id_os_p=ObjOs, tb_area_desc=data_register['desc'],
                           tb_area_nome=data_register['cdg'])
        try:
            reg_datas.save()
            msg_return = f'Area registrada com sucesso na os {ObjOs.tb_os_p_num}'
        except IntegrityError:
            msg_return = 'Area ja existente nessa Os'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class ListOptionsArea(View):
    """
    Classe que lista as opções no formulario para selecionar
    """

    def get(self, request, os):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
        Areas = [obj_area.tb_area_nome for obj_area in TbArea.objects.filter(tb_area_id_os_p=ObjOs)]
        return HttpResponse(json.dumps({'Areas': Areas}), content_type='application/json')


class ManipulationFormsArea(View):
    """
    Classe que manda os dados de acordo com o codigo da Area para o front end
    """

    def post(self, request):
        cdg_area = request.POST.get('cdg')  # codigo da area que veio do front end
        Os = request.POST.get('os')
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=Os)
        Area = TbArea.objects.get(tb_area_nome=cdg_area, tb_area_id_os_p=ObjOs)  # pesquisa o codigo no banco
        datas = {
            'cdg': Area.tb_area_nome,
            'desc': Area.tb_area_desc,
        }
        return HttpResponse(json.dumps(datas), content_type='application/json')


class UpdateArea(View):
    """
    Classe que atualiza os atributos do objeto
    """

    def post(self, request):
        datas = {  # dados que veio do front end
            'search': request.POST.get('cdg_search'),
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'os': request.POST.get('os'),
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=datas['os'])
        SearchArea = TbArea.objects.filter(tb_area_nome=datas['search'],
                                           tb_area_id_os_p=ObjOs)  # pesquisa o objeto para poder atualizar ele
        if SearchArea:
            ObjArea = SearchArea[first_element_queryset]
            if datas['cdg']:
                ObjArea.tb_area_nome = datas['cdg']
            if datas['desc']:
                ObjArea.tb_area_desc = datas['desc']
            ObjArea.save()
            msg_return = f'Area {ObjArea.tb_area_nome} atualizada!!'
        else:
            msg_return = 'Não encontramos essa Área!!'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class DropArea(View):
    """
    Classe que exclui o objeto se ele não existir uma Sub Area cadastrada
    """

    def get(self, request):
        cdg_area = request.GET.get('cdg')
        os = request.GET.get('os')
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
        SearchArea = TbArea.objects.filter(tb_area_nome=cdg_area, tb_area_id_os_p=ObjOs)  # pega o objeto do banco
        if SearchArea:
            obj_area = SearchArea[first_element_queryset]
            list_sub_areas = TbSubArea.objects.filter(tb_sub_area_id_area=obj_area)
            for sub_area in list_sub_areas:
                equip_tag_sub_area = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area=sub_area)
                for equips_sub_area in equip_tag_sub_area:
                    equip_obj = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=ObjOs,
                                                              tb_eq_ele_tag=equips_sub_area.tb_eq_sub_area_tag)
                    if equip_obj.exists():
                        equip_obj = equip_obj[first_element_queryset]
                        equip_obj.delete()
            obj_area.delete()
            msg_return = 'Area removida com sucesso!!'
        else:
            msg_return = 'Não podemos excluir uma Area inexistente!!'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class RegisterSubArea(View):
    """
    Classe que registra uma Sub Area
    """

    def post(self, request):
        datas = {  # pega os dados que vieram do front end
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'area': request.POST.get('area'),
            'os': request.POST.get('os')
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=datas['os'])
        ObjArea = TbArea.objects.get(tb_area_id_os_p=ObjOs, tb_area_nome=datas['area'])
        register_sub_area = TbSubArea(tb_sub_area_id_area=ObjArea, tb_sub_area_nome=datas['cdg'],
                                      tb_sub_area_desc=datas['desc'])
        try:
            register_sub_area.save()
            msg_return = 'Sub Area registrada com sucesso!!'
        except IntegrityError:
            msg_return = 'Erro ao criar Sub Area dentro dessa Area pois ja temos uma com esse codigo!!'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class ListOptionsSubArea(View):
    """
    Classe que lista as opções de Sub Area no formulario para selecionar
    """

    def get(self, request, area, os):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
        ObjArea = TbArea.objects.get(tb_area_nome=area, tb_area_id_os_p=ObjOs)
        SubAreas = [obj_sub_area.tb_sub_area_nome for obj_sub_area in
                    TbSubArea.objects.filter(tb_sub_area_id_area=ObjArea)]
        return HttpResponse(json.dumps({'SubAreas': SubAreas}), content_type='application/json')


class ManipulationFormsSubArea(View):
    """
    Classe que manda os campos da Sub Area com referencia ao código de pesquisa
    """

    def post(self, request):
        DatasSubArea = {
            'cdg': '',
            'desc': '',
        }
        os = request.POST.get('os')
        area = request.POST.get('area')
        cod_sub_area = request.POST.get('cdg')  # pega o codigo da sub area que veio do front end
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
        ObjArea = TbArea.objects.get(tb_area_nome=area, tb_area_id_os_p=ObjOs)
        SearchSubArea = TbSubArea.objects.filter(tb_sub_area_nome=cod_sub_area,
                                                 tb_sub_area_id_area=ObjArea)  # pesquisa o objeto com o cod da sub area
        ObjSubArea = SearchSubArea[first_element_queryset]
        DatasSubArea['cdg'] = ObjSubArea.tb_sub_area_nome
        DatasSubArea['desc'] = ObjSubArea.tb_sub_area_desc
        return HttpResponse(json.dumps(DatasSubArea), content_type='application/json')


class UpdateSubArea(View):
    """
    Classe que atualiza os atributos do objeto
    """

    def post(self, request):
        datas = {  # pega os dados que vieram do front end
            'search': request.POST.get('cdg_search'),
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'area': request.POST.get('area'),
            'os': request.POST.get('os')
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=datas['os'])
        ObjArea = TbArea.objects.get(tb_area_nome=datas['area'], tb_area_id_os_p=ObjOs)
        SearchSubArea = TbSubArea.objects.filter(tb_sub_area_nome=datas['search'],
                                                 tb_sub_area_id_area=ObjArea)  # pesquisa o objeto no banco
        if SearchSubArea:  # se não encontrar da ruim
            ObjSubArea = SearchSubArea[first_element_queryset]
            if datas['cdg']:
                ObjSubArea.tb_sub_area_nome = datas['cdg']
            if datas['desc']:
                ObjSubArea.tb_sub_area_desc = datas['desc']
            ObjSubArea.save()
            msg_return = f'Sub-Area {ObjSubArea.tb_sub_area_nome} Atualizada com sucesso!!'
        else:  # se encontrar atualiza
            msg_return = 'Não encontramos essa bendita Área para atualizar!!'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class DropSubArea(View):
    """
    Classe que deleta a Sub Area
    """

    def get(self, request):
        cdg_sub_area = request.GET.get('cdg')  # codigo sub area que veio do front end
        os = request.GET.get('os')
        area = request.GET.get('area')
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
        ObjArea = TbArea.objects.get(tb_area_nome=area, tb_area_id_os_p=ObjOs)
        SearchSubArea = TbSubArea.objects.filter(tb_sub_area_nome=cdg_sub_area,
                                                 tb_sub_area_id_area=ObjArea)  # pesquisa a sub area
        if SearchSubArea:
            SearchSubArea[first_element_queryset].delete()
            msg_return = 'Sub Area removida com sucesso'
        else:
            msg_return = 'Sub Area não encontrada parar removermos'
        return HttpResponse(json.dumps({'return': msg_return}), content_type='application/json')


class PrintDatasOsIndex(View):
    """
    Classe que exibe os dados na tela inicial de acordo com o numero da OS
    """

    def get(self, request):
        num_os = request.GET.get('num_os')  # numero da OS que veio do front end
        search_os = TbOsProjeto.objects.filter(tb_os_p_num=num_os)  # pesquisa o numero da os no banco
        if not search_os:  # se não encontrar da erro
            print("Nada foi encontrado")
            return JsonResponse({'erro': 'Não encontramos nenhuma OS com esse numero'})
        else:  # se encontrar manda pro front end
            obj = search_os[0]
            datas = {
                'num_os': obj.tb_os_p_num,
                'project': obj.tb_os_p_projeto,
                'num_proj': obj.tb_os_p_desc,
                'unid': obj.tb_os_p_uni_fabril,
                'client': obj.tb_os_p_cliente,
                'desc': obj.tb_os_p_desc,
            }

            return JsonResponse(datas)


class DownloadTemplateCargas(View):
    def get(self, request):
        Caminho = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "import_carga.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(),
                                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadCargasInDb(View):

    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            dir_to_file = str(ObjTaks.result).replace(r'"', '')

            with open(dir_to_file, 'rb') as excel:
                response = HttpResponse(excel.read(),
                                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(dir_to_file)
                return response
        else:
            return JsonResponse({'result': 'Houve um problema!'})

    def post(self, request, id_task):
        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Exportar Plano (DWG)",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg')

            task = export_plan.apply_async(args=[os_str, area_str],
                                           task_id=new_task_id,
                                           countdown=1,
                                           queue='files_using_dwg')

            save_task_user_id(task)
            return JsonResponse({'id': new_task_id, 'status': 'Task iniciada'})

        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)

class UploadExcelCargas(View):
    def post(self, request, id_task):
        if 'Arquivo' in request.FILES:
            osNum = request.POST['OSNUM']
            file_in_memory = request.FILES['Arquivo']
            direct_temp = upload(file_in_memory)
            # task = import_cargas(direct_temp, osNum, debug=True)
            task = import_cargas.delay(direct_temp, osNum)
            save_task_user_id(task)

            return JsonResponse({'id': task.id})
        else:
            return Http404

    @verify_user(tool='A1Pro')
    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        str_result = json.loads(str(ObjTaks.result))['path']
        df_import = pd.read_excel(str_result)
        df_import[column_aux_default_0] = df_import[column_aux_style]
        df_import = df_import.drop([column_aux_style], axis=axis_y, inplace=False)
        df_import.rename(columns={column_aux_default_0: column_aux_style}, inplace=True)

        result = render_to_string('eletrica/TableBase.html', {'dataframe': df_import})

        return JsonResponse({'ImportData': result})


class TableResult(View):
    @verify_user(tool='A1Pro')
    def get(self, request, task_id):
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        str_result = json.loads(str(ObjTaks.result))['path']['path_styles']
        df_import = pd.read_excel(str_result)
        df_import[column_aux_default_0] = df_import[column_aux_style]
        df_import = df_import.drop([column_aux_style], axis=axis_y, inplace=False)
        df_import.rename(columns={column_aux_default_0: column_aux_style}, inplace=True)

        result = render_to_string('eletrica/TableBase.html', {'dataframe': df_import})

        return render(request, 'eletrica/ImportTableResult.html', {'table': result, 'task_id': task_id})


class ExportTableResultLig(View):

    def get(self, request, task_id):
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        path = json.loads(str(ObjTaks.result))['path']['path_not_styles']
        file_excel = open(path, 'rb')
        return FileResponse(file_excel, content_type='application/xlsx')


class LoadCargas(View):
    @verify_acess_tool_a1pro('Ligações')
    def get(self, request):
        OS = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OS)
        QsetArea = TbArea.objects.filter(tb_area_id_os_p=TbOs)
        ListArea = [i.tb_area_nome for i in QsetArea]
        QsetSubArea = TbSubArea.objects.filter(tb_sub_area_id_area__tb_area_nome__in=ListArea)
        ListSubArea = list(set([i.tb_sub_area_nome for i in QsetSubArea]))
        QsetStatus = TbStatus.objects.filter()
        ListStatus = [i.tb_stt_nome for i in QsetStatus]
        QsetFuncao = TbFuncaoOs.objects.filter(tb_fos_id_os=TbOs)
        ListFuncao = [(i.tb_fos_id_fg.tb_fg_nome, i.tb_fos_id_fg.tb_fg_tipo, i.pk) for i in QsetFuncao]
        QsetTipoPartida = TbTipoPartida.objects.filter()
        ListaTipoPartida = [(i.tb_tp_nome, i.tb_tp_desc, i.tb_tp_tipo) for i in QsetTipoPartida]
        ListTagsAlimentador = TbEquipEletric.objects.filter(
            Q(tb_eq_ele_tipo=type_equip_painel) or Q(tb_eq_ele_tipo=type_equip_trafo), tb_eq_ele_id_os_p=TbOs)
        SinaisOs = TbSinaisOs.objects.filter(tb_sos_id_os_p=TbOs)
        SinaisOs = [i.tb_sos_id_sinais.tb_sinais_nome for i in SinaisOs]
        AcessOs = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=TbOs)
        AcessOs = [i.tb_acess_os_id_acess.tb_acess_nome for i in AcessOs]
        context = {'OS': OS, 'Area': Area, 'ListArea': ListArea, 'ListStatus': ListStatus,
                   'ListFuncao': ListFuncao, 'ListaPartida': ListaTipoPartida, 'TagsAlimentador': ListTagsAlimentador,
                   'SinaisOs': SinaisOs, 'AcessOs': AcessOs}
        return render(request, 'eletrica/cad_carga/cad_carga_main.html', context)


class RetornaEquipOs(View):

    def get(self, request):
        OsA1Pro = request.GET['OSA1PRO']
        AreaA1Pro = request.GET['AREAA1PRO']
        TipoEquip = request.GET['TIPOEQUIP']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsA1Pro)
        TagInOs = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=AreaA1Pro,
                                                tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
        QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=TbOs, tb_eq_ele_tipo__startswith=TipoEquip,
                                                 tb_eq_ele_tag__in=TagInOs)
        tagsequip = [{'tag': i.tb_eq_ele_tag,
                      'id': i.pk,
                      'color': detect_color_bg_eqp(i)} for i in QsetEqps]
        return JsonResponse({'Equips': tagsequip})


class RetornaEquipOsCadastroForcaControle(View):

    def get(self, request):
        OsA1Pro = request.GET['OSA1PRO']
        AreaA1Pro = request.GET['AREAA1PRO']
        TipoEquip = request.GET['TIPOEQUIP']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsA1Pro)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=AreaA1Pro,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        # TagInOsPk = [i.pk for i in BuscaTagInOs]
        QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=TbOs, tb_eq_ele_tipo=TipoEquip,
                                                 tb_eq_ele_tag__in=TagInOs)
        # TbEquipEletric.
        TipicosForca = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in=QsetEqps)
        lista_tipicos_forca = [i.tb_equipamento_tip_cod for i in TipicosForca]
        lista_eq_forca = [i.tb_equipamento_tip_eq.pk for i in TipicosForca]
        lista_tipicos_forca = list(set(lista_tipicos_forca))
        QsetEqpsFinal = QsetEqps.exclude(tb_eq_ele_id__in=lista_eq_forca)
        AcessoriosOs = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=TbOs)
        EqpComAcessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_acess_os__in=AcessoriosOs,
                                                         tb_ace_eqp_id_eqp__in=QsetEqps)
        AcessoriosEquipamentos = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess__in=EqpComAcessorios)
        lista_tipicos_acessorios = [i.tb_acessequips_tip_cod for i in AcessoriosEquipamentos]
        lista_tipicos_acessorios = list(set(lista_tipicos_acessorios))

        tipicos_com_leito = []
        motores_pendentes_acessorios = []
        for i in lista_tipicos_forca:
            if i[3] in ['L', 'S']:
                tipicos_com_leito.append(i)

        try:
            IdTipicosAcessCadastrados = TbTipicosForcaAcessequips.objects.filter(
                tb_acessequips_tip_cod__in=lista_tipicos_acessorios)
            lista_equipamentos_com_acessorios = [i.tb_acessequips_tip_acess.tb_ace_eqp_id_eqp.pk for i in
                                                 IdTipicosAcessCadastrados]
            queryset_tipicos_com_leito = TbTipicosForcaEquipamentos.objects.filter(
                tb_equipamento_tip_cod__in=tipicos_com_leito)
            lista_equipamentos_com_leito = [i.tb_equipamento_tip_eq.pk for i in queryset_tipicos_com_leito]
            lista_equipamentos_com_leito = list(set(lista_equipamentos_com_leito))
            QsEqpsComAcessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=lista_equipamentos_com_leito)
            lista_equipamentos_com_leito = set([i.tb_ace_eqp_id_eqp.pk for i in QsEqpsComAcessorios])
            for i in lista_equipamentos_com_leito:
                if i not in lista_equipamentos_com_acessorios:
                    motor = TbEquipEletric.objects.get(pk=i).tb_eq_ele_tag
                    motores_pendentes_acessorios.append(motor)
            motores_pendentes_acessorios = list(set(motores_pendentes_acessorios))
        except Exception as e:
            print(e)

        tagsequip = [{'tag': i.tb_eq_ele_tag,
                      'id': i.pk,
                      'color': detect_color_bg_eqp(i)} for i in QsetEqpsFinal]
        return JsonResponse(
            {'Equips': tagsequip, 'Acess': motores_pendentes_acessorios, 'TipicosForca': lista_tipicos_forca,
             'TipicosAcessorios': lista_tipicos_acessorios})


class RetornaEquipDestOS(View):

    def get(self, request):
        OsA1Pro = request.GET['OSA1PRO']
        TipoEquip = request.GET['TIPOEQUIP']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsA1Pro)
        TagInOs = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
        QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=TbOs, tb_eq_ele_tipo=TipoEquip,
                                                 tb_eq_ele_tag__in=TagInOs)
        tagsequip = [{'tag': i.tb_eq_ele_tag,
                      'id': i.pk} for i in QsetEqps]
        return JsonResponse({'Equips': tagsequip})


class RetornaEquipOrigTag(View):

    def get(self, request, eqp_dest):
        EqpDest = TbEquipEletric.objects.get(pk=eqp_dest)
        SearchLigInEquip = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=EqpDest)
        EquipsOrigReturn = [
            {'id_lig': obj.pk, 'id': obj.tb_lig_id_dest_eq_ele.pk, 'tag': obj.tb_lig_id_dest_eq_ele.tb_eq_ele_tag,
             'tipo_func': obj.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo,
             'func': obj.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome, 'sinal_acess': get_sinal_or_acess_lig(obj),
             'gera_cabos_lig': not obj.tb_lig_gera_cabos} for obj in
            SearchLigInEquip]
        return JsonResponse({'EquipsMorrings': EquipsOrigReturn})


class GetDatasAux(View):

    def get(self, request, id_eqp, type_lig):
        DatasAux = {'tag_cliente': '', 'fluxograma': '', 'local_planta': '', 'tag_eqp': '', 'pot_kw': '', 'pot_kva': '',
                    'pot_cv': '', 'corrente': '', 'tensao': '', 'grau_prot': '', 'fornecedor': '', 'area': '',
                    'sub_area': '',
                    'status': '', 'forma_construtiva': '', 'fabricante': '', 'rev': '', 'desc_pt': '', 'desc_en': '',
                    'obs': ''}
        Equip = TbEquipEletric.objects.get(pk=id_eqp)
        DatasAux['tag_eqp'] = Equip.tb_eq_ele_tag
        ObjAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=Equip, tb_ali_aux_id_tali__tb_tali_nome=type_lig)
        DatasAux['pot_kw'] = ObjAux.tb_ali_aux_potencia_kw
        DatasAux['pot_kva'] = ObjAux.tb_ali_aux_potencia_kva
        DatasAux['pot_cv'] = ObjAux.tb_ali_aux_potencia_cv
        DatasAux['tensao'] = ObjAux.tb_ali_aux_tensao
        DatasAux['corrente'] = ObjAux.tb_ali_aux_corrente
        DatasAux['desc_pt'] = ObjAux.tb_ali_aux_desc
        return JsonResponse({'Eqp': DatasAux})


class RetornaEqpInfo(View):

    def get(self, request, id_eqp):

        code_tip = funcao_find_detalhe_tip_of_motor(id_eqp)
        ObjEquipamento = TbEquipEletric.objects.get(pk=id_eqp)
        obj_os = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        AreaEqp, SubAreaEqp = find_area_sub_area_by_os_tag(obj_os, ObjEquipamento.tb_eq_ele_tag)
        AcessInEqp = {
            obj.tb_ace_eqp_id_acess_os.tb_acess_os_id: obj.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for
            obj in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=ObjEquipamento)}
        AuxInEquip = {obj.tb_ali_aux_id_tali.pk: obj.tb_ali_aux_id_tali.tb_tali_nome for obj in
                      TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=ObjEquipamento) if
                      obj.tb_ali_aux_id_tali.tb_tali_nome != 'PRIN'}
        Equipamento = {'tag_eqp': ObjEquipamento.tb_eq_ele_tag, 'tag_cliente': ObjEquipamento.tb_eq_ele_tag_cliente,
                       'fluxograma': ObjEquipamento.tb_eq_ele_fluxograma,
                       'local_planta': ObjEquipamento.tb_eq_ele_local_planta,
                       'pot_kw': ObjEquipamento.tb_eq_ele_potencia_kw, 'pot_kva': ObjEquipamento.tb_eq_ele_potencia_kva,
                       'pot_cv': ObjEquipamento.tb_eq_ele_potencia_cv, 'corrente': ObjEquipamento.tb_eq_ele_corrente,
                       'tensao': ObjEquipamento.tb_eq_ele_tensao,
                       'grau_prot': ObjEquipamento.tb_eq_ele_grau_protecao,
                       'fornecedor': ObjEquipamento.tb_eq_ele_fornecedor,
                       'status': ObjEquipamento.tb_eq_ele_id_stt.tb_stt_id,
                       'forma_construtiva': ObjEquipamento.tb_eq_ele_forma_construtiva,
                       'fabricante': ObjEquipamento.tb_eq_ele_fabricante, 'rev': ObjEquipamento.tb_eq_ele_rev,
                       'desc_pt': ObjEquipamento.tb_eq_ele_desc_pt, 'desc_en': ObjEquipamento.tb_eq_ele_desc_en,
                       'obs': ObjEquipamento.tb_eq_ele_obs, 'area': AreaEqp, 'sub_area': SubAreaEqp,
                       'acessorios': AcessInEqp, 'auxiliares': AuxInEquip, 'tipo_equip': ObjEquipamento.tb_eq_ele_tipo,
                       'gerar_cabo': bool(ObjEquipamento.tb_eq_ele_gerar_cabo),
                       'code_tipico': code_tip}
        Motor = {}
        if ObjEquipamento.tb_eq_ele_tipo == 'MO':
            ObjMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=ObjEquipamento)
            Carcaca = ObjMotor.tb_info_motor_carcaca
            Partida = ObjMotor.tb_info_motor_id_tp
            nome_carcaca = ''
            id_partida = 'none'
            rotacao = ''
            Npolos = ''
            TipoRotor = ''
            TipoMotor = ''
            IpIn = ''
            fp_partida = ''
            if Carcaca:
                nome_carcaca = Carcaca

            if Partida:
                id_partida = Partida.tb_tp_id

            if ObjMotor.tb_info_motor_rotacao:
                rotacao = ObjMotor.tb_info_motor_rotacao

            if ObjMotor.tb_info_motor_npolos:
                Npolos = ObjMotor.tb_info_motor_npolos

            if ObjMotor.tb_info_motor_tipo_rotor:
                TipoRotor = ObjMotor.tb_info_motor_tipo_rotor

            if ObjMotor.tb_info_motor_tipo_motor:
                TipoMotor = ObjMotor.tb_info_motor_tipo_motor

            if ObjMotor.tb_info_motor_ip_in:
                IpIn = ObjMotor.tb_info_motor_ip_in

            if ObjMotor.tb_info_motor_fp_partida:
                fp_partida = ObjMotor.tb_info_motor_fp_partida

            Motor = {'rotacao': rotacao, 'npolos': Npolos, 'tipo_rotor': TipoRotor,
                     'tipo_motor': TipoMotor, 'carcaca': nome_carcaca, 'Partida': id_partida, 'ip_in': IpIn,
                     'fp_partida': fp_partida}
        datas_return = {}
        datas_return['Eqp'] = Equipamento
        if Motor:
            datas_return['Motor'] = Motor
        datas_return['saidas'] = [] if ObjEquipamento.tb_eq_ele_tipo != 'TR' else \
            [ObjIoTrafo.tb_io_trf_tensao for ObjIoTrafo in TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=ObjEquipamento)]
        return JsonResponse(datas_return)


class RetornaLigacaoInfo(View):

    def get(self, request, id_ligacao):
        DatasLig = return_eqp_orig_and_lig_info(id_ligacao)
        return JsonResponse({'LigInfos': DatasLig})


class DatasEqp(View):

    def get(self, request):
        data = json.loads(request.GET['data'])
        Equip = data['Eqp']
        Motor = data['Motor']
        Osnum = request.COOKIES['OS']
        msg_return = insert_or_update_equip(Equip, Motor, Osnum, data['tipo'])
        return JsonResponse({'data': msg_return})


class DeleteLigacao(View):
    def get(self, request, id_ligacao):
        Lig = TbLigacao.objects.get(pk=id_ligacao)
        TagOrig = Lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        TagDest = Lig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag
        Lig.delete()
        return JsonResponse({'data': f'Ligação entre {TagOrig} e {TagDest} removida com sucesso!!'})


class DeleteEqp(View):
    def get(self, request, id_eqp):
        Equipamento = TbEquipEletric.objects.get(pk=id_eqp)
        TagEqp = Equipamento.tb_eq_ele_tag
        Equipamento.delete()
        return JsonResponse({'data': f'{TagEqp} Removido com sucesso!!'})


class SearchCub(View):
    def get(self, request, Tag, cub_search):
        cub_search = str(cub_search).strip()
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjEqp = TbEquipEletric.objects.get(pk=Tag)
        QsetCubs = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_id_os_p=ObjOs, tb_cub_id_eq_ele=ObjEqp,
                                        tb_cub_nome__istartswith=cub_search)
        QsetCubs = [i.tb_cub_nome for i in QsetCubs]
        return JsonResponse({'data': QsetCubs})


class SearchGav(View):
    def get(self, request, Tag, cub_search, gav_search):
        cub_search = str(cub_search).strip()
        gav_search = str(gav_search).strip()
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        QsetGavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                        tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=Tag,
                                        tb_gav_id_cub__tb_cub_nome__istartswith=cub_search,
                                        tb_gav_nome__istartswith=gav_search)
        QsetGavs = [i.tb_gav_nome for i in QsetGavs]
        return JsonResponse({'data': QsetGavs})


class SetupAcessorios(View):
    """
    Classe para trazer acessorios e Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    @verify_acess_tool_a1pro('Setup Sinais e Acess')
    def get(self, request):
        # Abaixo os Objetos recebem um List Comprehension que acessam as colunas necessárias da tabela, transformando o Queryset em uma lista.
        os_A1pro = request.COOKIES['OS']
        all_acess_for_os = [(a) for a in TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p__tb_os_p_num=os_A1pro)]
        all_sinais_for_os = [(s) for s in TbSinaisOs.objects.filter(tb_sos_id_os_p__tb_os_p_num=os_A1pro)]
        list_acessorios = [(i.tb_acess_os_id_acess.tb_acess_nome,
                            i.pk,
                            i.tb_acess_os_id_acess.tb_acess_desc) for i in all_acess_for_os]
        list_sinais = [(j.tb_sos_id_sinais.tb_sinais_nome,
                        j.pk,
                        j.tb_sos_id_sinais.tb_sinais_desc) for j in all_sinais_for_os]
        list_secao = [{'desc': k.tb_sec_desc, 'id': k.pk} for k in TbSecao.objects.all()]
        list_formacao = [{'id': t.pk, 'tipo': t.tb_form_tipo, 'desc': t.tb_form_desc} for t in TbFormacao.objects.all()]
        list_isol = [{'material': c.tb_isol_material, 'id': c.tb_isol_id} for c in TbIsol.objects.all()]
        list_cl_isol = [{'desc': d.tb_list_ci_desc, 'id': d.tb_list_ci_id} for d in TbListClasseIsol.objects.all()]

        data_response = {'Acessorio': list_acessorios,
                         'Sinais': list_sinais,
                         'Secao': list_secao,
                         'Formacao': list_formacao,
                         'Isolacao': list_isol,
                         'ClasseIsolacao': list_cl_isol}

        return JsonResponse(data_response)

    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'OptionSelecionado' in request.POST:
                option_select = json.loads(request.POST.get('OptionSelecionado'))
                ObjAcessOs = TbAcessoriosOs.objects.get(pk=option_select)
                SetupAcess = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=ObjAcessOs)
                DatasSetupAcess = {'Form': None, 'Sec': None, 'Isol': None, 'ClassIsol': None, 'TypeForm': None}
                if SetupAcess:
                    ObjSetupAcess = SetupAcess[0]
                    DatasSetupAcess['Form'] = ObjSetupAcess.tb_setup_acess_id_form.pk
                    DatasSetupAcess['Sec'] = ObjSetupAcess.tb_setup_acess_id_sec.pk
                    DatasSetupAcess['Isol'] = ObjSetupAcess.tb_setup_acess_id_isol.pk
                    DatasSetupAcess['ClassIsol'] = ObjSetupAcess.tb_setup_acess_ci_id_iso.pk
                    DatasSetupAcess['TypeForm'] = ObjSetupAcess.tb_setup_acess_id_form.tb_form_tipo
                data_response = {'DadosAcessorio': DatasSetupAcess}

                return JsonResponse(data_response)


class SetupSinais(View):
    """
    Classe para trazer dados dos Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'SinalSelecionado' in request.POST:
                option_select = json.loads(request.POST.get('SinalSelecionado'))
                Sinal = TbSinaisOs.objects.get(pk=option_select)
                SetupSinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=Sinal)
                DatasSetupSinal = {'Form': None, 'Sec': None, 'Isol': None, 'ClassIsol': None, 'TypeForm': None}
                if SetupSinal:
                    ObjSetupSinal = SetupSinal[0]
                    DatasSetupSinal['Form'] = ObjSetupSinal.tb_setup_sin_id_form.pk
                    DatasSetupSinal['Sec'] = ObjSetupSinal.tb_setup_sin_id_sec.pk
                    DatasSetupSinal['Isol'] = ObjSetupSinal.tb_setup_sin_id_isol.pk
                    DatasSetupSinal['ClassIsol'] = ObjSetupSinal.tb_setup_sin_ci_id_iso.pk
                    DatasSetupSinal['TypeForm'] = ObjSetupSinal.tb_setup_sin_id_form.tb_form_tipo
                return JsonResponse({'DadosSinal': DatasSetupSinal})


class AtualizaAcessorio(View):
    """
    Classe para atualizar dados dos Acessórios de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'UpdateAcessorio' in request.POST:
                option_select = json.loads(request.POST.get('UpdateAcessorio'))
                acessorio = int(option_select['IDAcessorio'])
                formacao = int(option_select['IDFormacao'])
                secao = int(option_select['IDSecao'])
                isol = int(option_select['IDIsol'])
                cl_isol = int(option_select['IDClasseIsol'])
                tb_acessorio = TbAcessoriosOs.objects.get(tb_acess_os_id=acessorio)
                tb_formacao = TbFormacao.objects.get(tb_form_id=formacao)
                tb_secao = TbSecao.objects.get(tb_sec_id=secao)
                tb_isol = TbIsol.objects.get(tb_isol_id=isol)
                tb_cl_isol = TbListClasseIsol.objects.get(tb_list_ci_id=cl_isol)
                obj_acessorio = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=tb_acessorio)
                if obj_acessorio.exists():
                    obj_acessorio = obj_acessorio[0]
                    obj_acessorio.tb_setup_acess_id_form = tb_formacao
                    obj_acessorio.tb_setup_acess_id_sec = tb_secao
                    obj_acessorio.tb_setup_acess_id_isol = tb_isol
                    obj_acessorio.tb_setup_acess_ci_id_iso = tb_cl_isol
                else:
                    obj_acessorio = TbSetupAcessorios(tb_setup_acess_id_acess_os=tb_acessorio,
                                                      tb_setup_acess_id_form=tb_formacao,
                                                      tb_setup_acess_id_sec=tb_secao,
                                                      tb_setup_acess_id_isol=tb_isol,
                                                      tb_setup_acess_ci_id_iso=tb_cl_isol)
                obj_acessorio.save()
                return JsonResponse({})


class AtualizaSinal(View):
    """
    Classe para atualizar dados dos Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'UpdateSinais' in request.POST:
                option_select = json.loads(request.POST.get('UpdateSinais'))
                sinal = int(option_select['IDSinal'])
                formacao = int(option_select['IDFormacao'])
                secao = int(option_select['IDSecao'])
                isol = int(option_select['IDIsol'])
                cl_isol = int(option_select['IDClasseIsol'])
                tb_sinal = TbSinaisOs.objects.get(tb_sos_id=sinal)
                tb_formacao = TbFormacao.objects.get(tb_form_id=formacao)
                tb_secao = TbSecao.objects.get(tb_sec_id=secao)
                tb_isol = TbIsol.objects.get(tb_isol_id=isol)
                tb_cl_isol = TbListClasseIsol.objects.get(tb_list_ci_id=cl_isol)
                obj_sinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=tb_sinal)
                if obj_sinal.exists():
                    obj_sinal = obj_sinal[0]
                    obj_sinal.tb_setup_sin_id_form = tb_formacao
                    obj_sinal.tb_setup_sin_id_sec = tb_secao
                    obj_sinal.tb_setup_sin_id_isol = tb_isol
                    obj_sinal.tb_setup_sin_ci_id_iso = tb_cl_isol
                else:
                    obj_sinal = TbSetupSinais(tb_setup_sin_id_sinais_os=tb_sinal,
                                              tb_setup_sin_id_form=tb_formacao,
                                              tb_setup_sin_id_sec=tb_secao,
                                              tb_setup_sin_id_isol=tb_isol,
                                              tb_setup_sin_ci_id_iso=tb_cl_isol)
                obj_sinal.save()
                return JsonResponse({})


class LoadEquipamentos(View):
    @verify_acess_tool_a1pro('Equipamentos')
    def get(self, request):
        OS = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        TiposPartidas = [(i.tb_tp_nome, i.tb_tp_desc, i.tb_tp_tipo, i.pk) for i in TbTipoPartida.objects.all()]
        ListArea = [obj_area.tb_area_nome for obj_area in TbArea.objects.filter(tb_area_id_os_p__tb_os_p_num=OS)]
        AllStatus = {obj.pk: obj.tb_stt_nome for obj in TbStatus.objects.all()}
        context = {'OS': OS, 'Area': Area, 'TiposPartida': TiposPartidas, 'List_Areas': ListArea,
                   'AllStatus': AllStatus}
        return render(request, 'eletrica/equipamentos.html', context)


class VerifyToolsUserA1Pro(View):

    def get(self, request):
        num_os = request.COOKIES['OS']
        id_person = request.session.get('user_info')['id_user']
        obj_hierarchy_gerent = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        verify_if_person_is_gerent = TbControlUsers.objects.filter(tb_control_id_person=id_person,
                                                                   tb_control_id_hierarchy=obj_hierarchy_gerent)
        if verify_if_person_is_gerent:
            name_hierarchy = 'GERENTE DE DISCIPLINA'
        else:
            obj_os = TbOsProjeto.objects.get(tb_os_p_num=num_os)
            search_hierarchy = TbControlUsers.objects.filter(tb_control_id_person=id_person, tb_control_id_os=obj_os)
            if search_hierarchy:
                obj_hierarchy = search_hierarchy[0].tb_control_id_hierarchy
                name_hierarchy = obj_hierarchy.tb_lh_type_user
            else:
                name_hierarchy = 'USUÁRIO DA DISCIPLINA'
        return JsonResponse({'name_hierarchy': name_hierarchy})


class SubAreasPerArea(View):

    def get(self, request, area):
        Os = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        SubAreas = [obj_subarea.tb_sub_area_nome for obj_subarea in
                    TbSubArea.objects.filter(tb_sub_area_id_area__tb_area_nome=area,
                                             tb_sub_area_id_area__tb_area_id_os_p=Os)]
        return JsonResponse({'sub_areas': SubAreas})


class DebugA1Pro(View):

    def get(self, request):
        OsNum = request.COOKIES['OS']
        area = request.COOKIES['Area']
        task = debug_a1pro_v2.delay(OsNum, area)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DownloadDebugFile(View):
    def get(self, request, id_task):
        path = loads(TaskResult.objects.get(task_id=id_task).result)['return'].replace('"', '')
        file = open(os.path.normpath(path), 'rb')
        return FileResponse(file, content_type='application/zip')


class A1Resumotbr(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        OsNum = request.COOKIES['OS']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=OsNum)
        context = tensions_tbr_per_type_eqp(OsNum)
        if TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjOs):
            context['all_tbr'] = [(obj_tbr.pk, obj_tbr.tb_tbr_info_tensao, obj_tbr.tb_tbr_info_tipo_equipamento) for
                                  obj_tbr
                                  in TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjOs)]
        else:
            context['all_tbr'] = ''
        return render(request, 'eletrica/resumo_tbr.html', context)

    def post(self, request):
        dir_file_xlsx = upload(request.FILES.get('file'))
        json_datas = json.loads(request.POST.get('json'))
        os_num = request.COOKIES['OS']
        task = import_tbr.delay(json_datas['tensao'], json_datas['fagrup'], json_datas['type_eqp'], json_datas['cc'],
                                dir_file_xlsx, os_num)
        # task = import_tbr(json_datas['tensao'], json_datas['fagrup'], json_datas['type_eqp'], json_datas['cc'],
        #                         dir_file_xlsx, os_num, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DeleteTbr(View):

    def delete(self, request, id_tbr):
        ObjTbr = TbTbrInfo.objects.get(pk=id_tbr)
        ObjTbr.delete()
        return JsonResponse({'finish': 'Tchau pra essa TBR!'})


class ListaCabos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        context = {}
        context['OS'] = request.COOKIES['OS']
        context['Area'] = request.COOKIES['Area']
        return render(request, 'eletrica/listacabos.html', context)

    def post(self, request):
        file = upload(request.FILES.getlist('filesRotaXlSX'))
        name_file = request.POST.get('listNameFile')
        if '.xlsx' in file:
            file_rota = file
        else:
            file_rota = f'{file}\\{name_file}'
        try:
            #  function = file_import_rotas(file_rota, request.COOKIES['OS'], request.COOKIES['Area'], debug=True)
            function = file_import_rotas.delay(file_rota, request.COOKIES['OS'], request.COOKIES['Area'])
            save_task_user_id(function)
            return JsonResponse({'task_id': function.id})
            # return JsonResponse({'response': function})
        except:
            return JsonResponse(
                {'response': {'error': 'Não foi possivel cadastrar os dados pois a função retornou erro!'}})


class DistMedia(View):
    def get(self, request):
        dist = ''
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjArea = TbArea.objects.get(tb_area_id_os_p=ObjOs, tb_area_nome=request.COOKIES['Area'])
        SearchDistMedia = TbDistMedia.objects.filter(tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea)
        if SearchDistMedia:
            ObjDistMedia = SearchDistMedia[first_element_queryset]
            dist = ObjDistMedia.tb_mc_dist
        return JsonResponse({'dist': dist})

    def post(self, request):
        dist = json.loads(request.POST.get('dist_media'))['dist']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjArea = TbArea.objects.get(tb_area_id_os_p=ObjOs, tb_area_nome=request.COOKIES['Area'])
        SearchDistMedia = TbDistMedia.objects.filter(tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea)
        if SearchDistMedia:
            ObjDistMedia = SearchDistMedia[first_element_queryset]
            ObjDistMedia.tb_mc_dist = dist
            ctrl = 'Atualizada'
        else:
            ObjDistMedia = TbDistMedia(tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea, tb_mc_dist=dist)
            ctrl = 'Criada'
        ObjDistMedia.save()
        return JsonResponse({'return': f'Distância Média {ctrl} na OS: {ObjOs.tb_os_p_num}'})


class FormacaoTag(View):

    def get(self, request):
        OsNum = request.COOKIES['OS']
        register_all_ftags_and_caractere(OsNum)
        ObjOs = return_tb_os(OsNum)
        AllFTags = {}
        for ObjFTag in TbFormacaoTag.objects.filter(tb_ft_id_os=ObjOs):
            first_carac = ''
            tag_selected = ''
            if ObjFTag.tb_ft_first_caractere:
                first_carac = ObjFTag.tb_ft_first_caractere
            if ObjFTag.tb_ft_tag_selected:
                tag_selected = ObjFTag.tb_ft_tag_selected
            AllFTags[ObjFTag.tb_ft_tipo_cabo] = {'first_carac': first_carac, 'tag': tag_selected}
        return JsonResponse({'AllFTag': AllFTags})

    def post(self, request):
        DatasFTag = json.loads(request.POST.get('AllDatas'))
        ObjOs = return_tb_os(request.COOKIES['OS'])
        dict_formated_kwargs_func = {key_tag_selected_ftag: DatasFTag['tag'],
                                     key_first_carac_ftag: DatasFTag['first_carac']}
        return_formacao_tag(ObjOs, DatasFTag['tipo_cabo'], **dict_formated_kwargs_func)
        return JsonResponse({'return': f'Critério de formação de TAG atualizado com sucesso!!'})


class CaracteresSinaisOrAcess(View):
    def get(self, request):
        DatasFront = json.loads(request.GET.get(key_pattern_send_request))
        ObjOs = return_tb_os(request.COOKIES['OS'])
        TipoCabo = DatasFront['tipo_cabo']
        CaractereNum = int(DatasFront['carac_num'])
        ObjFTag = return_formacao_tag(ObjOs, TipoCabo)
        if TipoCabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=DatasFront['sinal_acess'])
            return_formacao_tag_caractere_acessorio(ObjFTag, CaractereNum, ObjAcessOs)
        else:
            ObjSinalOs = TbSinaisOs.objects.get(pk=DatasFront['sinal_acess'])
            return_formacao_tag_caractere_sinal(ObjFTag, CaractereNum, ObjSinalOs)
        return JsonResponse({})


class TensionsInFTag(View):

    def get(self, request):
        DatasFront = json.loads(request.GET.get(key_pattern_send_request))
        carac_num = int(DatasFront['carac_num'])
        tipo_cabo = DatasFront['tipo_cabo']
        sinal_acess = DatasFront['sinal_acess']
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None
        if tipo_cabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=sinal_acess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
        elif tipo_cabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=sinal_acess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
        else:
            uni_or_multi = DatasFront['uni_or_mult']
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, uni_or_multi)
        AllTensions = {
            ObjFTagTensao.pk: {'tensao': ObjFTagTensao.tb_t_ft_tensao, 'caractere': ObjFTagTensao.tb_t_ft_caractere}
            for ObjFTagTensao in TbFormacaoTagTensao.objects.filter(tb_t_ft_id_c_ft=ObjFTagC,
                                                                    tb_t_ft_id_c_ft_sin=ObjFTagCSinal,
                                                                    tb_t_ft_id_c_ft_acess=ObjFTagCAcess)}
        return JsonResponse({'AllTensions': AllTensions})

    def post(self, request):
        DatasFront = json.loads(request.POST.get(key_pattern_send_request))
        DatasTension = DatasFront['DatasTension']
        TipoCabo = DatasFront['TipoCabo']
        carac_num = int(DatasFront['carac_num'])
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, TipoCabo)
        SinalAcess = DatasFront['sinal_acess']
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None
        if TipoCabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=SinalAcess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
        elif TipoCabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=SinalAcess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
        else:
            uni_or_mult = DatasFront['uni_or_multi']
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, uni_or_mult)
        for new_tension in DatasTension:
            kwargs_ftag_tensao = {key_carac_ftag_tensao: DatasTension[new_tension]['caractere'],
                                  key_tensao_ftag_tensao: float(DatasTension[new_tension]['tension'])}
            ObjFTagTensao = None
            if DatasTension[new_tension]['id_exists'] != "":
                ObjFTagTensao = TbFormacaoTagTensao.objects.get(pk=DatasTension[new_tension]['id_exists'])
            return_formacao_tag_tensao(ObjFTagC, ObjFTagCAcess, ObjFTagCSinal,
                                       float(DatasTension[new_tension]['tension']), ObjFTagTensao, **kwargs_ftag_tensao)
        return JsonResponse({'return': 'Tensões atualizadas com sucesso!!'})


class DelTensaoFTag(View):

    def delete(self, request, id_tensao_del):
        ObjFTagTensao = TbFormacaoTagTensao.objects.get(pk=id_tensao_del)
        ObjFTagTensao.delete()
        return JsonResponse({'return': 'Tensão removida!'})


class FasesInFTag(View):

    def get(self, request):
        DatasFront = json.loads(request.GET.get(key_pattern_send_request))
        ObjOs = return_tb_os(request.COOKIES['OS'])
        tipo_cabo = DatasFront['tipo_cabo']
        carac_num = int(DatasFront['carac_num'])
        sinal_acess = DatasFront['sinal_acess']
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None
        if tipo_cabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=sinal_acess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
        elif tipo_cabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=sinal_acess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
        else:
            multi_or_uni = DatasFront['uni_or_mult']
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, multi_or_uni)
        AllFases = {first_fase_ftag: '', second_fase_ftag: '', third_fase_ftag: ''}
        SearchFasesInFtag = TbFormacaoTagFases.objects.filter(tb_f_ft_id_c_ft=ObjFTagC,
                                                              tb_f_ft_id_c_ft_sin=ObjFTagCSinal,
                                                              tb_f_ft_id_c_ft_acess=ObjFTagCAcess)
        for ObjFTagFases in SearchFasesInFtag:
            AllFases[ObjFTagFases.tb_f_ft_fase] = ObjFTagFases.tb_f_ft_caractere
        return JsonResponse({'AllFases': AllFases})

    def post(self, request):
        DatasFront = json.loads(request.POST.get(key_pattern_send_request))
        fases_values = DatasFront['fases_values']
        parametros = DatasFront['parametros']
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, parametros['tipo_cabo'])
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None
        if parametros['tipo_cabo'] == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=parametros['sinal_acess'])
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, int(parametros['carac_num']), ObjAcessOs)
        elif parametros['tipo_cabo'] == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=parametros['sinal_acess'])
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, int(parametros['carac_num']), ObjSinalOs)
        else:
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, int(parametros['carac_num']), parametros['uni_or_mult'])
        for fase in fases_values:
            if fases_values[fase] != "":
                kwargs_for_func = {key_carac_ftag_fase: fases_values[fase]}
                return_formacao_tag_fases(ObjFTagC, ObjFTagCAcess, ObjFTagCSinal, fase, **kwargs_for_func)
        return JsonResponse({'return': 'Fases atualizadas com sucesso!!'})


class TipoAlimInFTag(View):

    def put(self, request):
        AllTipAlim = list(TbTipoAlimentacao.objects.all().values())
        return JsonResponse({'AllTipAlim': AllTipAlim})

    def delete(self, request):
        id_tipo_alim = json.loads(request.body.decode('utf-8'))[key_pattern_send_request]
        ObjFTagTipoAlim = TbFormacaoTagTipoAlim.objects.get(pk=id_tipo_alim)
        ObjFTagTipoAlim.delete()
        return JsonResponse({'return': 'Tipo de alimentação removida!'})

    def get(self, request):
        DatasFront = json.loads(request.GET.get(key_pattern_send_request))
        carac_num = int(DatasFront['carac_num'])
        tipo_cabo = DatasFront['tipo_cabo']
        sinal_acess = DatasFront['sinal_acess']
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None
        if tipo_cabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=sinal_acess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
        elif tipo_cabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=sinal_acess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
        else:
            uni_or_multi = DatasFront['uni_or_mult']
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, uni_or_multi)
        AllTipAlim = {
            ObjFTagTipoAlim.pk: {'alimentacao': ObjFTagTipoAlim.tb_t_ft_tipo_alim,
                                 'caractere': ObjFTagTipoAlim.tb_t_ft_caractere}
            for ObjFTagTipoAlim in TbFormacaoTagTipoAlim.objects.all()}
        return JsonResponse({'AllTipAlim': AllTipAlim})

    def post(self, request):
        DatasFront = json.loads(request.POST.get(key_pattern_send_request))
        DatasTipoAlim = DatasFront['DatasTipoAlim']
        TipoCabo = DatasFront['TipoCabo']
        carac_num = int(DatasFront['carac_num'])
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, TipoCabo)
        SinalAcess = DatasFront['sinal_acess']
        ObjFTagC = None
        ObjFTagCSinal = None
        ObjFTagCAcess = None

        # Verifica e atualiza sinal e acessório e tipo Unifilar/Multifilar
        if TipoCabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=SinalAcess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
        elif TipoCabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=SinalAcess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
        else:
            uni_or_mult = DatasFront['uni_or_multi']
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, uni_or_mult)

        # Itera sobre todas as alimentações setadas no front
        for new_alimentacao in DatasTipoAlim:
            # Cria dicionário de alimentação
            kwargs_ftag_alimentacao = {key_carac_ftag_alim: DatasTipoAlim[new_alimentacao]['caractere'],
                                       key_alim_ftag_alim: DatasTipoAlim[new_alimentacao]['alimentacao']}
            ObjFTagTipoAlim = None
            if DatasTipoAlim[new_alimentacao]['id_exists'] != "":
                # Busca objeto alimentação
                ObjFTagTipoAlim = TbFormacaoTagTipoAlim.objects.get(pk=DatasTipoAlim[new_alimentacao]['id_exists'])

            # Registra ou atualiza alimentação
            return_formacao_tag_tipo_alim(ObjFTagC, ObjFTagCAcess, ObjFTagCSinal,
                                          DatasTipoAlim[new_alimentacao]['alimentacao'], ObjFTagTipoAlim,
                                          **kwargs_ftag_alimentacao)
        return JsonResponse({'return': 'Alimentações atualizadas com sucesso!!'})


class FTagCaractere(View):

    def get(self, request):
        DatasFront = json.loads(request.GET.get(key_pattern_send_request))
        ObjOs = return_tb_os(request.COOKIES['OS'])
        tipo_cabo = DatasFront['tipo_cabo']
        carac_num = int(DatasFront['carac_num'])
        sinal_acess = DatasFront['sinal_acess']
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        DatasReturn = {'selected': None, 'apply': None, 'l_or_n': None}
        if tipo_cabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=sinal_acess)
            ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs)
            selected = ObjFTagCAcess.tb_c_ft_acess_selected_option
            apply = ObjFTagCAcess.tb_c_ft_acess_apply
            l_or_n = ObjFTagCAcess.tb_c_ft_acess_l_or_n
        elif tipo_cabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=sinal_acess)
            ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs)
            selected = ObjFTagCSinal.tb_c_ft_sin_selected_option
            apply = ObjFTagCSinal.tb_c_ft_sin_apply
            l_or_n = ObjFTagCSinal.tb_c_ft_sin_l_or_n
        else:
            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, DatasFront['uni_or_mult'])
            selected = ObjFTagC.tb_c_ft_selected_option
            apply = ObjFTagC.tb_c_ft_apply
            l_or_n = ObjFTagC.tb_c_ft_l_or_n
        if apply is None:
            apply = 0
        if l_or_n is None:
            l_or_n = ''
        DatasReturn['selected'] = selected
        DatasReturn['apply'] = apply
        DatasReturn['l_or_n'] = l_or_n
        return JsonResponse({'DatasCarac': DatasReturn})

    def post(self, request):
        DatasFront = json.loads(request.POST.get(key_pattern_send_request))
        parametros = DatasFront['parametros']
        carac_num = int(parametros['carac_num'])
        tipo_cabo = parametros['tipo_cabo']
        sinal_acess = parametros['sinal_acess']
        DatasCaractere = DatasFront['DatasCaractere']
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        kwargs_for_func = {key_apply_ftag_carac: int(DatasCaractere['apply']),
                           key_letter_or_number_ftag_carac: DatasCaractere['l_or_n'],
                           key_selected_option_ftag_carac: DatasCaractere['selected']}
        if tipo_cabo == tipo_cabo_acess_ftag:
            ObjAcessOs = TbAcessoriosOs.objects.get(pk=sinal_acess)
            return_formacao_tag_caractere_acessorio(ObjFTag, carac_num, ObjAcessOs, **kwargs_for_func)
        elif tipo_cabo == tipo_cabo_sinal_ftag:
            ObjSinalOs = TbSinaisOs.objects.get(pk=sinal_acess)
            return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjSinalOs, **kwargs_for_func)
        else:
            return_formacao_tag_caractere(ObjFTag, carac_num, parametros['uni_or_mult'], **kwargs_for_func)
        return JsonResponse({'return': 'Dados do caractere atualizados com sucesso!!'})


class LigsInListCabos(View):

    def get(self, request):
        tipo_eqp = request.GET.get('TIPOEQUIP')
        ObjOs = return_tb_os(request.COOKIES['OS'])
        ObjArea = return_tb_area(ObjOs, request.COOKIES['Area'])
        TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                      TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
        Ligs = [{'id': ObjLig.pk, 'lig': f'{ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag} - '
                                         f'{ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome} - '
                                         f'{ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag}'}
                for ObjLig in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                                       tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=tipo_eqp,
                                                       tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)]
        return JsonResponse({'AllLigs': Ligs})


# 12
class NomesPlanoDeCorteExibir(View):

    def get(self, request):
        area = request.COOKIES['Area']
        os_num = request.COOKIES['OS']
        current_rev = search_current_rev_pc(os_num, area)

        os_id, area_id = search_id_area_os(os_num, area)
        list_obj_pc_coil = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id,
                                                             tb_plano_corte_rev_consolidado=current_rev,
                                                             tb_plano_corte_status='CONSOLIDADO')
        list_name_coil = [(coil.pk, coil.tb_plano_corte_bobina_name) for coil in list_obj_pc_coil]
        for i in range(len(list_name_coil)):
            list_name_coil[i] = {'id': list_name_coil[i][0], 'coil': list_name_coil[i][1]}

        # preciso nomear isso
        """# dict_coil = {}
        list_specs = []
        for obj_coil in list_obj_pc_coil:
            coil_name = obj_coil.tb_plano_corte_bobina_name
            list_obj_pc_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_coil)
            for obj_cabos in list_obj_pc_cabos:
                circuit_tag = obj_cabos.tb_plano_corte_cabos_desc

                list_specs.append({'id': circuit_tag , 'lig': coil_name})"""
        return JsonResponse({'AllLigs': list_name_coil})


class DatasCargaListCabos(View):

    def get(self, request, id_lig):
        DatasReturn = {}
        ObjLig = TbLigacao.objects.get(pk=id_lig)
        ObjFunc = ObjLig.tb_lig_id_fos
        DatasReturn['pot'] = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kw
        DatasReturn['tensao'] = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao
        DatasReturn['func'] = ObjFunc.tb_fos_id_fg.tb_fg_nome
        DatasReturn['desc'] = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_pt
        DatasReturn['tipo_partida'] = ''
        DatasReturn['status_lig'] = ''
        SearchStatusLig = TbStatusGeracaoCabo.objects.filter(tb_st_gc_id_lig=ObjLig)
        if SearchStatusLig:
            DatasReturn['status_lig'] = SearchStatusLig[first_element_queryset].tb_st_gc_desc
        if ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo == type_equip_motor:
            try:
                ObjInfoMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele)
                DatasReturn['tipo_partida'] = ObjInfoMotor.tb_info_motor_id_tp.tb_tp_nome
            except:
                ...
        return JsonResponse({'DatasCarga': DatasReturn})


class CabosInLigListCabos(View):

    def get(self, request, id_lig):
        ObjLig = TbLigacao.objects.get(pk=id_lig)
        tags_cabos = {}
        search_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=ObjLig)
        if search_lista_cabos:
            ObjListaCabos = search_lista_cabos[first_element_queryset]
            search_tags_lista_cabos = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=ObjListaCabos)
            if search_tags_lista_cabos:
                for ObjListaCabosTags in search_tags_lista_cabos:
                    tags_cabos[ObjListaCabosTags.pk] = ObjListaCabosTags.tb_lc_tags_tag_cabo
        return JsonResponse({'AllCabosInLig': tags_cabos})


class CabosPlanoDeCorte(View):
    def get(self, request, id_pk):
        # Filtra cabos da bobina específica
        ObjPC = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__pk=id_pk)

        DatasCarga = []
        for obj in ObjPC:
            # Obtém a referência da bobina
            bobina = obj.tb_plano_corte_cabos_id_bobina
            # Busca informações da área da bobina usando a PK correta
            info_bobina = TbPlanoDeCorteArea.objects.get(pk=bobina.pk)
            # Monta o dicionário de resposta
            DatasCarga.append({
                'id': obj.pk,
                'coil': obj.tb_plano_corte_cabos_desc,
                'compri': obj.tb_plano_corte_cabos_comp,
                'isolacao': info_bobina.tb_plano_corte_bobina_name,
            })
        return JsonResponse({'DatasCarga': DatasCarga})


class InfoCabosInLigListCabos(View):
    def post(self, request, id_lig, id_cabo):
        ObjLig = TbLigacao.objects.get(pk=id_lig)
        ObjListaCabosTags = TbListaCabosTags.objects.get(pk=id_cabo)
        datas_front = json.loads(request.POST.get(key_pattern_send_request))
        rota = datas_front['rota']
        dist_manual = datas_front['dist_manual']
        dist_manual_checked = datas_front['dist_manual_checkbox']
        dist_tipo_instalacao = datas_front['dist_tipo_instalacao']
        dist_comp_elet_manual = datas_front['dist_comp_elet_manual']
        checkbox_tipo_inst = datas_front['checkbox_tipo_inst']
        checkbox_comp_elet = datas_front['checkbox_comp_elet']
        tag_cabo = replace_all_special_caracteres_for_underscor(ObjListaCabosTags.tb_lc_tags_tag_cabo)
        search_rota_pdms = TbRota.objects.filter(tb_rota_id_lig=ObjLig, tb_rota_circuito=tag_cabo)

        ObjListaCabosTags.tb_lc_tags_tipo_instalacao_manual = dist_tipo_instalacao
        ObjListaCabosTags.tb_lc_tags_tipo_select = checkbox_tipo_inst
        ObjListaCabosTags.save()

        if search_rota_pdms:
            ObjRotaPdms = search_rota_pdms[first_element_queryset]
            ObjRotaPdms.tb_rota_rota = rota
            ObjRotaPdms.tb_rota_dist_manual = dist_manual
            ObjRotaPdms.tb_rota_comp_elet_manual = dist_comp_elet_manual
            ObjRotaPdms.tb_rota_dist_manual_checked = dist_manual_checked
            ObjRotaPdms.tb_rota_comp_elet_check = checkbox_comp_elet
        else:
            ObjRotaPdms = TbRota(tb_rota_id_lig=ObjLig, tb_rota_circuito=tag_cabo,
                                 tb_rota_rota=rota, tb_rota_dist_manual=dist_manual,
                                 tb_rota_dist_manual_checked=dist_manual_checked,
                                 tb_rota_comp_elet_manual=dist_comp_elet_manual,
                                 tb_rota_comp_elet_check=checkbox_comp_elet,
                                 )
        ObjRotaPdms.save()
        return JsonResponse({'return': 'Alterações feitas com sucesso!'})


class DatasCaboListCabos(View):

    def get(self, request, id_cabo):
        area = request.COOKIES['Area']
        os_num = request.COOKIES['OS']
        ObjListaCabosTags = TbListaCabosTags.objects.get(pk=id_cabo)
        ObjLig = ObjListaCabosTags.tb_lc_tags_id_lc.tb_lista_cabos_id_lig
        ObjCarga = ObjLig.tb_lig_id_orig_eq_ele
        ObjAlimentador = ObjLig.tb_lig_id_dest_eq_ele
        tag_cabo = replace_all_special_caracteres_for_underscor(ObjListaCabosTags.tb_lc_tags_tag_cabo)
        gav_carga = ''
        gav_ali = ''
        dist_rota = ''
        dist_manual = ''
        comp_elet = ''
        comp_elet_check = 0
        com_elet_manual = 0
        dist_manual_checked = 0
        rota = ''
        obj_rotas = TbRota.objects.filter(tb_rota_id_lig=ObjLig, tb_rota_circuito=tag_cabo)
        if obj_rotas.exists():
            obj_rotas = obj_rotas.first()
            dist_manual_checked = obj_rotas.tb_rota_dist_manual_checked if obj_rotas.tb_rota_dist_manual_checked else 0
            dist_manual = obj_rotas.tb_rota_dist_manual if obj_rotas.tb_rota_dist_manual else ''
            dist_rota = obj_rotas.tb_rota_dist_rota if obj_rotas.tb_rota_dist_rota else ''
            comp_elet = obj_rotas.tb_rota_comp_elet if obj_rotas.tb_rota_comp_elet else ''
            comp_elet_check = obj_rotas.tb_rota_comp_elet_check if obj_rotas.tb_rota_comp_elet_check else ''
            com_elet_manual = obj_rotas.tb_rota_comp_elet_manual if obj_rotas.tb_rota_comp_elet_manual else ''
            rota = obj_rotas.tb_rota_rota if obj_rotas.tb_rota_rota else ''
        ObArea = TbArea.objects.get(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=os_num)
        bobina = return_bobiba_in_cabo(ObArea, ObjListaCabosTags.tb_lc_tags_tag_cabo)
        if ObjLig.tb_lig_id_orig_gav:
            gav_carga = f'{ObjLig.tb_lig_id_orig_gav.tb_gav_id_cub.tb_cub_nome}/{ObjLig.tb_lig_id_orig_gav.tb_gav_nome}'
        if ObjLig.tb_lig_id_dest_gav:
            gav_ali = f'{ObjLig.tb_lig_id_dest_gav.tb_gav_id_cub.tb_cub_nome}/{ObjLig.tb_lig_id_dest_gav.tb_gav_nome}'
        datas_return = {'tag_carga': ObjCarga.tb_eq_ele_tag, 'gav_carga': gav_carga,
                        'tag_ali': ObjAlimentador.tb_eq_ele_tag, 'gav_ali': gav_ali,
                        'class_isol': ObjListaCabosTags.tb_lc_tags_class_isol,
                        'isol': ObjListaCabosTags.tb_lc_tags_isol,
                        'secao': ObjListaCabosTags.tb_lc_tags_sec_calc,
                        'quant': ObjListaCabosTags.tb_lc_tags_id_lc.tb_lista_cabos_quant_sec,
                        'formacao': ObjListaCabosTags.tb_lc_tags_id_lc.tb_lista_cabos_polaridade,
                        'form_lst_tag': ObjListaCabosTags.tb_lc_tags_form_cabo,
                        'dist_calc': get_distance_for_use_parameter(ObjLig),
                        'tipo_instalacao': ObjListaCabosTags.tb_lc_tags_tipo_instalacao,
                        'tipo_instalacao_man': ObjListaCabosTags.tb_lc_tags_tipo_instalacao_manual,
                        'tipo_instalacao_check': ObjListaCabosTags.tb_lc_tags_tipo_select,
                        'dist_rota': dist_rota, 'comp_elet': comp_elet, 'comp_elet_check': comp_elet_check,
                        'dist_manual': dist_manual, 'dist_manual_checked': dist_manual_checked,
                        'rota': rota, 'form_f_tag': ObjListaCabosTags.tb_lc_tags_form_cabo,
                        'com_elet_manual': com_elet_manual,
                        'bobina': bobina}

        return JsonResponse({'DatasCabo': datas_return})


class AllFuncOsInConfigCC(View):

    def get(self, request):
        ObjOs = return_tb_os(request.COOKIES['OS'])
        all_funcs_os = [{'id': ObjFuncOs.pk, 'nome': ObjFuncOs.tb_fos_id_fg.tb_fg_nome,
                         'tensao': ObjFuncOs.tb_fos_id_fg.tb_fg_tensao} for ObjFuncOs in
                        TbFuncaoOs.objects.filter(tb_fos_id_os=ObjOs) if
                        ObjFuncOs.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao]
        return JsonResponse({'AllFuncs': all_funcs_os})


class NivelTensionFuncConfigCC(View):
    @verify_user(tool='A1Pro')
    def get(self, request, id_func_os):
        ObjFuncOs = TbFuncaoOs.objects.get(pk=id_func_os)
        datas_forms = None
        if ObjFuncOs.tb_fos_id_fg.tb_fg_tensao > 1000:
            # mt
            nivel_tensao = 'MT'
            modo_instalacao = md_calccabos.TbModoInstalacaoMt.objects.all()
            tensao = {i.pk: str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
                      for i in md_calccabos.TbTensaoIsolMt.objects.all()}
            tipo_cabo = md_calccabos.TbTipoCabosMt.objects.all()
            blindagem = md_calccabos.TbBlindagem.objects.all()
            secao_nominal = md_calccabos.TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=10.0)
            conformacao = md_calccabos.TbConformacaoCabosUnipolar.objects.all()
            context = {'ModoInstalacao': modo_instalacao,
                       'TipoCabo': tipo_cabo, 'Tensao': tensao,
                       'SecaoNominal': secao_nominal,
                       'Conformacao': conformacao, 'Blindagem': blindagem}
            page_render = render_to_string('eletrica/ConfigCalcCabosMT.html', context=context)
            search_config_cc_mt = TbConfigCalcCabosMt.objects.filter(tb_config_cc_mt_id_func=ObjFuncOs)
            if search_config_cc_mt:
                datas_forms = create_forms_data_front_c_cc_mt(search_config_cc_mt[first_element_queryset])
        else:
            # bt
            nivel_tensao = 'BT'
            maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome, i.tb_modo_inst_bt_enterrado) for i in

                                   md_calccabos.TbModoInstalacaoBt.objects.filter()]
            sistemas_ligacao = [(i.pk, i.tb_sis_lig_tipo, {str(j.pk): str(j.tb_tcl_tipo) for j in
                                                           md_calccabos.TbTipoCaboLigacao.objects.filter(
                                                               tb_tcl_id_sis_lig=i)}) for i
                                in md_calccabos.TbSistemaLigacao.objects.all()]
            cabos = [(i.pk, i.tb_tpc_bt_nome_cabo, i.tb_tpc_bt_material_isol) for i in
                     md_calccabos.TbTipoCabosBt.objects.all()]
            unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in
                                    md_calccabos.TbConformacaoCabosUnipolar.objects.all()]
            unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in
                                   md_calccabos.TbEspacamentoCabos.objects.all()]

            secao_cabos = [(i.pk, i.tb_sec_nc_mm2) for i in TbSecaoNominalCabos.objects.all()]

            fator_temperatura_ambiente = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in
                                          md_calccabos.TbFatorCorrecaoTemperatura.objects.filter(
                                              tb_fat_cort_ambiente='AMBIENTE')]
            fator_temperatura_solo = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in
                                      md_calccabos.TbFatorCorrecaoTemperatura.objects.filter(
                                          tb_fat_cort_ambiente='SOLO')]
            secao_cabos = [(i.pk, i.tb_sec_nc_mm2 if not float.is_integer(i.tb_sec_nc_mm2) else int(i.tb_sec_nc_mm2))
                           for i in md_calccabos.TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=2.5)]

            context_render = {'cabos': cabos, 'sistema_ligacao': sistemas_ligacao,
                              'maneira_instalar': maneira_de_instalar,
                              'conformacao_unipolar': unipolar_conformacao,
                              'espacamento_unipolar': unipolar_espacameno, 'secao_cabos': secao_cabos,
                              'fator_temperatura_ambiente': fator_temperatura_ambiente,
                              'fator_temperatura_solo': fator_temperatura_solo}
            page_render = render_to_string('eletrica/ConfigCalcCabosBT.html', context_render)
            search_config_cc_bt = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=ObjFuncOs)
            if search_config_cc_bt:
                datas_forms = create_forms_data_front_c_cc_bt(search_config_cc_bt[first_element_queryset])
        return JsonResponse({'page_render': page_render, 'nivel_tensao': nivel_tensao, 'datas_forms': datas_forms})


class ConfigCalcCabos(View):

    def post(self, request):
        datas_front = json.loads(request.POST.get(key_pattern_send_request))
        msg_return = create_or_update_config_cc_bt(datas_front)
        return JsonResponse({'return': msg_return})


class ConfigCalcCabosMt(View):

    def post(self, request):
        datas_front = json.loads(request.POST.get(key_pattern_send_request))
        msg_return = create_update_config_cc_mt(datas_front)
        return JsonResponse({'return': msg_return})


class GerarTipicos(View):
    @verify_user(tool='GerarTipicos')
    def get(self, request):
        list_rev = [1, 2, 3, 4]
        return render(request, 'eletrica/GerarTipicos.html', context={'Rev_tipicos': list_rev})


class GetListaCabosConsolidado(View):
    def get(self, request):
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        ObjConso = TbArquivosPontoConsolidacaoListaCabos.objects.filter(tb_arq_con_lc_id_os=ObjOs,
                                                                        tb_arq_con_lc_id_area=ObjArea).order_by(
            'tb_arq_con_lc_rev_consolidacao')
        list_pk_consolidacao = [i.tb_arq_con_lc_id for i in ObjConso]
        return JsonResponse({'data': list_pk_consolidacao})


class DownloadListaCabosConsolidado(View):
    def get(self, request, pk_consolidado):
        ObjConso = TbArquivosPontoConsolidacaoListaCabos.objects.get(pk=pk_consolidado)
        path_file_download = ObjConso.tb_arq_con_lc_path_file
        return FileResponse(open(path_file_download, 'rb'), content_type='application/zip')


class ConfigCodigosA1MAT(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
        func = TbFuncaoOs.objects.filter(tb_fos_id_os=os_num)
        sin = TbSinaisOs.objects.filter(tb_sos_id_os_p=os_num)
        acess = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os_num)
        obj_terra_neutro = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=os_num)
        dict_terminal = {'secao': '', 'cod_tipo_curto': '', 'cod_tipo_longo': ''}

        obj_terminal = TbImportacaoTerminais.objects.filter(tb_imp_term_id_os=os_num)
        if obj_terminal.exists():
            obj_terminal = obj_terminal.first()
            dict_terminal['secao'] = obj_terminal.tb_imp_term_sec
            dict_terminal['cod_tipo_curto'] = str(obj_terminal.tb_imp_term_tipo_curto)[0:9]
            dict_terminal['cod_tipo_longo'] = str(obj_terminal.tb_imp_term_tipo_longo)[0:9]

        if obj_terra_neutro.exists():
            obj_terra_neutro = obj_terra_neutro[first_element_queryset]
            cod_terra = obj_terra_neutro.tb_imp_cabos_cod_terra
            cod_neutro = obj_terra_neutro.tb_imp_cabos_cod_neutro
        else:
            cod_terra = ''
            cod_neutro = ''
        context = {'Funcao': func, 'Sinais': sin, 'Acessorios': acess, 'Secao': dict_secao_cod_a1mat,
                   'cod_terra': cod_terra, 'cod_neutro': cod_neutro, 'Terminal': dict_terminal}

        return render(request, 'eletrica/codigos_a1mat.html', context=context)

    def post(self, request):
        id_funcao = request.POST.get('FuncaoOS')
        try:
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
            funcao_os = TbFuncaoOs.objects.get(tb_fos_id_fg=id_funcao, tb_fos_id_os=os_num)
            lista_codigos = [
                (i.tb_imp_cod_unipolar, i.tb_imp_cod_bipolar, i.tb_imp_cod_tripolar, i.tb_imp_cod_tetrapolar,
                 i.tb_imp_cod_pentapolar, i.tb_imp_cod_shield)
                for i in TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=funcao_os.tb_fos_id)]
        except:
            lista_codigos = []
        return JsonResponse({'codigos_cabo': lista_codigos})


class CadastraAlimentacao(View):
    def post(self, request):
        id_cadastro = json.loads(request.POST.get('CODcabos'))
        try:
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
            list_material_not_exists = list()
            for chave, valor in id_cadastro.items():
                if chave == 'funcao_OS' and chave == 'atribui_funcs_check':
                    obj_material = TbMaterial.objects.filter(material_code__istartswith=valor)
                    if obj_material.exists():
                        continue
                    else:
                        list_material_not_exists.append(valor)
            all_funcs_check = True if id_cadastro['atribui_funcs_check'] == 1 else False
            if not list_material_not_exists:
                salva_codigos_alimentacao_a1mat(os_num, id_cadastro['funcao_OS'],
                                                id_cadastro['cabo_unipolar'], id_cadastro['cabo_bipolar'],
                                                id_cadastro['cabo_tripolar'], id_cadastro['cabo_tetrapolar'],
                                                id_cadastro['cabo_pentapolar'], id_cadastro['cabo_shield'],
                                                all_func=all_funcs_check)
                if all_funcs_check:
                    mensage_front = 'Códigos atribuidos a todas as funções'
                else:
                    mensage_front = 'Códigos atribuidos'
                return JsonResponse({'success': mensage_front})
            else:
                return JsonResponse({
                                        'error': f'Código(s) não encontrados no banco de materiais: {", ".join(list_material_not_exists)}'})

        except Exception as e:
            return JsonResponse({'error': f"Falha no cadastro de codigos de alimentação. Erro: {str(e)}"})


class CadastraSinais(View):
    def post(self, request):
        id_sinal = json.loads(request.POST.get('BuscaSinal'))
        os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
        sinais_os = TbSinaisOs.objects.get(tb_sos_id_sinais=id_sinal,
                                           tb_sos_id_os_p=os_num)
        cod_sin = [s.tb_imp_cod_sinais for s in TbImportacaoSinais.objects.filter(tb_imp_sin_id_os=sinais_os.tb_sos_id)]
        return JsonResponse({'cod_sinal': cod_sin})

    def get(self, request):
        id_sinal = json.loads(request.GET.get('SalvaSinal'))
        try:
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
            list_material_exists = TbMaterial.objects.filter(material_code=id_sinal['sinal'])
            if list_material_exists.exists():
                result = salva_codigos_sinais_a1mat(0, os_num, id_sinal['SelectSinal'], id_sinal['sinal'])
                return JsonResponse(result)
            else:
                return JsonResponse({'error': f'Código não encontrados no banco de materiais: '})

        except Exception as e:
            return JsonResponse({'error': f"Falha no cadastro de códigos de sinais. Erro: {str(e)}"})


class CadastraAcessorios(View):

    def post(self, request):
        id_acessorio = json.loads(request.POST.get('BuscaAcess'))
        os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
        acessorio_os = TbAcessoriosOs.objects.get(tb_acess_os_id_acess=id_acessorio,
                                                  tb_acess_os_id_os_p=os_num)
        cod_acess = [a.tb_imp_cod_acess for a in
                     TbImportacaoAcessorios.objects.filter(tb_imp_acess_id_os__pk=acessorio_os.tb_acess_os_id)]
        return JsonResponse({'cod_acessorio': cod_acess})

    def get(self, request):
        id_acessorio = json.loads(request.GET.get('SalvaAcessorios'))
        try:
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
            list_material_exists = TbMaterial.objects.filter(material_code=id_acessorio['acessorio'])
            if list_material_exists.exists():
                result = salva_codigos_acessorio_a1mat(0, os_num, id_acessorio['SelectAcesso'],
                                                       id_acessorio['acessorio'])
                return JsonResponse(result)
            else:
                return JsonResponse({'error': f'Código(s) não encontrados no banco de materiais'})

        except Exception as e:
            return JsonResponse({'error': f"Falha no cadastro de códigos de acesssórios. Erro: {str(e)}"})


class TemplateCodA1mat(View):
    """Função retorna arquivo de template para download."""

    def get(self, request):
        task = export_template_cod_a1_mat.delay(request.COOKIES.get('OS'))
        return JsonResponse({'task_id': task.id})

    def post(self, request):
        file = upload(request.FILES.get('CodA1mat'))
        os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
        task = percorre_excel_e_trata_dados.delay(os_num, file)
        # task = percorre_excel_e_trata_dados(os_num, file, True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.task_id})


class DownloadTemplateCodA1MatFilled(View):

    def get(self, request, task_id):
        dir_file = loads(TaskResult.objects.get(task_id=task_id).result).replace(r'"', '')
        return FileResponse(open(dir_file, 'rb'), content_type='application/zip')


class CadastraTerraNeutro(View):
    def post(self, request):
        dados = json.loads(request.POST.get('SalvaTerraNeutro'))
        try:
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
            list_material_not_exists = [valor
                                        for chave, valor in dados.items()
                                        if not TbMaterial.objects.filter(
                    material_code__istartswith=valor)]
            if not list_material_not_exists:
                result = salva_codigos_terra_neutro_a1mat(0, os_num, dados['terra'], dados['neutro'])
                return JsonResponse(result)
            else:
                return JsonResponse(
                    {
                        'error': f'Código(s) não encontrados no banco de materiais: {", ".join(list_material_not_exists)}'})

        except Exception as e:
            return JsonResponse({'error': f"Falha no cadastro de códigos de terra e neutro. Erro: {str(e)}"})


class CadastraTerminais(View):
    def get(self, request):
        try:
            os_numero = request.COOKIES.get('OS')

            if os_numero is not None:
                sec_terminal = float(request.GET.get('sec_terminal').replace(',', '.'))

                # Filtra para encontrar o tipo_curto
                tipo_curto_obj = TbImportacaoTerminais.objects.filter(
                    tb_imp_term_id_os__tb_os_p_num=os_numero,
                    tb_imp_term_sec__gte=sec_terminal
                ).first()

                tipo_curto = model_to_dict(tipo_curto_obj) if tipo_curto_obj else ''

                # Filtra para encontrar o tipo_longo
                tipo_longo_obj = TbImportacaoTerminais.objects.filter(
                    tb_imp_term_id_os__tb_os_p_num=os_numero,
                    tb_imp_term_sec__lt=sec_terminal
                ).first()

                tipo_longo = model_to_dict(tipo_longo_obj) if tipo_longo_obj else ''

                return JsonResponse({'return': {'tipo_curto': tipo_curto, 'tipo_longo': tipo_longo}})
            else:
                return JsonResponse({'return': ''})

        except Exception as e:
            return JsonResponse({'return': ''})

    def post(self, request):
        dados = json.loads(request.POST.get('SalvaTerminais'))
        try:
            # Busca objeto OS e códigos dos materiais
            os_num = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
            result = salva_codigos_terminais_tipo_curto_e_longo_a1mat(os_num, dados)

            return JsonResponse(result)

        # Caso alguma exceção inesperada aconteça retorna erro
        except Exception as e:
            return JsonResponse({'error': f"Falha no cadastro dos terminais. Erro: {str(e)}"})


class DistanciasInLig(View):

    def get(self, request, id_lig):
        ObjLig = TbLigacao.objects.get(pk=id_lig)
        search_rota_pdms = TbRota.objects.filter(tb_r_pdms_id_lig=ObjLig)
        dict_return = {'dist_manual_checked': False, 'dist_manual': '', 'dist_rota': ''}
        if search_rota_pdms:
            ObjRotaPdms = search_rota_pdms[first_element_queryset]
            dist_manual_checked = bool(ObjRotaPdms.tb_r_pdms_dist_manual_checked)
            if ObjRotaPdms.tb_r_pdms_dist_manual:
                dict_return['dist_manual'] = ObjRotaPdms.tb_r_pdms_dist_manual
            if ObjRotaPdms.tb_r_pdms_dist_rota:
                dict_return['dist_rota'] = ObjRotaPdms.tb_r_pdms_dist_rota
            dict_return['dist_manual_checked'] = dist_manual_checked
        return JsonResponse({'datas_dist_lig': dict_return})


class TrataDocumento(View):

    def post(self, request):

        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            if request.POST.get('Campo') == 'Compare':

                TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                                 task_name="Comparação de revisões.",
                                                 user_id=user_id if user_id else 0,
                                                 user_name=user_name,
                                                 os_num=os_str,
                                                 area_num=area_str,
                                                 status='PENDING',
                                                 worker_queue='files_using_dwg',
                                                 type='HEAVY')

                file_xlsx_previous = upload(request.FILES.getlist('filesComparePreviousXLSX'))
                file_xlsx_next = upload(request.FILES.getlist('filesCompareNextXLSX'))
                name_rev_prev = request.POST.get('File_rev_0')
                name_rev_next = request.POST.get('File_rev_next')
                dict_rev = loads(request.POST.get('Dict_Rev'))

                # Verifica se file_xlsx_previous contém ".xlsx" no nome
                if ".xlsx" not in file_xlsx_previous:
                    file_xlsx_previous += f'\\{name_rev_prev}'

                # Verifica se file_xlsx_next contém ".xlsx" no nome
                if ".xlsx" not in file_xlsx_next:
                    file_xlsx_next += f'\\{name_rev_next}'

                # task = rev_tipicos.delay(file_xlsx_previous, file_xlsx_next, int(dict_rev['rev_next']))
                # task = rev_tipicos(file_xlsx_previous, file_xlsx_next, int(dict_rev['rev_next']), debug=True)

                task = rev_tipicos.apply_async(args=[file_xlsx_previous, file_xlsx_next, int(dict_rev['rev_next'])],
                                               task_id=new_task_id,
                                               countdown=1,
                                               queue='files_using_dwg')
                save_task_user_id(task)

            else:

                TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                                 task_name="Extração lista de materiais.",
                                                 user_id=user_id if user_id else 0,
                                                 user_name=user_name,
                                                 os_num=os_str,
                                                 area_num=area_str,
                                                 status='PENDING',
                                                 worker_queue='files_using_dwg',
                                                 type='HEAVY')

                file_xlsx = upload(request.FILES.getlist('filesXLSX'))
                name_file = request.POST.get('Name_file_xlsx')
                dir_dwg = upload(request.FILES.getlist('filesDWG'))
                checkbox = json.loads(request.POST.get('Dict_check'))
                list_id = json.loads(request.POST.get('listID'))
                list_file_dwg = []
                path_win = pathlib.Path(dir_dwg)

                # Verifica se file_xlsx contém ".xlsx" no nome
                if ".xlsx" not in file_xlsx:
                    file_xlsx += f'\\{name_file}'

                if '.dwg' not in dir_dwg:
                    for file in path_win.iterdir():
                        if os.path.basename(file) in list_id:
                            if file.is_file():
                                list_file_dwg.append(str(file))
                else:
                    list_file_dwg.append(dir_dwg)
                # percorre arquivo para encontrar lista de materiais
                # task = percorre_dwg.delay(list_file_dwg, file_xlsx, checkbox['num_cliente'], checkbox['cod_fornecedor'],debug=False)
                # task = percorre_dwg(list_file_dwg, file_xlsx, False, False, debug=True)

                task = percorre_dwg.apply_async(args=[list_file_dwg, file_xlsx, checkbox['num_cliente'], checkbox['cod_fornecedor']],
                                                task_id=new_task_id,
                                                countdown=1,
                                                queue='files_using_dwg')
                save_task_user_id(task)
            request.session['task_id'] = task.task_id
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)

    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            dir_to_file = str(ObjTaks.result).replace(r'"', '') if ObjTaks.task_name != 'eletrica.rev_tipicos' else \
                loads(ObjTaks.result)['data_return'].replace(r'"', '')
            with open(dir_to_file, 'rb') as pdf:
                response = HttpResponse(pdf, content_type="application/zip")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(dir_to_file)
                return response
        else:
            return JsonResponse({'result': 'Houve um problema ao baixar o ZIP!'})


class ListaMateriaisPeloRevit(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/GeraListaRevit.html')

    def post(self, request):
        dados_cabecalho = loads(request.POST.get('dict_request'))
        file_capa = upload(request.FILES.get('FileCapa'))
        file_template = upload(request.FILES.get('FileTemplate'))
        file_revit = upload(request.FILES.get('FileRevit'))
        dir_dwg = upload(request.FILES.getlist('FilesDWG'))
        # task = processa_dados_revit(file_revit, file_template, dir_dwg, file_capa, dados_cabecalho, debug=True)
        task = processa_dados_revit.delay(file_revit, file_template, dir_dwg, file_capa, dados_cabecalho)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class CabecalhoListaRevit(View):
    def post(self, request):
        dados = json.loads(request.POST.get('dict_request'))
        existente = TbListaMateriaisRevit.objects.filter(tb_lm_revit_num_fornecedor=dados['NUMERO FORNECEDOR']).first()
        if existente:
            existente.tb_lm_revit_num_cliente = dados['NUMERO CLIENTE']
            existente.tb_lm_revit_rev_cliente = dados['REVISAO CLIENTE']
            existente.tb_lm_revit_num_fornecedor = dados['NUMERO FORNECEDOR']
            existente.tb_lm_revit_rev_fornecedor = dados['REVISAO FORNECEDOR']
        else:
            QsRevit = TbListaMateriaisRevit(tb_lm_revit_num_cliente=dados['NUMERO CLIENTE'],
                                            tb_lm_revit_rev_cliente=dados['REVISAO CLIENTE'],
                                            tb_lm_revit_num_fornecedor=dados['NUMERO FORNECEDOR'],
                                            tb_lm_revit_rev_fornecedor=dados['REVISAO FORNECEDOR'])
            QsRevit.save()
        return JsonResponse({'status': 'success', 'message': 'Cabeçalho salvo com sucesso!'})

    def get(self, request):
        cabecalho_salvos = [celula.tb_lm_revit_num_fornecedor for celula in TbListaMateriaisRevit.objects.all()]
        return JsonResponse({'CABECALHO SALVOS': cabecalho_salvos})

    def delete(self, request):
        body = json.loads(request.body)
        try:
            QsetBusca = TbListaMateriaisRevit.objects.get(tb_lm_revit_num_fornecedor=body['NUMERO FORNECEDOR'])
            QsetBusca.delete()
            return JsonResponse({'status': 'success', 'message': 'Cabeçalho deletado com sucesso!'})
        except:
            return JsonResponse({'status': 'error', 'message': 'Erro ao deletar este cabeçalho!'})


class PesquisaCadastroRevit(View):
    def get(self, request):
        numero_fornecedor = request.GET['NUMERO FORNECEDOR']
        try:
            QsetCabecalho = TbListaMateriaisRevit.objects.get(tb_lm_revit_num_fornecedor=numero_fornecedor)
            revisao_fornecedor = QsetCabecalho.tb_lm_revit_rev_fornecedor
            numero_cliente = QsetCabecalho.tb_lm_revit_num_cliente
            revisao_cliente = QsetCabecalho.tb_lm_revit_rev_cliente
            return JsonResponse({'REVISAO FORNECEDOR': revisao_fornecedor, 'NUMERO CLIENTE': numero_cliente,
                                 'REVISAO CLIENTE': revisao_cliente})
        except:
            revisao_fornecedor = ''
            numero_cliente = ''
            revisao_cliente = ''


class TemplateTipicos(View):

    def get(self, request):
        return FileResponse(open(dir_template_tipicos, 'rb'), content_type='application/xlsx')


class TemplateListaMaterialCapa(View):

    def get(self, request):
        return FileResponse(open(dir_template_capa, 'rb'), content_type='application/xlsx')


class TemplateListaMaterialTemp(View):

    def get(self, request):
        return FileResponse(open(dir_template_tipicos, 'rb'), content_type='application/xlsx')


class TemplateListaCabosAbas(View):

    def get(self, request):
        return FileResponse(open(dir_template_lista_cabos_abas, 'rb'), content_type='application/xlsx')


class TemplatePlanoDeCorteAbas(View):

    def get(self, request):
        return FileResponse(open(dir_template_plano_de_corte, 'rb'), content_type='application/xlsx')


class TemplateListaMaterialTempAbas(View):

    def get(self, request):
        return FileResponse(open(dir_template_tipicos_abas, 'rb'), content_type='application/xlsx')


class TemplateFunc(View):
    """Função retorna arquivo de template para download."""

    def get(self, request):
        path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                           app_name,
                           arq_import_funcao)

        temp_file_xlsx = open(path, 'rb')
        return FileResponse(temp_file_xlsx, content_type='application/xlsx')


class ImportExportFuncao(View):
    # Envia os dados do banco de dados para o template
    def get(self, request):
        task = exporta_lista_funcoes.delay()
        # task = exporta_lista_funcoes(debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})

    # Envia os dados do template para o banco de dados
    def post(self, request):
        arquivo = upload(request.FILES.getlist('arquivo'))
        if ".xlsx" not in arquivo:
            arq_aux, time_aux = 0, 0
            for arq in os.listdir(arquivo):
                if time_aux < os.path.getctime(arquivo + "\\" + arq):
                    arq_aux, time_aux = arq, os.path.getctime(arquivo + "\\" + arq)
            arquivo = arquivo + "\\" + arq
        task = importa_lista_funcoes.delay(arquivo)
        # task =  importa_lista_funcoes(file=arquivo, debug=True)
        save_task_user_id(task)

        return JsonResponse({'task_id': task.id})


class ExcelExportado(View):
    """Função retorna arquivo export_funcs preenchido para download."""

    def get(self, request, task_id):
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            dir_file = str(ObjTaks.result).replace(r'"', '')
            with open(dir_file, 'rb') as excel:
                response = HttpResponse(excel.read(),
                                        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(dir_file)
                return response


class ExportRotasA1Pro(View):

    def get(self, request):
        os_numb = request.COOKIES['OS']
        area = request.COOKIES['Area']
        task = export_rotas_padrao_a1pro.delay(os_numb, area)
        # task = export_rotas_padrao_a1pro(os_numb, area, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DatasFuncSelected(View):

    def get(self, request, id_func):
        ObjFunc = TbFuncaoGeral.objects.get(pk=id_func)
        return JsonResponse({'datas_func': {'nome_func': ObjFunc.tb_fg_nome,
                                            'desc_func': ObjFunc.tb_fg_desc,
                                            'tensao_func': ObjFunc.tb_fg_tensao,
                                            'tipo_func': ObjFunc.tb_fg_tipo,
                                            'tipo_cabo_func': ObjFunc.tb_fg_id_tc.pk}})


class TemplateFuncMotor(View):
    """Função retorna arquivo de template para download."""

    def get(self, request):
        path = 'C:\\A1fer\\htdocs\\a1ferramentas\\templates\\eletrica\\a1pro_status.xlsx'
        temp_file_xlsx = open(path, 'rb')
        return FileResponse(temp_file_xlsx, content_type='application/xlsx')


class LogFuncoes(View):

    def post(self, request):
        funcao = request.POST.get('funcao')
        id_person = TbPerson.objects.get(pk=request.session['user_info']['id_user'])
        ObjFunc = TbFuncaoGeral.objects.get(pk=int(funcao))
        form = JsonResponse({'datas_func': {'nome_func': ObjFunc.tb_fg_nome,
                                            'desc_func': ObjFunc.tb_fg_desc,
                                            'tensao_func': ObjFunc.tb_fg_tensao,
                                            'tipo_func': ObjFunc.tb_fg_tipo,
                                            'tipo_cabo_func': ObjFunc.tb_fg_id_tc.pk}})
        if form:
            data = json.loads(form.content)
            log_funcoes(data=data, id_person=id_person, id_func=ObjFunc)
            return JsonResponse({'message': 'Salvo no banco!'})


class Bobinas(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        isol = {ObjIsol.pk: ObjIsol.tb_isol_material for ObjIsol in TbIsol.objects.all()}
        class_isol = {ObjClassIsol.pk: ObjClassIsol.tb_list_ci_desc.replace('.', ',') for ObjClassIsol in
                      TbListClasseIsol.objects.all()}
        formacao_sin_acess = [{'nome': ObjFormacao.tb_form_desc, 'tipo': 'SINAL/ACESSORIO'} for ObjFormacao in
                              TbFormacao.objects.all()]
        secao = {ObjSec.pk: ObjSec.tb_sec_nc_mm2 for ObjSec in TbSecaoNominalCabos.objects.all()
                 if ObjSec.tb_sec_nc_mm2 <= 240}
        tipos_cabo_func = {ObjTpc.pk: ObjTpc.tb_tc_f_nome for ObjTpc in TbTipoCaboFuncao.objects.all()}
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        fabricantes_geral = {ObjFab.pk: ObjFab.tb_fabg_nome for ObjFab in TbFabricantesGeral.objects.all()}
        bobinas = TbBobinas.objects.all()
        context = {'isol': isol, 'class_isol': class_isol, 'formacao_sin_acess': formacao_sin_acess,
                   'secao': secao,
                   'tipos_cabo': tipos_cabo_func, 'fabricantes': fabricantes_geral, 'os_num': ObjOs.tb_os_p_num,
                   'bobinas': bobinas}
        return render(request, 'eletrica/bobinas.html', context=context)

    def post(self, request):
        file = upload(request.FILES.get('filePlanoDeCorte'))
        num_os = request.COOKIES['OS']
        # task = cadastro_de_bobinas_lote(file, num_os, debug=True)
        task = cadastro_de_bobinas_lote.delay(file, num_os)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class BobinasTemplateExcel(View):
    def get(self, request):
        # Cria arquivo temporário
        temp = create_path()

        # Origem do template Microsoft Excel
        path = 'C:\\A1fer\\htdocs\\a1ferramentas\\templates\\eletrica\\template_bobinas.xlsx'

        # Listas de dados necessários
        list_isol = [ObjIsol.tb_isol_material for ObjIsol in TbIsol.objects.all()]
        list_cl_isol = [ObjClassIsol.tb_list_ci_desc for ObjClassIsol in TbListClasseIsol.objects.all()]
        list_formacao = [ObjFormacao.tb_form_desc for ObjFormacao in TbFormacao.objects.all()]
        list_tipo_formacao = ['SINAL/ACESSORIO', 'ALIMENTAÇÃO']
        list_secao = [ObjSec.tb_sec_nc_mm2 for ObjSec in TbSecaoNominalCabos.objects.all()
                      if ObjSec.tb_sec_nc_mm2 <= 240]
        lists_validation = [list_isol, list_cl_isol, list_formacao, list_tipo_formacao, list_secao]
        cell_names = ['B11', 'C11', 'D11', 'E11', 'F11']
        sheet_names = ['Isolação', 'Cl. isolação', 'Formação', 'Tipo Formação', 'Seção']

        # Carrega o arquivo Excel existente
        workbook = load_workbook(path)

        # Seleciona a planilha "BOBINAS"
        worksheet_codes = workbook["BOBINAS"]

        # Adiciona as listas em objetos DataValidation
        for lista, cell_name, sheet_name in zip(lists_validation, cell_names, sheet_names):
            try:
                # Cria um dataframe com os dados a serem sobrescritos na planilha "Família"
                data = {sheet_name: lista}
                df = pd.DataFrame(data)

                # Sobrescreve a tabela "family_name" na planilha "Família"
                worksheet = workbook[sheet_name]
                worksheet.delete_rows(1, worksheet.max_row)
                for row in dataframe_to_rows(df, index=False, header=True):
                    worksheet.append(row)

                # Cria um objeto DataValidation com a lista de opções
                validation = DataValidation(type="list", formula1=f"='{sheet_name}'!$A$1:$A${len(lista) + 1}")

                # Adiciona a validação de dados na planilha "Códigos"
                worksheet_codes.add_data_validation(validation)

                # Associa a validação de dados à célula desejada
                validation.add(cell_name)

            except Exception as e:
                print(f"Erro ao adicionar validação de dados na planilha {sheet_name}: {e}")

        # Salva o arquivo Excel
        workbook.save(f'{temp}\\template_bobinas.xlsx')
        file = open(os.path.normpath(f'{temp}\\template_bobinas.xlsx'), 'rb')
        return FileResponse(file, content_type='application/xlsx')


class FabricantesGeral(View):

    def get(self, request):
        return JsonResponse({'fabricantes': {ObjFabGeral.pk: ObjFabGeral.tb_fabg_nome for ObjFabGeral in
                                             TbFabricantesGeral.objects.all()}})

    def post(self, request):
        return JsonResponse({'response': register_or_update_fab_geral(loads(request.POST.get('datas_fab_geral')))})


class FabricantesOs(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        return JsonResponse({'fabricantes_os': {ObjFabOs.pk: ObjFabOs.tb_fab_os_id_fabg.tb_fabg_nome for ObjFabOs in
                                                TbFabricantesOs.objects.filter(tb_fab_os_id_os=ObjOs)}})


class RegisterOrDeleteFabOs(View):

    def get(self, request, id_fab_geral):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjFabGeral = TbFabricantesGeral.objects.get(pk=id_fab_geral)
        search_fab_os = TbFabricantesOs.objects.filter(tb_fab_os_id_fabg=ObjFabGeral, tb_fab_os_id_os=ObjOs)
        if search_fab_os:
            msg_return = f'{ObjFabGeral.tb_fabg_nome} ja existente na Os: {ObjOs.tb_os_p_num}'
            error = True
        else:
            ObjFabOs = TbFabricantesOs(tb_fab_os_id_fabg=ObjFabGeral, tb_fab_os_id_os=ObjOs)
            ObjFabOs.save()
            error = False
            msg_return = f'{ObjFabGeral.tb_fabg_nome} amarrado a Os: {ObjOs.tb_os_p_num}'
        return JsonResponse({'return': {'msg_return': msg_return, 'error': error}})

    def delete(self, request, id_fab_geral):
        ObjFabOs = TbFabricantesOs.objects.get(pk=id_fab_geral)
        nome = ObjFabOs.tb_fab_os_id_fabg.tb_fabg_nome
        ObjFabOs.delete()
        return JsonResponse({'return': f'{nome} removido da Os: {ObjFabOs.tb_fab_os_id_os.tb_os_p_num}'})


class DatasFabricantesGeral(View):

    def get(self, request, id_fab_geral):
        ObjFabGeral = TbFabricantesGeral.objects.get(pk=id_fab_geral)
        return JsonResponse({'datas': {'nome': ObjFabGeral.tb_fabg_nome,
                                       'desc': ObjFabGeral.tb_fabg_desc}})

    def delete(self, request, id_fab_geral):
        ObjFabGeral = TbFabricantesGeral.objects.get(pk=id_fab_geral)
        nome = ObjFabGeral.tb_fabg_nome
        ObjFabGeral.delete()
        return JsonResponse({'return': f'{nome} removido com sucesso!!'})


class TipoCaboFolga(View):

    def post(self, request):
        datas_front = loads(request.POST.get('datas_tc_folga'))
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjTpc = TbTipoCaboFuncao.objects.get(pk=datas_front['tipo_cabo'])
        msg_return = register_or_update_tc_folga(ObjOs, ObjTpc, float(datas_front['folga']))
        return JsonResponse({'return': msg_return})


class DatasTipoCaboFolga(View):

    def get(self, request, id_tipo_cabo):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjTpc = TbTipoCaboFuncao.objects.get(pk=id_tipo_cabo)
        search_folga_tpc = TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=ObjTpc, tb_tc_f_id_os=ObjOs)
        folga = ''
        if search_folga_tpc:
            folga = search_folga_tpc[first_element_queryset].tb_tc_f_folga
        return JsonResponse({'folga': folga})


class RegisterOrUpdateBobinas(View):

    def post(self, request):
        datas_bobinas = loads(request.POST.get('datas_bobinas'))
        msg_return = register_or_update_bobinas(datas_bobinas)
        return JsonResponse({'return': msg_return})


class DatasBobinaSelected(View):

    def get(self, request, id_bobina):
        try:
            ObjBobina = TbBobinas.objects.get(pk=id_bobina)
            dict_return = {'isol': ObjBobina.tb_bobinas_id_isol.pk,
                           'class_isol': ObjBobina.tb_bobinas_id_class_isol.pk,
                           'formacao': ObjBobina.tb_bobinas_formacao,
                           'secao': ObjBobina.tb_bobinas_id_sec.pk,
                           'cod_a1': ObjBobina.tb_bobinas_coda1,
                           'tipo_formacao': ObjBobina.tb_bobinas_tipo_formacao,
                           'fabricante': ObjBobina.tb_bobinas_id_fabg.pk,
                           'comprimento': ObjBobina.tb_bobinas_comprimento}
        except:
            dict_return = {'isol': '0',
                           'class_isol': '0',
                           'formacao': '0',
                           'secao': '0',
                           'cod_a1': '',
                           'tipo_formacao': '0',
                           'fabricante': '0',
                           'comprimento': ''}
        return JsonResponse(dict_return)

    def delete(self, request, id_bobina):
        ...
        # ObjBobina = TbBobinas.objects.get(pk=id_bobina)
        # ObjBobina.delete()
        # return JsonResponse({'return': 'Bobina removida com sucesso!!'})


class ConvertTemplates(View):

    def post(self, request):
        import logging
        logger = logging.getLogger('django')
        try:
            file = upload(request.FILES.get('FileTemplateConvert'))
            os_numb = request.POST.get('Os_do_front') or request.data.get('Os_do_front')
            temp_c = ''

            direc_to_create = r'C:\A1Fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA INTERLIGACAO OS'
            if not os.path.exists(direc_to_create):
                os.makedirs(direc_to_create, exist_ok=True)
            logger.info(f"ConvertTemplates: diretório garantido: {direc_to_create}")

            # task = import_cargas_eletrica(file, request.COOKIES['OS'], debug=True)
            task = import_cargas_eletrica.delay(file, request.COOKIES.get('OS', os_numb), debug=False)
            save_task_user_id(task)
            logger.info(f"ConvertTemplates: task celery disparada com id {task.id}")
            return JsonResponse({'task_id': task.id})
        except Exception as e:
            logger.error(f"ConvertTemplates: erro ao processar upload ou iniciar task: {str(e)}", exc_info=True)
            return JsonResponse({'error': f'Erro ao processar template: {str(e)}'}, status=500)

    def get(self, request, task_id):
        dir_file = loads(TaskResult.objects.get(task_id=task_id).result)
        if dir_file is None:
            return JsonResponse({'error': 'Arquivo não encontrado ou resultado inválido.'}, status=404)
        dir_file = dir_file.replace(r'"', '')
        return FileResponse(open(dir_file, 'rb'), content_type='application/zip')


class GerarTipicosDoc(View):
    @verify_user(tool='A1Pro')
    def get(self, request):

        # eletrica.add_a1_pro.initialize_autocad()
        nums_rev = [i for i in range(0, 9 + 1)]
        tipos_doc = [ObjTipoDoc.tb_td_dt_nome for ObjTipoDoc in TbTipoDocDetalhesTipicos.objects.all()]
        status = {ObjStatus.pk: ObjStatus.tb_stt_desc for ObjStatus in TbStatus.objects.all()}
        finalidades = {ObjFinalidade.pk: ObjFinalidade.tb_fdd_desc for ObjFinalidade in TbFinalidade.objects.all()}
        return render(request, 'eletrica/GerarTipicosDoc.html', context={'nums_rev': nums_rev, 'tipos_doc': tipos_doc,
                                                                         'all_status': status,
                                                                         'all_finalidades': finalidades})


class VerifyInicialPersonValid(View):

    def get(self, request):
        iniciais = request.GET.get('inicial')
        id_person = verifica_iniciais_person(iniciais)
        return JsonResponse({'id_person': id_person})


class DadosDocGerarTipicos(View):

    def post(self, request):
        dados_doc = loads(request.POST.get('dados_doc'))
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        return_register = update_or_register_doc_gerar_tipicos(dados_doc, ObjOs)
        return JsonResponse({'return': return_register})

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        return JsonResponse({'all_docs': [{'id': ObjDadosDoc.pk, 'num_doc': ObjDadosDoc.tb_doc_dt_num_doc,
                                           'tipo': ObjDadosDoc.tb_doc_dt_id_tipo_doc.tb_td_dt_nome} for ObjDadosDoc in
                                          TbDocumentosDetalhesTipicos.objects.filter(tb_doc_dt_id_os=ObjOs)]})


class DadosDocGerarTipicosWithId(View):

    def get(self, request, id_doc):
        ObjDoc = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
        return JsonResponse({'dados_doc': create_dict_dados_doc_front(ObjDoc)})

    def delete(self, request, id_doc):
        ObjDoc = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
        num_doc = ObjDoc.tb_doc_dt_num_doc
        ObjDoc.delete()
        return JsonResponse({'return': f'{num_doc} removido com sucesso!!'})


class DownloadTemplateConvert(View):

    def get(self, request):
        return FileResponse(open(dir_template_converte_a1pro, 'rb'), content_type='application/zip')


class DwgsInDoc(View):

    def post(self, request):
        dir_dwg = upload(request.FILES.getlist('filesDWG'))
        list_id = json.loads(request.POST.get('listID'))
        id_doc = request.POST.get('id_doc')
        save_method = request.POST.get('save_method')
        list_file_dwg = []
        path_win = pathlib.Path(dir_dwg)

        if '.dwg' not in dir_dwg:
            for file in path_win.iterdir():
                if os.path.basename(file) in list_id:
                    if file.is_file():
                        list_file_dwg.append(str(file))
        else:
            list_file_dwg.append(dir_dwg)
        list_order_files = sorted(list_file_dwg)
        # task = insert_datas_doc_in_dwgs.delay(list_order_files, id_doc, save_method)
        task = insert_datas_doc_in_dwgs(list_order_files, id_doc, save_method, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DownloadFilesDwg(View):
    def get(self, request, id_task):
        import logging
        logger = logging.getLogger('django')
        try:
            task_result = TaskResult.objects.get(task_id=id_task)
            result = task_result.result
            logger.info(f"DownloadFilesDwg: task_id={id_task}, result={result}")

            if not result:
                logger.error("DownloadFilesDwg: result está vazio ou None.")
                return JsonResponse({'error': 'Arquivo não encontrado ou resultado inválido.'}, status=404)

            dir_file = loads(result)
            logger.info(f"DownloadFilesDwg: loads(result)={dir_file}")

            if not dir_file or not isinstance(dir_file, str):
                logger.error("DownloadFilesDwg: dir_file é None ou não é string.")
                return JsonResponse({'error': 'Arquivo não encontrado ou resultado inválido.'}, status=404)

            dir_file = dir_file.replace(r'\"', '')
            return FileResponse(open(dir_file, 'rb'), content_type='application/zip')
        except Exception as e:
            logger.error(f"DownloadFilesDwg: erro ao processar download: {str(e)}", exc_info=True)
            return JsonResponse({'error': f'Erro ao processar download: {str(e)}'}, status=500)


class GerenciarTipicos(View):

    @verify_user(tool='GerenciarTipicos')
    def get(self, request):
        context = {'Blocos': {}, 'BandEletr': list(), 'Templates': {}, 'TALAS': {}, 'CHUMBADORES': {},
                   'GRUPOS_TEMPLATES': {}, 'GRUPOS_TEMPLATES_TALAS': {}, 'BAND_ELET': {}, 'CHUMBS_UNIQ': {},
                   'AlimentacaoEquipamentos': {}, 'FixacaoForca': {}, 'SuporteForca': {}, 'DerivacaoForca': {},
                   'AcessorioForca': {}, 'FixleitoForca': {}, 'GRUPOS_TEMPLATES_BAND_ELET': {}}
        for ObjBlock in TbBlocksTipicosInsercao.objects.all():
            context['Blocos'][ObjBlock.tb_blocks_in_bloco] = {}
            context['Blocos'][ObjBlock.tb_blocks_in_bloco]['id'] = ObjBlock.pk
            context['Blocos'][ObjBlock.tb_blocks_in_bloco]['name_file'] = os.path.basename(ObjBlock.tb_blocks_in_file)
            context['Blocos'][ObjBlock.tb_blocks_in_bloco][
                'alt'] = ObjBlock.tb_blocks_in_altura if ObjBlock.tb_blocks_in_altura else ""
            context['Blocos'][ObjBlock.tb_blocks_in_bloco][
                'larg'] = ObjBlock.tb_blocks_in_largura if ObjBlock.tb_blocks_in_largura else ""
        list_aux = list()
        for ObjBandEletr in TbBlocksTipicosBandElet.objects.all():
            list_aux = context['BandEletr']
            list_aux.append(
                (ObjBandEletr.tb_block_tip_be_id, ObjBandEletr.tb_block_tip_be_name, ObjBandEletr.tb_block_tip_be_name))
            context['BandEletr'] = list_aux
        for ObjTemplate in TbGtTemplates.objects.all():
            context['Templates'][ObjTemplate.pk] = ObjTemplate.tb_gt_tem_tipico
        for ObjTalaChumbs in TbGtFilesTalasChumb.objects.all():
            context[ObjTalaChumbs.tb_gt_ftc_tipo][ObjTalaChumbs.pk] = ospath.basename(ObjTalaChumbs.tb_gt_ftc_dir_dwg)
        for ObjGp in TbGerenciarTipicosGrupos.objects.filter(~Q(tb_gt_gp_tipo_grupo='TALAS')):
            context['GRUPOS_TEMPLATES'][
                ObjGp.pk] = ObjGp.tb_gt_gp_nome + f' - (Tipo: {"MULTIPLICADOR" if ObjGp.tb_gt_gp_tipo_grupo == "NORMAL" else ObjGp.tb_gt_gp_tipo_grupo})'
        for ObjGp in TbGerenciarTipicosGrupos.objects.filter(tb_gt_gp_tipo_grupo='TALAS'):
            context['GRUPOS_TEMPLATES_TALAS'][
                ObjGp.pk] = ObjGp.tb_gt_gp_nome + f' - (Tipo: {ObjGp.tb_gt_gp_tipo_grupo})'
        for ObjGp in TbGerenciarTipicosGpsBandejas.objects.all():
            context['GRUPOS_TEMPLATES_BAND_ELET'][ObjGp.pk] = ObjGp.tb_gt_gp_band_nome

        #########ALIMENTAÇÃO DE CARGAS #####################
        for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='MOTOR'):
            nome_completo = ObjGp.tb_gfsf_nome
            codigo = nome_completo.split(" --- ")[0]
            context['AlimentacaoEquipamentos'][ObjGp.pk] = codigo
        try:
            for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='SUPORTE'):
                nome_completo = ObjGp.tb_gfsf_nome
                codigo = nome_completo.split(" --- ")[0]
                context['SuporteForca'][ObjGp.pk] = codigo
        except Exception as e:
            print()
        for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='FIXACAO'):
            nome_completo = ObjGp.tb_gfsf_nome
            codigo = nome_completo.split(" --- ")[0]
            context['FixacaoForca'][ObjGp.pk] = codigo
        for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='DERIVACAO'):
            nome_completo = ObjGp.tb_gfsf_nome
            codigo = nome_completo.split(" --- ")[0]
            context['DerivacaoForca'][ObjGp.pk] = codigo
        for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='ACESSORIO'):
            nome_completo = ObjGp.tb_gfsf_nome
            codigo = nome_completo.split(" --- ")[0]
            context['AcessorioForca'][ObjGp.pk] = codigo
        for ObjGp in TbGtFilesForca.objects.filter(tb_gfsf_tipo='FIX LEITO'):
            nome_completo = ObjGp.tb_gfsf_nome
            codigo = nome_completo.split(" --- ")[0]
            context['FixleitoForca'][ObjGp.pk] = codigo
            #####################################################
        objs_chumbs = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo__in=['CHUMBADORES'])
        if objs_chumbs.exists():
            name_chumbs = list(set([str(ospath.basename(i.tb_gt_ftc_dir_dwg)).split('_')[0] for i in objs_chumbs]))
        else:
            name_chumbs = list()
        for index, name_chumb in enumerate(name_chumbs):
            context['CHUMBS_UNIQ'][index] = name_chumb
        return render(request, 'eletrica/GerenciarTipicos.html', context)

    def post(self, request):

        try:
            key = request.POST.get('key')
            file = upload(request.FILES.get(key))
            bloco = return_block_file(key)
            # task = register_file_block_insert.delay(file, bloco)
            # task = register_file_block_insert(file, bloco, debug=True)

            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Register file block insert.",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg',
                                             type='HEAVY')

            task = register_file_block_insert.apply_async(args=[file, bloco],
                                                          task_id=new_task_id,
                                                          countdown=1,
                                                          queue='files_using_dwg')
            save_task_user_id(task)
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class GerenciarTipicosBandEletro(View):
    @verify_user(tool='GerenciarTipicos')
    def get(self, request):
        id_bloco = request.GET.get('id_bloco')
        obj_band = TbBlocksTipicosBandElet.objects.get(pk=id_bloco)

        context = {'nome_tipico': obj_band.tb_block_tip_be_name, 'altura_bandeja': obj_band.tb_block_tip_be_hight,
                   'largura_bandeja': obj_band.tb_block_tip_be_width,
                   'tipo_bandeja_eletrocalha': obj_band.tb_block_tip_be_type,
                   'pos_x_ini': obj_band.tb_block_tip_be_x_ini_blk, 'pos_y_ini': obj_band.tb_block_tip_be_y_ini_blk,
                   'pos_x_insert': obj_band.tb_block_tip_be_first_blk_x,
                   'pos_y_insert': obj_band.tb_block_tip_be_first_blk_y,
                   'primeiro_bloco': obj_band.tb_block_tip_be_first_blk}

        return JsonResponse(context)

    def post(self, request):

        try:
            file = upload(request.FILES.get('file'))
            dict_to_send = dict(request.POST)
            for key in dict_to_send:
                dict_to_send[key] = dict_to_send[key][first_element_list]
            # task = register_file_block_insert_band_elet(file, dict_to_send, debug=True)
            # task = register_file_block_insert_band_elet.delay(file, dict_to_send)

            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="?",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg',
                                             type='HEAVY')

            task = register_file_block_insert_band_elet.apply_async(args=[file, dict_to_send],
                                                                    task_id=new_task_id,
                                                                    countdown=1,
                                                                    queue='files_using_dwg')

            save_task_user_id(task)
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)

class ShowDwgInScreen(View):

    def get(self, request, id_block):
        ObjBlock = TbBlocksTipicosInsercao.objects.get(pk=id_block)
        try:
            file = open(ObjBlock.tb_blocks_in_img, 'rb')
            str_dwg = base64.b64encode(file.read())
            return JsonResponse({'dwg': str_dwg.decode()})
        except:
            return JsonResponse({'dwg': empty_img})

    def delete(self, request, id_block):
        ObjBlock = TbBlocksTipicosInsercao.objects.get(pk=id_block)
        block = ObjBlock.tb_blocks_in_bloco
        ObjBlock.delete()
        return JsonResponse({'return': f'Bloco {block} removido!!'})


class ShowDwgInScreenBandElet(View):

    def get(self, request, id_block):
        ObjBlock = TbBlocksTipicosBandElet.objects.get(pk=id_block)
        try:
            file = open(ObjBlock.tb_block_tip_be_path_img, 'rb')
            str_dwg = base64.b64encode(file.read())
            return JsonResponse({'dwg': str_dwg.decode()})
        except:
            return JsonResponse({'dwg': empty_img})


class DeleteBandElet(View):

    def get(self, request):
        datas_front = loads(request.GET.get('datas_front'))
        queryset_delete = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_id__in=datas_front['idsBandEleDelete'])
        names_band_ele_del = [ObjBandEle.tb_block_tip_be_name for ObjBandEle in queryset_delete]
        queryset_delete.delete()
        return JsonResponse({'return': f"Removidos: {', '.join(names_band_ele_del)}"})


class ControleTipicos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/ControleTipicos.html',
                      context={'os': request.COOKIES['OS'], 'all_os': TbOsProjeto.objects.all()})


class ControleTipicosTables(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        dict_table, dict_mat_desc = controle_tipicos_materiais_os(ObjOs)
        return JsonResponse({'tables': dict_table, 'mat_disc': dict_mat_desc})


class AllAreasControleTipicos(View):

    def get(self, request):
        return JsonResponse(
            {'areas': {ObjAreas.pk: ObjAreas.tb_gt_areas_nome for ObjAreas in TbGerenciarTipicosAreas.objects.all()}})


class DatasAreasSelected(View):
    def get(self, request, id_area):
        ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=id_area)
        return JsonResponse({'area': {'nome': ObjAreas.tb_gt_areas_nome, 'desc': ObjAreas.tb_gt_areas_desc}})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        if not datas_front['id']:
            ObjAreas = TbGerenciarTipicosAreas(tb_gt_areas_nome=datas_front['nome'])
            action = 'criada'
        else:
            ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=datas_front['id'])
            ObjAreas.tb_gt_areas_nome = datas_front['nome']
            action = 'atualizada'
        ObjAreas.tb_gt_areas_desc = datas_front['desc']
        ObjAreas.save()
        return JsonResponse({'return': f'Área {action} com sucesso!!'})

    def delete(self, request, id_area):
        ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=id_area)
        name_area_del = ObjAreas.tb_gt_areas_nome
        ObjAreas.delete()
        return JsonResponse({'return': f'Área {name_area_del} removida!!'})


class AllDatasGrupos(View):

    def get(self, request):
        return JsonResponse({'return': {
            'grupos': [{'id': ObjGrupos.pk, 'nome': ObjGrupos.tb_gt_gp_nome} for ObjGrupos in
                       TbGerenciarTipicosGrupos.objects.all()]}})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))['values']
        if datas_front['selected']:
            ObjGrupo = TbGerenciarTipicosGrupos.objects.get(pk=datas_front['selected'])
            ObjGrupo.tb_gt_gp_nome = datas_front['nome']
            ObjGrupo.tb_gt_gp_tipo_grupo = datas_front['tipo_gp']
            action = 'atualizado'
        else:
            ObjGrupo = TbGerenciarTipicosGrupos(tb_gt_gp_nome=datas_front['nome'],
                                                tb_gt_gp_tipo_grupo=datas_front['tipo_gp'])
            action = 'criado'
        ObjGrupo.save()
        return JsonResponse({'return': f'Grupo {action} com sucesso!!'})


class DatasGrupos(View):

    def get(self, request, id_grupo):
        ObjGrupo = TbGerenciarTipicosGrupos.objects.get(pk=id_grupo)
        return JsonResponse({'nome_gp': ObjGrupo.tb_gt_gp_nome, 'tipo_gp': ObjGrupo.tb_gt_gp_tipo_grupo})

    def delete(self, request, id_grupo):
        ObjGrupo = TbGerenciarTipicosGrupos.objects.get(pk=id_grupo)
        name = ObjGrupo.tb_gt_gp_nome
        ObjGrupo.delete()
        return JsonResponse({'return': f'Grupo {name} removido!!'})


class AllDatasMateriaisGt(View):

    def get(self, request):
        dict_infos = [{'id': ObjMat.pk, 'nome': ObjMat.tb_gt_mat_nome} for ObjMat in
                      TbGerenciarTipicosMateriais.objects.all()]
        return JsonResponse({'all_datas': dict_infos})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))['values']
        if datas_front['selected']:
            ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=datas_front['selected'])
            ObjMat.tb_gt_mat_nome = datas_front['nome']
            ObjMat.tb_gt_mat_desc = datas_front['desc']
            action = 'atualizado'
        else:
            ObjMat = TbGerenciarTipicosMateriais(tb_gt_mat_nome=datas_front['nome'], tb_gt_mat_desc=datas_front['desc'])
            action = 'criado'
        ObjMat.save()
        return JsonResponse({'return': f'Material {action} com sucesso!!'})


class DatasMatGT(View):

    def get(self, request, id_mat):
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=id_mat)
        dict_return = {'nome': ObjMat.tb_gt_mat_nome, 'desc': ObjMat.tb_gt_mat_desc}
        return JsonResponse({'return': dict_return})

    def delete(self, request, id_mat):
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=id_mat)
        name = ObjMat.tb_gt_mat_nome
        ObjMat.delete()
        return JsonResponse({'return': f'Material {name} removido com sucesso!!'})


class AllDatasMateriaisCodGt(View):

    def get(self, request):
        areas = {ObjAreas.pk: ObjAreas.tb_gt_areas_nome for ObjAreas in TbGerenciarTipicosAreas.objects.all()}
        mats = [{'id': ObjMat.pk, 'nome': ObjMat.tb_gt_mat_nome} for ObjMat in
                TbGerenciarTipicosMateriais.objects.all()]
        return JsonResponse({'return': {'areas': areas, 'mats': mats}})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))['values']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=datas_front['areas'])
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=datas_front['mat'])
        search_if_exists = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOs,
                                                                      tb_gt_mt_cd_id_area=ObjAreas,
                                                                      tb_gt_mt_cd_id_mat=ObjMat)
        if search_if_exists:
            ObjMaterialCode = search_if_exists[first_element_queryset]
            ObjMaterialCode.tb_gt_mt_cd_id_area = ObjAreas
            ObjMaterialCode.tb_gt_mt_cd_id_mat = ObjMat
            ObjMaterialCode.tb_gt_mt_cd_cod_mat = datas_front['code']
            action = 'atualizado'
        else:
            ObjMaterialCode = TbGerenciarTipicosMatsCodes(tb_gt_mt_cd_id_os=ObjOs, tb_gt_mt_cd_id_area=ObjAreas,
                                                          tb_gt_mt_cd_id_mat=ObjMat,
                                                          tb_gt_mt_cd_cod_mat=datas_front['code'], )
            action = 'criado'
        ObjMaterialCode.save()
        return JsonResponse({'return': f'Código Material {action} com sucesso!!'})


class ReturnDatasMateriaiCodeExists(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=request.GET.get('id_area'))
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=request.GET.get('id_mat'))
        search_if_exists = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_mat=ObjMat,
                                                                      tb_gt_mt_cd_id_area=ObjAreas,
                                                                      tb_gt_mt_cd_id_os=ObjOs)
        if search_if_exists:
            ObjMaterialCode = search_if_exists[first_element_queryset]
            dict_return = {'code': ObjMaterialCode.tb_gt_mt_cd_cod_mat}
        else:
            dict_return = {'code': None}
        return JsonResponse({'datas_material': dict_return})


class DeleteMaterialCod(View):

    def get(self, request):
        datas_front = loads(request.GET.get('datas_front'))
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjAreas = TbGerenciarTipicosAreas.objects.get(pk=datas_front['id_area'])
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=datas_front['id_mat'])
        search_obj_material = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_mat=ObjMat,
                                                                         tb_gt_mt_cd_id_area=ObjAreas,
                                                                         tb_gt_mt_cd_id_os=ObjOs)
        if search_obj_material:
            ObjMaterialCode = search_obj_material[first_element_queryset]
            ObjMaterialCode.delete()
            error = False
            msg_return = 'Código material removido com sucesso!!'
        else:
            error = True
            msg_return = 'Não foi encontrado nenhum Código Material para remover!!'
        return JsonResponse({'error': error, 'msg_return': msg_return})


class VerifyMaterialCodeArea(View):

    def get(self, request):
        code = loads(request.GET.get('datas_front'))['code']
        code_ok = verify_material_code_controle_tipicos(code, desc=True)
        matcode = '-'
        if code_ok:
            matcode = code_ok
            code_ok = True
        return JsonResponse({'matcode': matcode, 'ok': code_ok})


class ControleTipicosForcaControle(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/ControleTipicosForcaControle.html')

    def post(self, request):
        dict_request = json.loads(request.POST.get('new_item'))
        message = register_new_item_tip_force_control(dict_request)
        return JsonResponse({'message': message})


class ControleTipicosDerivacao(View):
    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_request'))
        QsetOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
        try:
            # adaptacao_rev_lista_cabos(dict_request['OSA1PRO'])
            ...
        except:
            return JsonResponse({'status': 'error', 'message': 'Favor consolidar lista de cabos de todas as áreas!'})
        os_id = QsetOs.pk
        BuscaDerivacao = TbTipicoForcaTipoDerivacao.objects.filter(tb_tftd_id_os=os_id).first()
        if BuscaDerivacao:
            BuscaDerivacao.tb_tftd_posicao = dict_request['TIPO DERIVACAO']
            BuscaDerivacao.save()
            return JsonResponse({'status': 'success', 'message': 'Tipo de derivação alterada com sucesso!'})
        else:
            add_derivacao = TbTipicoForcaTipoDerivacao(tb_tftd_id_os=QsetOs,
                                                       tb_tftd_posicao=dict_request['TIPO DERIVACAO'])
            add_derivacao.save()
            return JsonResponse({'status': 'success', 'message': 'Tipo de derivação salva com sucesso!'})

    def get(self, request):
        os = request.GET['OSA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
        posicao = TbTipicoForcaTipoDerivacao.objects.get(tb_tftd_id_os=os_id).tb_tftd_posicao
        return JsonResponse({'posicao': posicao})


class NextLevelControleTipicosForca(View):
    def get(self, request):
        try:
            dict_request = json.loads(request.GET.get('next_level'))
            response = return_list_options_fill_front(dict_request)
            return JsonResponse({'message': response})
        except Exception as e:
            return JsonResponse({'message': {'error': f"Falha ao buscar itens. Erro: {str(e)}"}})


class OpcoesIniciaisConfigsAcessorios(View):
    def get(self, request):
        OSA1Pro = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']

        dicionario = funcao_exibe_diametros_e_acessorios(OSA1Pro, area)
        return JsonResponse(dicionario)

    def post(self, request):
        dict_request = json.loads(request.POST.get('cadastro_diametros'))
        IdOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OS']).pk
        area = dict_request['AREA']
        IdAcessorios = TbAcessorios.objects.get(tb_acess_nome=dict_request['ACESSORIO']).pk
        IdAcessoriosOs = TbAcessoriosOs.objects.get(tb_acess_os_id_os_p=IdOs, tb_acess_os_id_acess=IdAcessorios)
        IdDiamEletroduto = TbTipicosForcaDiameterEletroduct.objects.get(
            tb_diameter_tip_desc=dict_request['DIAMETRO ELETRODUTO'])
        IdDiamCaixa = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_desc=dict_request['DIAMETRO CAIXA'])
        condicao = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio=IdAcessoriosOs).first()
        if condicao:
            condicao.tb_acessdiams_tip_tipoacessorio = IdAcessoriosOs
            condicao.tb_acessdiams_tip_eletr = IdDiamEletroduto
            condicao.tb_acessdiams_tip_furacao = IdDiamCaixa
            condicao.save()
            lista_acessorios_cadastrados = funcao_exibe_cadastrados(dict_request['OS'])
            return JsonResponse({'STATUS': 'success', 'MENSAGEM': 'Diâmetros de acessório alterados com sucesso!',
                                 'ACESSORIOS_CADASTRADOS': lista_acessorios_cadastrados})
        else:
            QuerySetDiamsAcess = TbTipicosForcaAcessdiams(tb_acessdiams_tip_tipoacessorio=IdAcessoriosOs,
                                                          tb_acessdiams_tip_eletr=IdDiamEletroduto,
                                                          tb_acessdiams_tip_furacao=IdDiamCaixa)
            QuerySetDiamsAcess.save()
            lista_acessorios_cadastrados = funcao_exibe_cadastrados(dict_request['OS'])
            return JsonResponse({'STATUS': 'success', 'MENSAGEM': 'Diâmetros de acessório incluídos com sucesso!',
                                 'ACESSORIOS_CADASTRADOS': lista_acessorios_cadastrados})


class PesquisaAcessorio(View):
    def get(self, request):
        OSA1Pro = request.GET['OSA1PRO']
        tipo_acessorio = request.GET['TIPO ACESSORIO']
        id_os = TbOsProjeto.objects.get(tb_os_p_num=OSA1Pro).pk
        id_acessorio = TbAcessorios.objects.get(tb_acess_nome=tipo_acessorio).pk
        id_acessorio_os = TbAcessoriosOs.objects.get(tb_acess_os_id_os_p=id_os, tb_acess_os_id_acess=id_acessorio)
        try:
            diam_eletroduto = TbTipicosForcaAcessdiams.objects.get(
                tb_acessdiams_tip_tipoacessorio=id_acessorio_os).tb_acessdiams_tip_eletr.tb_diameter_tip_desc
            diam_caixa = TbTipicosForcaAcessdiams.objects.get(
                tb_acessdiams_tip_tipoacessorio=id_acessorio_os).tb_acessdiams_tip_furacao.tb_diameter_tip_desc
        except:
            diam_eletroduto = '---'
            diam_caixa = '---'
        try:
            respostaPesquisa = funcao_pesquisa_infos_acessorios(OSA1Pro, tipo_acessorio)
        except:
            respostaPesquisa = {'DESCRICAO': 'NÃO ENCONTRADO!\nFAVOR CADASTRAR CABOS.', "FORMACAO": '---',
                                'SECAO': '---', 'ISOLACAO': '---', 'CLASSE ISOLACAO': '---', }
        respostaPesquisa['DIAMETRO ELETRODUTO'] = diam_eletroduto
        respostaPesquisa['DIAMETRO CAIXA'] = diam_caixa
        return JsonResponse(respostaPesquisa)


class CadastrarTipicosForca(View):

    def post(self, request):
        # import eletrica.tipicos_forca
        dict_request = json.loads(request.POST.get('new_item'))
        osnum = request.POST.get('OSA1PRO')
        # message = eletrica.tipicos_forca.cadastrar_tipicos(dict_request)
        if dict_request['tipo_tip'] == 'equipamento':
            message = cadastrar_tipicos(dict_request, osnum)
        if dict_request['tipo_tip'] == 'acessorios':
            message = cadastrar_tipicos_acessorios(dict_request)
        if dict_request['tipo_tip'] == 'suportes':
            message = cadastrar_tipicos_suportes(dict_request)
        # message = register_new_item_tip_force_control(dict_request)
        # analise = {message['status']: message['desc_status'], 'tipicos': message['tipicos']}
        analise = {'message': {message['status']: message['desc_status'], 'tipicos': message['tipicos'],
                               'tipicos_acessorios': message['tipicos_acessorios'],
                               'lista_equipamentos_acessorios': message['lista_equipamentos_acessorios']},
                   'mensagem_erros': message['mensagem_erros'],
                   'lista_equipamentos': message['lista_equipamentos']
                   }

        return JsonResponse(analise)

    def get(self, request):

        # list_request = json.loads(request.GET.get('new_item'))
        OSA1Pro = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        TipoDetalheTipicos = request.GET['TIPOTIPICO']
        DetalheTipico = request.GET['TIPICO']
        caractere_area = DetalheTipico[1]
        caractere_tipo_instalacao = DetalheTipico[3]
        caractere_posicao_ligacao = DetalheTipico[4]
        caractere_tipo_rosca = DetalheTipico[5]
        caractere_dia_cabo = DetalheTipico[6]
        caractere_componente_eletroduto = DetalheTipico[7]
        caractere_rosca_caixa = DetalheTipico[8]
        caractere_carcaca = DetalheTipico[9]
        caractere_rosca = DetalheTipico[10]
        caractere_qte_cabo = DetalheTipico[11]

        try:
            desc_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=caractere_area).tb_area_tip_desc
            desc_tipo_instalacao = (TbTipicosForcaAcessorios.objects.filter(
                tb_acess_tip_identify=caractere_tipo_instalacao).first()).tb_acess_tip_desc
            desc_posicao_ligacao = (TbTipicosForcaAlim.objects.filter(
                tb_alim_tip_identify=caractere_posicao_ligacao).first()).tb_alim_tip_desc
            desc_tipo_rosca = (TbTipicosForcaRoscaEletroduto.objects.filter(
                tb_rosca_elet_tip_identify=caractere_tipo_rosca).first()).tb_rosca_elet_tip_desc
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=caractere_tipo_instalacao,
                                                        tb_acess_tip_desc=desc_tipo_instalacao,
                                                        tb_acess_tip_motora=1).pk

            desc_componente_eletroduto = (TbTipicosForcaMateriatAcessorio.objects.filter(
                tb_mat_acess_tip_identify=caractere_componente_eletroduto,
                tb_mat_acess_tip_dependency=rule,
            ).first()).tb_mat_acess_tip_desc

            desc_rosca_caixa = (TbTipicosForcaTipoRosca.objects.filter(
                tb_tipo_rosca_tip_identify=caractere_rosca_caixa).first()).tb_tipo_rosca_tip_desc
        except Exception as e:
            print(e)

        id_os = TbOsProjeto.objects.get(tb_os_p_num=OSA1Pro)
        if TipoDetalheTipicos == 'equipamento':
            if caractere_tipo_instalacao in ['S', 'L']:
                valor_dia_cabo = 'Leito / Eletrocalha'
                valor_carcaca = 'Leito / Eletrocalha'
            elif caractere_tipo_instalacao in ['F']:
                valor_dia_cabo = TbTipicosForcaDiameterEletroduct.objects.get(
                    tb_diameter_tip_identify=caractere_dia_cabo).tb_diameter_tip_desc
                valor_carcaca = 'Prensa cabos fornecido com o motor'
            elif caractere_rosca_caixa in ['F']:
                valor_dia_cabo = TbTipicosForcaDiameterEletroduct.objects.get(
                    tb_diameter_tip_identify=caractere_dia_cabo).tb_diameter_tip_desc
                valor_carcaca = 'Prensa cabos fornecido com o motor'
            else:
                valor_dia_cabo = TbTipicosForcaDiameterEletroduct.objects.get(
                    tb_diameter_tip_identify=caractere_dia_cabo).tb_diameter_tip_desc
                valor_carcaca = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=caractere_carcaca,
                                                                         tb_caixa_equip_tip_caract_cond=caractere_rosca_caixa).tb_caixa_equip_tip_desc
            valor_qte_cabo = caractere_qte_cabo
            id_forca = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod=DetalheTipico).values_list(
                'tb_equipamento_tip_eq', flat=True)

            # tag_motores = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_id__in=id_forca)
            # lista_tag_motores = [motor.tb_eq_ele_tag for motor in tag_motores]

        dicionario_acessorio = funcao_exibe_diacabo_carcada_desc(DetalheTipico)
        desc_material_equipamento = dicionario_acessorio['MATERIAL EQUIPAMENTO']
        valor_carcaca = dicionario_acessorio['CARCACA']
        valor_dia_cabo = dicionario_acessorio['DIACABO']

        if TipoDetalheTipicos == 'acessorios':
            valor_qte_cabo = 0
            id_forca = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod=DetalheTipico).values_list(
                'tb_acessequips_tip_acess__tb_ace_eqp_id_eqp', flat=True)
            valor_dia_cabo = dicionario_acessorio['DIACABO']
            valor_carcaca = dicionario_acessorio['CARCACA']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OSA1Pro)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        tag_motores = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_id__in=id_forca,
                                                    tb_eq_ele_tag__in=TagInOs)
        lista_tag_motores = [motor.tb_eq_ele_tag for motor in tag_motores]

        return JsonResponse({'AREA': desc_area,
                             'TIPO INSTALACAO': desc_tipo_instalacao,
                             'POSICAO LIGACAO': desc_posicao_ligacao,
                             'TIPO ROSCA': desc_tipo_rosca,
                             'COMPONENTE ELETRODUTO': desc_componente_eletroduto,
                             'ROSCA CAIXA': desc_rosca_caixa,
                             'DIACABO': valor_dia_cabo,
                             'CARCACA': valor_carcaca,
                             'MATERIAL EQUIPAMENTO': desc_material_equipamento,
                             'QTECABO': valor_qte_cabo,
                             'MOTORES': lista_tag_motores})

    def delete(self, request):
        lista_tipicos_deletados = []
        lista_tag_motores = []
        tipicos_dependentes = {'RESET': False, 'LISTA': []}
        motores_dependetes = []
        body = json.loads(request.body)
        IdOs = TbOsProjeto.objects.get(tb_os_p_num=body['OSA1PRO']).pk
        try:
            if body['TIPO TIPICOS'] == 'detalhes_tipicos':
                IdsTipicosEquipamentos = TbTipicosForcaEquipamentos.objects.filter(
                    tb_equipamento_tip_cod__in=body['LISTA TIPICOS'])

                TbOs = TbOsProjeto.objects.get(tb_os_p_num=body['OSA1PRO'])
                BuscaTagInOs = TbEquipSubArea.objects.filter(
                    tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=body['AREAA1PRO'],
                    tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
                TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]

                lista_ids_motores = [motor.tb_equipamento_tip_eq.pk for motor in IdsTipicosEquipamentos]
                lista_tag_motores = [celula.tb_eq_ele_tag for celula in
                                     TbEquipEletric.objects.filter(tb_eq_ele_tag__in=TagInOs, pk__in=lista_ids_motores)]
                dict_acessorios = funcao_exibe_acessorios(lista_tag_motores, body['OSA1PRO'])
                ids_acessorios_os = [i.pk for i in TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=IdOs)]
                ids_acessorioseqp = [i.pk for i in
                                     TbAcessorioEqp.objects.filter(tb_ace_eqp_id_acess_os__in=ids_acessorios_os)]

                lista_tipicos_deletados = list(set([i.tb_equipamento_tip_cod for i in IdsTipicosEquipamentos]))
                for i in dict_acessorios['REGISTROS DOS ACESSORIOS']:
                    i.delete()
                tipicos_acessorios = [i.tb_acessequips_tip_cod for i in TbTipicosForcaAcessequips.objects.filter(
                    tb_acessequips_tip_acess__in=ids_acessorioseqp)]
                reset_acessorios = list(set(tipicos_acessorios))
                tipicos_dependentes = {'RESET': True, 'LISTA': list(set(reset_acessorios))}
            else:
                IdsTipicosEquipamentos = TbTipicosForcaAcessequips.objects.filter(
                    tb_acessequips_tip_cod__in=body['LISTA TIPICOS'])
                lista_tag_motores = list(
                    set([motor.tb_acessequips_tip_acess.tb_ace_eqp_id_eqp.tb_eq_ele_tag for motor in
                         IdsTipicosEquipamentos]))
                lista_tipicos_deletados = list(set([i.tb_acessequips_tip_cod for i in IdsTipicosEquipamentos]))

            for i in IdsTipicosEquipamentos:
                # lista_tipicos_deletados.append(i.tb_equipamento_tip_cod)
                i.delete()
            return JsonResponse({'status': 'success', 'mensagem': 'Motores deletados com sucesso!\n',
                                 'motores sem carga': lista_tag_motores, 'tipicos deletados': lista_tipicos_deletados,
                                 'tipicos pendentes': [], 'tipicos depedente': tipicos_dependentes})
        except Exception as e:
            tipicos_nao_deletados = [item for item in body['LISTA TIPICOS'] if item not in lista_tipicos_deletados]
            return JsonResponse({'status': 'error', 'mensagem': 'Motores não deletados:\n',
                                 'motores sem carga': lista_tag_motores, 'tipicos deletados': lista_tipicos_deletados,
                                 'tipicos pendentes': tipicos_nao_deletados, 'tipicos depedente': tipicos_dependentes})


class CarregaAreaMateriaisForca(View):
    def get(self, request):
        OSA1Pro = int(request.GET['OS'])
        query_tipicos_area = TbTipicosForcaArea.objects.filter(tb_area_tip_motora=1)
        pk_tipicos_area = [celula.tb_area_tip_desc for celula in query_tipicos_area]
        QuerySetOS = [i.tb_tm_fc_os.pk for i in TbTiposMateriaisForca.objects.all()]
        QuerySetOS = list(set(QuerySetOS))
        ListaOS = [i.tb_os_p_num for i in TbOsProjeto.objects.filter(pk__in=QuerySetOS)]
        ListaOS = [elemento for elemento in ListaOS if elemento != OSA1Pro]
        return JsonResponse({'DESCRICOES AREAS': pk_tipicos_area, 'TODAS OS': ListaOS})

    def post(self, request):
        dict_request = json.loads(request.POST.get('new_item'))
        os = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OS']).pk
        infos_materiais = funcao_cria_info_area_motores(dict_request['DESCRICAO AREA'], os)

        return JsonResponse(infos_materiais)


class CopiaOsMateriaisForca(View):
    def post(self, request):
        try:
            dict_request = json.loads(request.POST.get('os'))
            id_os_atual = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OS ATUAL'])
            id_os_copiar = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OS PARA COPIAR']).pk
            materiais_para_copiar = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os_copiar)
            TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os_atual).delete()

            for material in materiais_para_copiar:
                QsCopia = TbTiposMateriaisForca(tb_tm_fc_cod=material.tb_tm_fc_cod,
                                                tb_tm_fc_nome=material.tb_tm_fc_nome,
                                                tb_tm_fc_area=material.tb_tm_fc_area,
                                                tb_tm_fc_quant=material.tb_tm_fc_quant, tb_tm_fc_os=id_os_atual)
                QsCopia.save()
            return JsonResponse({'STATUS': 'success', 'DESCRICAO': 'Materiais copiados com sucesso!'})
        except Exception as e:
            return JsonResponse({'STATUS': 'error', 'DESCRICAO': 'Erro ao copiar materiais.'})


class FabricanteCaboForca(View):
    def post(self, request):
        dict_request = json.loads(request.POST.get('fabricante'))
        id_os = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OS'])
        BuscaCadastradosEquipamento = TbOsCaboForca.objects.filter(tb_os_cabo_fc_os=id_os,
                                                                   tb_os_cabo_fc_tipo='EQUIPAMENTO').first()
        if BuscaCadastradosEquipamento:
            BuscaCadastradosEquipamento.tb_os_cabo_fc_fabricante = dict_request['FABRICANTE CABO EQUIPAMENTO']
        else:
            TbOsCaboForca(tb_os_cabo_fc_fabricante=dict_request['FABRICANTE CABO EQUIPAMENTO'], tb_os_cabo_fc_os=id_os,
                          tb_os_cabo_fc_tipo='EQUIPAMENTO').save()
        BuscaCadastradosAcessorio = TbOsCaboForca.objects.filter(tb_os_cabo_fc_os=id_os,
                                                                 tb_os_cabo_fc_tipo='ACESSORIO').first()
        if BuscaCadastradosAcessorio:
            BuscaCadastradosAcessorio.tb_os_cabo_fc_fabricante = dict_request['FABRICANTE CABO ACESSORIO']
        else:
            TbOsCaboForca(tb_os_cabo_fc_fabricante=dict_request['FABRICANTE CABO ACESSORIO'], tb_os_cabo_fc_os=id_os,
                          tb_os_cabo_fc_tipo='ACESSORIO').save()

    def get(self, request):
        os = request.GET['OS']
        id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
        QuerysetFabricanteEquipamento = TbOsCaboForca.objects.filter(tb_os_cabo_fc_tipo='EQUIPAMENTO',
                                                                     tb_os_cabo_fc_os=id_os).first()
        if QuerysetFabricanteEquipamento:
            fabricante_cabo_equipamento = QuerysetFabricanteEquipamento.tb_os_cabo_fc_fabricante
        else:
            fabricante_cabo_equipamento = 'Prysmian'
        QuerysetFabricanteAcessorio = TbOsCaboForca.objects.filter(tb_os_cabo_fc_tipo='ACESSORIO',
                                                                   tb_os_cabo_fc_os=id_os).first()
        if QuerysetFabricanteAcessorio:
            fabricante_cabo_acessorio = QuerysetFabricanteAcessorio.tb_os_cabo_fc_fabricante
        else:
            fabricante_cabo_acessorio = 'Belden'
        return JsonResponse({'FABRICANTE CABO EQUIPAMENTO': fabricante_cabo_equipamento,
                             'FABRICANTE CABO ACESSORIO': fabricante_cabo_acessorio})


class ConfiguracaoMateriaisForca(View):
    def get(self, request):

        id_html = request.GET['ID HTML']
        codigo_material = request.GET['CODIGO MATERIAL']
        busca_material = TbMaterial.objects.filter(material_code__startswith=codigo_material).first()
        if id_html == 'codigo_eletroduto' and (codigo_material[:3] != 'JEE' or len(codigo_material)) < 8:
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_fixacao_eletroduto' and (codigo_material[:4] != 'JEAB' or len(codigo_material) < 8):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_fixacao_leito' and len(codigo_material) < 11:
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_bucha_acabamento' and (
                codigo_material[:4] not in ['JEBA', 'JEBU'] or len(codigo_material) < 6):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_bucha_reducao' and (codigo_material[:4] != 'JEBR' or len(codigo_material) < 8):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_prensa_cabo' and (codigo_material[:3] != 'JEP' or len(codigo_material) < 6):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_prensa_cabo_caixa' and (codigo_material[:3] != 'JEP' or len(codigo_material) < 6):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_eletroduto_flexivel' and (codigo_material[:4] != 'JEEF' or len(codigo_material) < 8):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_conector_eletrodutos' and len(codigo_material) < 6:
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_condulete' and (codigo_material[:4] != 'JECO' or len(codigo_material) < 5):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})
        if id_html == 'codigo_luva' and (codigo_material[:3] != 'JEL' or len(codigo_material) < 8):
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': ''})

        if busca_material:
            descricao_material = busca_material.material_short_desc
            unidade_material = busca_material.material_unit
            return JsonResponse({'STATUS': 'success', 'DESCRICAO': descricao_material, 'UNIDADE': unidade_material})
        else:
            return JsonResponse({'STATUS': 'erro', 'DESCRICAO': '', 'UNIDADE': ''})

    def post(self, request):
        try:
            dict_request = json.loads(request.POST.get('materiais'))
            funcao_salva_materiais(dict_request)
            return JsonResponse({'STATUS': 'success', 'DESCRICAO': 'Materiais salvos com sucesso!'})
        except Exception as e:
            return JsonResponse({'STATUS': 'error', 'DESCRICAO': 'Algo deu errado no cadastro dos materiais!'})


class DimensionamentoEletrodutoForca(View):
    def get(self, request):
        lista_final_diametros = [
            ['', '1.5', '2.5', '4', '6', '10', '16', '25', '35', '50', '70', '95', '120', '150', '185', '240']]

        for i in ['1 x 1', '1 x 2', '1 x 3', '1 x 4', '1 x 3 + sh', '1 x 5']:
            try:
                lista_diamentros = []
                QuerySet = TbTipicosForcaDimencionamentoEletroduto.objects.filter(
                    tb_dim_tip_condutores_cabo=i).order_by('tb_dim_tip_secao_cabo')
                lista_diamentros = [diametro.tb_dim_tip_id_eletroduto.tb_diameter_tip_desc for diametro in QuerySet]
                lista_diamentros.insert(0, i)
                lista_final_diametros.append(lista_diamentros)

            except Exception as e:
                print(e)
        lista_opcoes = funcao_retorna_diametros_eletroduto()
        lista_opcoes.append('')
        return JsonResponse(
            {'status': 'success', 'lista diametros': lista_final_diametros, 'lista opcoes': lista_opcoes})

    def post(self, request):
        tabela_eletroduto = loads(request.POST.get('data'))
        primeira_linha = tabela_eletroduto[0]
        primeira_coluna = [linha[0] for linha in tabela_eletroduto[1:]]
        data_restante = [linha[1:] for linha in tabela_eletroduto[1:]]
        df = pd.DataFrame(data_restante, index=primeira_coluna, columns=primeira_linha[1:])

        for index, row in df.iterrows():
            try:
                for coluna in df.columns:
                    linha = index
                    col = coluna
                    celula = df.at[index, coluna]
                    busca_eletroduto = TbTipicosForcaDimencionamentoEletroduto.objects.get(
                        tb_dim_tip_condutores_cabo=index,
                        tb_dim_tip_secao_cabo=coluna)
                    if busca_eletroduto:
                        if busca_eletroduto.tb_dim_tip_id_eletroduto.tb_diameter_tip_desc != celula:
                            try:
                                busca_diametro = TbTipicosForcaDiameterEletroduct.objects.get(
                                    tb_diameter_tip_desc=celula)
                            except TbTipicosForcaDiameterEletroduct.DoesNotExist:
                                continue
                            busca_eletroduto.tb_dim_tip_id_eletroduto = busca_diametro
                            busca_eletroduto.save()


            except:
                return JsonResponse({'STATUS': 'erro', 'DESCRICAO': 'Erro na atualização de tabela'})

        return JsonResponse({'STATUS': 'success', 'DESCRICAO': 'Tabela de dimencionamento salva com sucesso!'})


class ConduletesForcaControle(View):
    def get(self, request):
        os = request.GET['OSA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
        tipo_acessorio = request.GET['TIPO ACESSORIO']
        codigo_material = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=os_id,
                                                               tb_tm_fc_nome='CONDULETE').first().tb_tm_fc_cod
        lista_codigos = [celula.material_code for celula in
                         TbMaterial.objects.filter(material_code__startswith=codigo_material)]
        ###############OPÇÕES HABILITADAS PARA MARKDOWN ###########
        if tipo_acessorio == 'CONDULETE':
            tipos_conduletes = [item[6:8] for item in lista_codigos]
            opcoes_habilitadas = list(set(tipos_conduletes))
        if tipo_acessorio == 'LUVA':
            opcoes_habilitadas = ['Peça do eletroduto com 3m', 'Peça do eletroduto com 6m']
        ############################################################

        #############TIPO DE ROSCAS DISPONÍVEIS ##############
        roscas_disponiveis = [item[10] for item in lista_codigos]
        roscas_disponiveis = list(set(roscas_disponiveis))
        ######################################################
        return JsonResponse({'OPCOES HABILITADAS': opcoes_habilitadas, 'ROSCAS DISPONIVEIS': roscas_disponiveis})

    def post(self, request):
        dict_request = loads(request.POST.get('dict_request'))
        os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk
        codigo_material = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=os_id,
                                                               tb_tm_fc_nome=dict_request[
                                                                   'TIPO ACESSORIO']).first().tb_tm_fc_cod
        lista_codigos = []
        lista_eletrodutos = [{'id_diametro': celula.tb_tffp_diametro.pk, 'pecas': celula.tb_tffp_quant_sup} for celula
                             in TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_id_os=os_id)]

        for eletroduto in lista_eletrodutos:

            ##############OBTÊM VARIÁVEIS DE NOME E QUANTIDADE CFE TIPO DE ACESSORIO
            if dict_request['TIPO ACESSORIO'] == 'CONDULETE':
                cod = codigo_material + dict_request['ESPECIFICACAO'] + '2' + str(eletroduto['id_diametro']) + \
                      dict_request['TIPO ROSCA']
                qte = int(int(dict_request['PORCENTAGEM']) * eletroduto['pecas'] / 100 + 0.9999)
                nome = 'Condulete ' + dict_request['ESPECIFICACAO'] + f" --- {dict_request['PORCENTAGEM']} %"
                QsetOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
                QsetMaterial = TbTipicosForcaAcessEletr(tb_tfae_nome=nome, tb_tfae_os=QsetOs, tb_tfae_codigo=cod,
                                                        tb_tfae_quantidade=qte)
                QsetMaterial.save()
            if dict_request['TIPO ACESSORIO'] == 'LUVA':
                cod = codigo_material + '0' + str(eletroduto['id_diametro']) + dict_request['TIPO ROSCA']
                if dict_request['ESPECIFICACAO'] == 'Peça do eletroduto com 3m':
                    pc_eletroduto = eletroduto['pecas'] / 3
                    qte = int(pc_eletroduto * int(dict_request['PORCENTAGEM']) / 100 + 0.9999)
                    nome = 'Luva ' + f" --- {dict_request['PORCENTAGEM']} %"
                    QsetOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
                    QsetMaterial = TbTipicosForcaAcessEletr(tb_tfae_nome=nome, tb_tfae_os=QsetOs, tb_tfae_codigo=cod,
                                                            tb_tfae_quantidade=qte, tb_tfae_pc_eletr=3)
                    QsetMaterial.save()
                if dict_request['ESPECIFICACAO'] == 'Peça do eletroduto com 6m':
                    pc_eletroduto = eletroduto['comprimento'] / 6
                    qte = int(pc_eletroduto * int(dict_request['PORCENTAGEM']) / 100 + 0.9999)
                    nome = 'Luva ' + f" --- {dict_request['PORCENTAGEM']} %"
                    QsetOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
                    QsetMaterial = TbTipicosForcaAcessEletr(tb_tfae_nome=nome, tb_tfae_os=QsetOs, tb_tfae_codigo=cod,
                                                            tb_tfae_quantidade=qte, tb_tfae_pc_eletr=6)
                    QsetMaterial.save()

        return JsonResponse({'STATUS': 'success', 'DESCRICAO': 'Tabela de dimencionamento salva com sucesso!'})

    def delete(self, request):
        body = json.loads(request.body)
        os_id = TbOsProjeto.objects.get(tb_os_p_num=body['OSA1PRO']).pk
        QsetCadastrados = TbTipicosForcaAcessEletr.objects.filter(tb_tfae_nome=body['ACESSORIO CADASTRADO'],
                                                                  tb_tfae_os=os_id)
        for registro in QsetCadastrados:
            registro.delete()


class CarregaAcessoriosEletrForca(View):
    def get(self, request):
        os = request.GET['OSA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
        lista_cadastrados = [celula.tb_tfae_nome for celula in
                             TbTipicosForcaAcessEletr.objects.filter(tb_tfae_os=os_id)]
        lista_cadastrados = list(set(lista_cadastrados))
        return JsonResponse({'lista_cadastrados': lista_cadastrados})

    def post(self, request):
        dict_request = loads(request.POST.get('dict_request'))
        # task = funcao_gera_dwg_materiais_planta(dict_request, debug=True)
        task = funcao_gera_dwg_materiais_planta.delay(dict_request)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DimensionamentoCarcacasForca(View):
    def get(self, request):
        tipo_rosca = request.GET['TIPO ROSCA']
        indice = ['CARACTERE', 'DESCRIÇÃO', 'POTÊNCIA MÍNIMA', 'POTÊNCIA MÁXIMA', 'CARCAÇA MÍNIMA', 'CARCAÇA MÁXIMA']
        QuerySet = TbTipicosForcaFuroCaixaEquip.objects.filter(tb_caixa_equip_tip_tipo=tipo_rosca).order_by(
            'tb_caixa_equip_tip_identify')
        lista_carcacas = [[i.tb_caixa_equip_tip_identify, i.tb_caixa_equip_tip_desc, i.tb_caixa_equip_tip_pmin,
                           i.tb_caixa_equip_tip_pmax,
                           i.tb_caixa_equip_tip_carcmin, i.tb_caixa_equip_tip_carcmax] for i in QuerySet]
        lista_carcacas.insert(0, indice)
        return JsonResponse({'status': 'success', 'lista carcacas': lista_carcacas})

    def post(self, request):
        dict_carcaca = loads(request.POST.get('data'))
        TabelaCarcacas = TbTipicosForcaFuroCaixaEquip.objects.filter(tb_caixa_equip_tip_tipo=dict_carcaca['TIPO ROSCA'])
        primeira_linha = dict_carcaca['TABELA'][0]
        primeira_coluna = [linha[0] for linha in dict_carcaca['TABELA'][1:]]
        data_restante = [linha[1:] for linha in dict_carcaca['TABELA'][1:]]
        df = pd.DataFrame(data_restante, index=primeira_coluna, columns=primeira_linha[1:])
        df.fillna('None', inplace=True)
        df.replace({'None': None, '': None}, inplace=True)
        for linha, index in df.iterrows():
            updated = False
            try:
                RegistroAlvo = TabelaCarcacas.get(tb_caixa_equip_tip_identify=linha)

                for coluna in df.columns:
                    celula = df.at[linha, coluna]
                    try:
                        if coluna != 'DESCRIÇÃO' and celula is not None:
                            celula = float(celula)
                    except:
                        return JsonResponse(
                            {'STATUS': 'error', 'DESCRICAO': 'Apenas valores numéricos para potência e carcaça!'})
                    # if coluna not in ['DESCRIÇÃO'] and (not isinstance(celula, (int, float)) and celula is not None):
                    #    return JsonResponse({'STATUS': 'error', 'DESCRICAO': 'Apenas valores numéricos para potência e carcaça!'})
                    if coluna == 'DESCRIÇÃO' and RegistroAlvo.tb_caixa_equip_tip_desc != celula:
                        RegistroAlvo.tb_caixa_equip_tip_desc = celula
                        updated = True
                    if coluna == 'POTÊNCIA MÍNIMA' and RegistroAlvo.tb_caixa_equip_tip_pmin != celula:
                        RegistroAlvo.tb_caixa_equip_tip_pmin = celula
                        updated = True
                    if coluna == 'POTÊNCIA MÁXIMA' and RegistroAlvo.tb_caixa_equip_tip_pmax != celula:
                        RegistroAlvo.tb_caixa_equip_tip_pmax = celula
                        updated = True
                    if coluna == 'CARCAÇA MÍNIMA' and RegistroAlvo.tb_caixa_equip_tip_carcmin != celula:
                        RegistroAlvo.tb_caixa_equip_tip_carcmin = celula
                        updated = True
                    if coluna == 'CARCAÇA MÁXIMA' and RegistroAlvo.tb_caixa_equip_tip_carcmax != celula:
                        RegistroAlvo.tb_caixa_equip_tip_carcmax = celula
                        updated = True
                if updated:
                    RegistroAlvo.save()

            except Exception as e:
                return JsonResponse({'STATUS': 'error', 'DESCRICAO': 'Erro ao atualizar tabela de carcaças.'})
        return JsonResponse({'STATUS': 'success', 'DESCRICAO': 'Tabela de carcaças atualizada com sucesso!'})


class DwgsSuportesTipicosForca(View):
    def get(self, request):
        osnum = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=osnum).pk
        area_id = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p=os_id)
        fixacao_infra_forca = [{'id_template': celula.pk, 'nome_template': celula.tb_gfsf_nome} for celula in
                               TbGtFilesForca.objects.filter(tb_gfsf_tipo='SUPORTE')]
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=osnum)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        lista_motores = [celula.pk for celula in
                         TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='MO',
                                                       tb_eq_ele_tag__in=TagInOs)]
        lista_motores_cadastrados = [celula.tb_equipamento_tip_eq.tb_eq_ele_tag for celula in
                                     TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in=lista_motores)]
        lista_suportes_cadastrados = [celula.tb_tfs_codigo_tip for celula in
                                      TbTipicoForcaSuportes.objects.filter(tb_tfs_id_eqp__in=lista_motores)]
        lista_suportes_cadastrados = list(set(lista_suportes_cadastrados))
        lista_eqps_suportes = [celula.tb_tfs_id_eqp.tb_eq_ele_tag for celula in
                               TbTipicoForcaSuportes.objects.filter(tb_tfs_id_eqp__in=lista_motores)]
        lista_motores_cadastrados = [item for item in lista_motores_cadastrados if item not in lista_eqps_suportes]
        # TbTipicosForcaEquipamentos.objects.filter()tb_equipamento_tip_eq.tb_eq_ele_tag
        return JsonResponse({'data': fixacao_infra_forca, 'motores cadastrados': lista_motores_cadastrados,
                             'suportes cadastrados': lista_suportes_cadastrados})

    def post(self, request):
        dict_request = loads(request.POST.get('dict_request'))
        os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk
        tipico_suporte = dict_request['TEMPLATE SUPORTE'].split(' --- ')[0]
        ids_cargas = [celula.pk for celula in
                      TbEquipEletric.objects.filter(tb_eq_ele_tag__in=dict_request['TAG MOTORES'],
                                                    tb_eq_ele_id_os_p=os_id)]
        for carga in ids_cargas:
            verificacao_existente = TbTipicoForcaSuportes.objects.filter(tb_tfs_id_eqp=carga).first()
            if verificacao_existente:
                verificacao_existente.tb_tfs_codigo_tip = tipico_suporte
                verificacao_existente.tb_tfs_id_eqp = carga
                verificacao_existente.save()
            else:
                QsetEqp = TbEquipEletric.objects.get(pk=carga)
                add_suporte = TbTipicoForcaSuportes(tb_tfs_codigo_tip=tipico_suporte, tb_tfs_id_eqp=QsetEqp)
                add_suporte.save()
        return JsonResponse({'TIPICO SUPORTE': tipico_suporte, 'STATUS': 'success',
                             'MENSAGEM': f'Suporte {tipico_suporte} cadastrado com sucesso!'})

    def delete(self, request):
        body = json.loads(request.body)
        QsetSup = TbTipicoForcaSuportes.objects.filter(tb_tfs_codigo_tip__in=body['CODIGO SUPORTES'])
        for i in QsetSup:
            i.delete()
        return JsonResponse({'STATUS': 'success', 'MENSAGEM': f'Suporte deletado  com sucesso!'})


class GetImgSuportesTipicosForca(View):
    def get(self, request):
        codigo_tipico = request.GET['CODIGO TIPICO']

        try:
            ObjTemplate = TbGtFilesForca.objects.get(tb_gfsf_nome=codigo_tipico).tb_gfsf_img_dwg
            tipo_arquivo = TbGtFilesForca.objects.get(tb_gfsf_nome=codigo_tipico).tb_gfsf_tipo
            file = open(ObjTemplate, 'rb')
            str_dwg = base64.b64encode(file.read()).decode()
        except:
            str_dwg = empty_img
        return JsonResponse({'dwg': str_dwg, 'tipo': tipo_arquivo})

    def post(self, request):
        dict_request = loads(request.POST.get('dict_request'))
        os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=dict_request['AREAA1PRO'],
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        ids_motores = [celula.tb_tfs_id_eqp.pk for celula in
                       TbTipicoForcaSuportes.objects.filter(tb_tfs_codigo_tip=dict_request['SUPORTE'])]
        tag_motores = [celula.tb_eq_ele_tag for celula in
                       TbEquipEletric.objects.filter(pk__in=ids_motores, tb_eq_ele_id_os_p=os_id,
                                                     tb_eq_ele_tag__in=TagInOs)]
        return JsonResponse({'MOTORES': tag_motores})


class DwgsFixacaoInfraTipicosForca(View):
    def get(self, request):
        osnum = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=osnum).pk
        area_id = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p=os_id)
        # fixacao_infra_forca = [{'id_template': celula.pk, 'nome_template': celula.tb_gfsf_nome} for celula in TbGtFilesForca.objects.filter(tb_gfsf_tipo='SUPORTE')]
        fixacao_infra_forca = [{'id_template': 1, 'nome_template': 'A'}, {'id_template': 2, 'nome_template': 'B'}]
        fixacao_infra_forca = [{'id_template': celula.pk, 'nome_template': celula.tb_gfsf_nome} for celula in
                               TbGtFilesForca.objects.filter(tb_gfsf_tipo='FIXACAO')]
        eqps_id = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id)]
        codigos = [celula.tb_equipamento_tip_cod for celula in
                   TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in=eqps_id)]
        acessorios_id = [celula.pk for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=eqps_id)]
        codigos_acessorios = [celula.tb_acessequips_tip_cod for celula in
                              TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess__in=acessorios_id)]
        codigos = codigos + codigos_acessorios
        lista_diametros = []
        for cod in codigos:
            if cod[3] in ['P', 'B', 'F']:
                diametro = TbTipicosForcaDiameterEletroduct.objects.get(
                    tb_diameter_tip_identify=cod[6]).tb_diameter_tip_desc
                lista_diametros.append(diametro)
        lista_diametros = list(set(lista_diametros))
        diametros_cadastrados = [celula.tb_tffp_diametro.tb_diameter_tip_desc for celula in
                                 TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_id_os=os_id)]
        lista_diametros = [item for item in lista_diametros if item not in diametros_cadastrados]
        fixacoes_cadastradas = [celula.tb_tffp_tipico_cod for celula in
                                TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_id_os=os_id)]
        return JsonResponse({'data': fixacao_infra_forca, 'lista diametros': lista_diametros,
                             'fixacoes_cadastradas': fixacoes_cadastradas})


class CadastroFixacaoInfraTipicosForca(View):
    def get(self, request):
        diametro_selecionado = request.GET['DIAMETRO SELECIONADO']
        osnum = request.GET['OSA1PRO']
        areanum = request.GET['AREAA1PRO']
        caractere_diametro = TbTipicosForcaDiameterEletroduct.objects.get(
            tb_diameter_tip_desc=diametro_selecionado).tb_diameter_tip_identify
        arquivos = [celula.tb_gfsf_nome for celula in TbGtFilesForca.objects.filter(tb_gfsf_tipo='FIXACAO')]
        lista_tipicos_fixacao = []
        for file in arquivos:
            if file[8] == caractere_diametro:
                id_file = TbGtFilesForca.objects.get(tb_gfsf_nome=file, tb_gfsf_tipo="FIXACAO").pk
                lista_tipicos_fixacao.append({'id_template': id_file, 'nome_template': file})
        comprimento, lista_erros = busca_comprimento(caractere_diametro, osnum, areanum)
        if len(lista_erros) != 0:
            return JsonResponse(
                {'lista_tipicos_fixacao': lista_tipicos_fixacao, 'comprimento': '', 'erros': lista_erros})
        return JsonResponse({'lista_tipicos_fixacao': lista_tipicos_fixacao, 'comprimento': comprimento, 'erros': []})

    def post(self, request):
        dict_request = loads(request.POST.get('dict_request'))
        diametro_id = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_desc=dict_request['DIAMETRO'])
        os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO'])
        lista_cadastrados = []
        for tipico in dict_request['INFORMACOES TIPICOS']:
            verificacao_existente = TbTipicoForcaFixacaoPlanta.objects.filter(
                tb_tffp_tipico_cod=tipico['tipico']).first()
            if verificacao_existente:
                verificacao_existente.tb_tffp_diametro = diametro_id
                verificacao_existente.tb_tffp_id_os = os_id
                verificacao_existente.tb_tffp_comprimento = dict_request['COMPRIMENTO TOTAL']
                verificacao_existente.tb_tffp_dist_sup = dict_request['DISTANCIA SUPORTES']
                verificacao_existente.tb_tffp_quant_sup = tipico['quantidade']
                verificacao_existente.save()
            else:
                add_tipico = TbTipicoForcaFixacaoPlanta(tb_tffp_id_os=os_id, tb_tffp_tipico_cod=tipico['tipico'],
                                                        tb_tffp_quant_sup=tipico['quantidade'],
                                                        tb_tffp_diametro=diametro_id,
                                                        tb_tffp_dist_sup=dict_request['DISTANCIA SUPORTES'],
                                                        tb_tffp_comprimento=dict_request['COMPRIMENTO TOTAL'])
                add_tipico.save()
            lista_cadastrados.append(tipico['tipico'])

        return JsonResponse({'message': {'STATUS': 'success', 'MENSAGEM': 'Suporte deletado  com sucesso!'},
                             'lista_cadastrados': lista_cadastrados})

    def delete(self, request):
        body = json.loads(request.body)
        QsetSup = TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_tipico_cod__in=body['CODIGO FIXACAO INFRA'])
        for i in QsetSup:
            i.delete()
        return JsonResponse({'STATUS': 'success', 'MENSAGEM': f'Suporte deletado  com sucesso!'})


class InfosFixacaoInfraTipicosForca(View):
    def get(self, request):
        osnum = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        tipico = request.GET['TIPICO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=osnum).pk
        # id_tipico = TbTipicoForcaFixacaoPlanta.objects.get(tb_tffp_id_os=os_id, tb_tffp_tipico_cod=tipico).pk
        distancia_entre_suportes = TbTipicoForcaFixacaoPlanta.objects.get(tb_tffp_id_os=os_id,
                                                                          tb_tffp_tipico_cod=tipico).tb_tffp_dist_sup
        comprimento_infra = TbTipicoForcaFixacaoPlanta.objects.get(tb_tffp_id_os=os_id,
                                                                   tb_tffp_tipico_cod=tipico).tb_tffp_comprimento
        quantidade_individual = TbTipicoForcaFixacaoPlanta.objects.get(tb_tffp_id_os=os_id,
                                                                       tb_tffp_tipico_cod=tipico).tb_tffp_quant_sup
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=osnum)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        ids_eqps = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='MO',
                                                                          tb_eq_ele_tag__in=TagInOs)]
        codigos = [celula.tb_equipamento_tip_cod for celula in
                   TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in=ids_eqps)]
        lista_tip = []
        for cod in codigos:
            if cod[6] == tipico[8]:
                lista_tip.append(cod)
        lista_motores = [celula.tb_equipamento_tip_eq.tb_eq_ele_tag for celula in
                         TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod__in=lista_tip)]
        quantidade_pecas = int(comprimento_infra / distancia_entre_suportes)
        porcentagem = int(quantidade_individual * 100 / quantidade_pecas)
        quantidade_pecas = str(quantidade_pecas)
        quantidade_individual = str(quantidade_individual)
        return JsonResponse(
            {'tipico': tipico, 'quantidade': quantidade_individual, 'quantidade_pecas': quantidade_pecas,
             'comprimento_total': comprimento_infra, 'porcentagem': porcentagem,
             'distancia_suportes': distancia_entre_suportes,
             'lista_motores': lista_motores})


class AllSusGerenciarTipicosGrupos(View):
    def get(self, request):
        # materiais = TbGerenciarTipicosMateriais.objects.filter(pk__in=)
        tuple_name = [
            (i.tb_gt_gp_id, 'MULTIPLICADOR') if i.tb_gt_gp_nome == 'NORMAL' else (i.tb_gt_gp_id, i.tb_gt_gp_nome) for i
            in TbGerenciarTipicosGrupos.objects.all()]
        return JsonResponse({'all_sus': tuple_name})


class MateriaisFromGrupos(View):
    def get(self, request, id_grupo):
        grupo_obj = TbGerenciarTipicosGrupos.objects.get(pk=id_grupo)
        list_materiais_of_grupo = [(i.tb_gt_mt_gp_id_mat, i.tb_gt_mt_gp_quant) for i in
                                   TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp=grupo_obj)]
        tuple_name = [(i.pk, i.tb_gt_mat_nome, None, None, j) for i, j in list_materiais_of_grupo]
        return JsonResponse(
            {'all_sus': tuple_name, 'gp_name': grupo_obj.tb_gt_gp_nome, 'tipo_gp': grupo_obj.tb_gt_gp_tipo_grupo})


class RequestMaterialFromGroupSubBand(View):
    def get(self, request, id_grupo_band_ele):
        grupo_obj = TbGerenciarTipicosGpsBandejas.objects.get(pk=id_grupo_band_ele)
        list_materiais_of_grupo = [(i.tb_gt_mt_gp_id_mat, i.tb_gt_mt_gp_quant) for i in
                                   TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp_band=grupo_obj)]
        tuple_name = [(i.pk, i.tb_gt_mat_nome, None, None, j) for i, j in list_materiais_of_grupo]
        return JsonResponse({'all_sus': tuple_name, 'gp_name': grupo_obj.tb_gt_gp_band_nome, 'tipo_gp': 'BAND_ELET'})


class MatsInTemplate(View):

    def get(self, request, id_grupo, id_template):
        grupo_obj = TbGerenciarTipicosGrupos.objects.get(pk=id_grupo)
        ObjTemplate = TbGtTemplates.objects.get(pk=id_template)
        mats_in_grp = list()
        for ObjTemMat in TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_gp=grupo_obj,
                                                          tb_gt_tem_mt_id_file=ObjTemplate):
            ObjGerenTip = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp=grupo_obj,
                                                                  tb_gt_mt_gp_id_mat=ObjTemMat.tb_gt_tem_mt_id_mat)
            if ObjGerenTip.exists():
                ObjGerenTip = ObjGerenTip[first_element_queryset]
                quant_material_gp = ObjGerenTip.tb_gt_mt_gp_quant or 0
            else:
                quant_material_gp = 0
            mats_in_grp.append((ObjTemMat.tb_gt_tem_mt_id_mat.pk, ObjTemMat.tb_gt_tem_mt_id_mat.tb_gt_mat_nome,
                                ObjTemMat.tb_gt_tem_mt_mat_num, ObjTemMat.tb_gt_tem_mt_qnt_gp, quant_material_gp))

        return JsonResponse({'mats': mats_in_grp})


class GroupsInTemplate(View):

    def get(self, request, id_template):
        ObjTemplate = TbGtTemplates.objects.get(pk=id_template)
        all_gps = list({ObjTemMat.tb_gt_tem_mt_id_gp.pk for ObjTemMat in
                        TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_file=ObjTemplate)})
        id_chumbs = ObjTemplate.tb_gt_tem_chumbs if ObjTemplate.tb_gt_tem_chumbs else '0'
        return JsonResponse({'all_gps': all_gps, 'fix_band': ObjTemplate.tb_gt_tem_fixacao,
                             'id_chumb': id_chumbs, 'quant_chumb': ObjTemplate.tb_gt_tem_quant_chumbs,
                             'vista_planta': ObjTemplate.tb_gt_tem_vista_planta})


class GroupsInTemplateBandElet(View):

    def get(self, request, id_template):
        ObjTemplate = TbGtFilesTalasChumb.objects.get(pk=id_template)
        obj_gp_band_elet = TbGpBandElet.objects.filter(tb_gp_be_id_gt_ftc=ObjTemplate)
        gp_band_elet = '0'
        list_itens = []
        if obj_gp_band_elet.exists():
            obj_gp_band_elet = obj_gp_band_elet[0]
            gp_band_elet = str(obj_gp_band_elet.tb_gp_be_id_gps_band.pk)
            for i_b_e in TbGpMatBandElet.objects.filter(tb_gp_mbe_id_gt_be=obj_gp_band_elet):
                list_itens.append({i_b_e.tb_gp_mbe_id_gt_mat.pk: i_b_e.tb_gp_mbe_item_number})

        return JsonResponse({'gp_mat': gp_band_elet, 'gp_itens': list_itens})


class GerarTipicosTemplates(View):

    def post(self, request):

        try:

            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            files_dwg = upload(request.FILES.getlist('FileTemplate'))
            datas_front = loads(request.POST.get('datas_file'))
            list_dwg = datas_front['lst_names_files']
            medidas = datas_front['medidas']
            id_chumb = datas_front['id_chumb']
            quant_chumb = datas_front['quant_chumb']
            fix_perfil = datas_front['fix_perfil']
            datas_mats = datas_front['datas_mats']
            vista_planta = datas_front['vista_planta']
            list_dwgs_valid = dict()
            files_dwg = path_or_file_to_list_of_files(files_dwg)
            if files_dwg:
                for file_dir in files_dwg:
                    for files in list_dwg:
                        if files and (files in file_dir):
                            files = str(files).split('.')[first_element_list]
                            list_dwgs_valid[files] = file_dir

            # task = register_files_templates_gerenciar_tipicos.delay(list_dwgs_valid, medidas, id_chumb, quant_chumb, fix_perfil, datas_mats, vista_planta)
            # task = register_files_templates_gerenciar_tipicos(list_dwgs_valid, medidas, id_chumb, quant_chumb, fix_perfil, datas_mats, vista_planta, debug=True)

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Gerar tipicos templetes.",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg',
                                             task='HEAVY')

            task = register_files_templates_gerenciar_tipicos.apply_async(args=[list_dwgs_valid, medidas, id_chumb],
                                                                          task_id=new_task_id,
                                                                          countdown=1,
                                                                          queue='files_using_dwg')

            save_task_user_id(task)
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)

    def get(self, request, id_template):
        ObjTemplate = TbGtTemplates.objects.get(pk=id_template)
        try:
            file = open(ObjTemplate.tb_gt_tem_img_template, 'rb')
            str_dwg = base64.b64encode(file.read()).decode()
        except:
            str_dwg = empty_img
        return JsonResponse({'dwg': str_dwg})

    def delete(self, request, id_template):
        ObjTemplate = TbGtTemplates.objects.get(pk=id_template)
        name_template = ObjTemplate.tb_gt_tem_tipico
        ObjTemplate.delete()
        return JsonResponse({'return': f'Template {name_template} removido!!'})


class DeleteTemplates(View):

    def get(self, request):
        datas_front = loads(request.GET.get('datas_front'))
        queryset_templates_delete = TbGtTemplates.objects.filter(tb_gt_tem_id__in=datas_front['idsTemplatesDelete'])
        list_names_templates_del = []
        for ObjTemplate in queryset_templates_delete:
            list_names_templates_del.append(ObjTemplate.tb_gt_tem_tipico)
            ObjTemplate.delete()
        return JsonResponse({'return': f"Templates removidos: {', '.join(list_names_templates_del)}"})


class DatasTemplateSelectedGt(View):

    def get(self, request, id_template):
        ObjTemplate = TbGtTemplates.objects.get(pk=id_template)
        dict_return = {'nome': ObjTemplate.tb_gt_tem_tipico,
                       'x_footer': ObjTemplate.tb_gt_tem_x_footer,
                       'y_footer': ObjTemplate.tb_gt_tem_y_footer, 'x_table': ObjTemplate.tb_gt_tem_x_table,
                       'y_table': ObjTemplate.tb_gt_tem_y_table, 'x_logo': ObjTemplate.tb_gt_tem_x_logo,
                       'y_logo': ObjTemplate.tb_gt_tem_y_logo, 'id_chumb': ObjTemplate.tb_gt_tem_chumbs,
                       'quant_chumb': ObjTemplate.tb_gt_tem_quant_chumbs,
                       'mats': {}}
        queryset_mats_in_template = TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_file=ObjTemplate)
        for ObjMatsTemplates in queryset_mats_in_template:
            dict_return['mats'][ObjMatsTemplates.tb_gt_tem_mt_id_gp.pk] = []
        for ObjMatsTemplates in queryset_mats_in_template:
            ObjGp = ObjMatsTemplates.tb_gt_tem_mt_id_gp
            dict_return['mats'][ObjGp.pk].append({'num_item': ObjMatsTemplates.tb_gt_tem_mt_mat_num,
                                                  'id_material': ObjMatsTemplates.tb_gt_tem_mt_id_mat.pk,
                                                  'quant_gp': ObjMatsTemplates.tb_gt_tem_mt_qnt_gp})
        return JsonResponse({'items': dict_return})


class CopyOsControleTipicos(View):

    def get(self, request, id_os_copy):
        ObjOsCopy = TbOsProjeto.objects.get(pk=id_os_copy)
        ObjOsPaste = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        msg_return = copy_os_controle_tipicos(ObjOsCopy, ObjOsPaste)
        return JsonResponse({'return': msg_return})


class SaveMedidasBlocksInsert(View):

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        ObjBlockInsert = TbBlocksTipicosInsercao.objects.get(pk=datas_front['id_block'])
        ObjBlockInsert.tb_blocks_in_altura = float(str(datas_front['alt']).replace(",", ".")) if datas_front[
            'alt'] else None
        ObjBlockInsert.tb_blocks_in_largura = float(str(datas_front['larg']).replace(",", ".")) if datas_front[
            'larg'] else None
        ObjBlockInsert.save()
        return JsonResponse({'return': f'Medidas salvas no bloco de {ObjBlockInsert.tb_blocks_in_bloco}!!'})


class DatasFormsControleTipicosOs(View):

    def get(self, request):
        items = [
            {'tipo': ObjItems.tb_gt_items_sus_id_tipo.tb_gt_sus_fix_nome, 'item': ObjItems.tb_gt_items_sus_fix_nome,
             'id': ObjItems.pk, 'sus': ObjItems.tb_gt_items_sus_id_tipo.tb_gt_sus_fix_sustentacao} for ObjItems in
            TbGerenciarTipicosItemsSusFix.objects.filter(
                Q(tb_gt_items_sus_id_tipo__tb_gt_sus_fix_sustentacao=sustentacao_perfis_fix) | Q(
                    tb_gt_items_sus_id_tipo__tb_gt_sus_fix_sustentacao=sustentacao_perfis_sus))]
        tipos = [{'tipo': ObjTipo.tb_gt_sus_fix_nome, 'id': ObjTipo.pk, 'sus': ObjTipo.tb_gt_sus_fix_sustentacao} for
                 ObjTipo in TbGerenciarTipicosTiposSusFix.objects.filter(
                Q(tb_gt_sus_fix_sustentacao=sustentacao_fix_band) | Q(
                    tb_gt_sus_fix_sustentacao=sustentacao_fix_sup) | Q(tb_gt_sus_fix_sustentacao=sustentacao_fix_perf))]
        return JsonResponse({'items': items, 'tipos': tipos})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        msg_return = register_controle_tipicos_os(datas_front, ObjOs)
        return JsonResponse({'return': msg_return})


class ItemsInTiposControleTipicosOs(View):

    def get(self, request, id_tipo):
        ObjTipo = TbGerenciarTipicosTiposSusFix.objects.get(pk=id_tipo)
        items = [ObjItem.tb_gt_items_sus_fix_nome for ObjItem in
                 TbGerenciarTipicosItemsSusFix.objects.filter(tb_gt_items_sus_id_tipo=ObjTipo)]
        return JsonResponse({'items': items})


class DatasInSusControleTipicosOs(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        sus = request.GET.get('sus')
        dict_return = {'item': None, 'tipo': None}
        search_controle_tipicos_os = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sus)
        if search_controle_tipicos_os:
            ObjControleTipicosOs = search_controle_tipicos_os[first_element_queryset]
            dict_return[
                'item'] = ObjControleTipicosOs.tb_ct_os_id_item.pk if ObjControleTipicosOs.tb_ct_os_id_item else None
            dict_return['tipo'] = ObjControleTipicosOs.tb_ct_os_id_tipo.pk
        return JsonResponse({'datas': dict_return})

    def delete(self, request, sus):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjControleTipicosOs = TbControleTipicosOs.objects.get(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sus)
        ObjControleTipicosOs.delete()
        return JsonResponse({'return': f'Relação entre a sustentação e OS removida!!'})


class GeraTipicosDocSupBand(View):

    def post(self, request):
        # eletrica.add_a1_pro2.add_tipicos()
        file_xlsx = upload(request.FILES.get('FileRelatPDMS'))
        file_capa = upload(request.FILES.get('FileCapa'))
        file_logo = upload(request.FILES.get('FileLogo'))
        id_doc = request.POST.get('id_num_doc')
        #task = lista_tipicos.delay(request.COOKIES['OS'], id_doc, file_xlsx, file_capa, file_logo)
        task = lista_tipicos(request.COOKIES['OS'], id_doc, file_xlsx, file_capa, file_logo, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class GeraTipicosDocForcaControle(View):

    def post(self, request):
        # eletrica.add_a1_pro2.add_tipicos()
        file_capa = upload(request.FILES.get('FileCapaForca'))
        file_logo = upload(request.FILES.get('FileLogoForca'))
        area = request.POST.get('area')
        id_doc = request.POST.get('id_num_doc')
        ##### verifica se derivacao for configurada #####
        id_os = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_id_os.pk
        tipico_derivacao = TbTipicoForcaTipoDerivacao.objects.filter(tb_tftd_id_os=id_os).first()
        if tipico_derivacao is None:
            return JsonResponse({"mensagem": "Típico de derivação não configurado.", "status": "aviso"})
        task = gera_caderno_tipicos.delay(id_doc, area, file_capa, file_logo)
        # task = gera_caderno_tipicos(id_doc, area, file_capa, file_logo, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id, "status": "sucesso"})


class ControleUser(View):
    @verify_user(tool='A1Pro')
    def get(self, request):

        ferramentas = ['A1Pro', 'A1ProControl', 'A1CalcCabos', 'A1CalcCabosMT', 'ProjectControlCalcCabos',
                       'GerarTipicos', 'PriceCalcCabos', 'GerenciarTipicos', 'A1ProUserCtrl']
        tools = [i for i in TbTool.objects.all() if i.tb_tool_name in ferramentas]
        id_tools = [i.pk for i in tools]
        users = {i.tb_to_ac_id_per.tb_per_id: i.tb_to_ac_id_per.tb_per_name
                 for j in TbPerson.objects.filter(tb_per_status=True)
                 for i in TbToolAccess.objects.filter(tb_to_ac_id_per=j.pk)
                 if i.tb_to_ac_id_tool.tb_tool_id in id_tools}
        sorted_dict = dict(sorted(users.items(), key=lambda x: x[1]))
        context = {'Users': sorted_dict, 'Tools': tools, 'Ferramentas': ferramentas, 'IDTools': id_tools}
        return render(request, 'eletrica/ControleUser.html', context=context)

    def post(self, request):
        if request.is_ajax():
            if 'UsuarioSelecionado' in request.POST:
                ferramentas = ['A1Pro', 'A1ProControl', 'A1CalcCabos', 'A1CalcCabosMT', 'ProjectControlCalcCabos',
                               'GerarTipicos', 'PriceCalcCabos', 'GerenciarTipicos', 'A1ProUserCtrl']
                tools = [i.pk for i in TbTool.objects.all() if i.tb_tool_name in ferramentas]

                # Pega o valor do Usuário Selecionado no POST e passa o valor para o formato str.
                user_filtered = json.loads(request.POST.get('UsuarioSelecionado'))
                tool_access = [i for i in TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id=user_filtered) if
                               i.tb_to_ac_id_tool.pk in tools]
                dict_id_tool_name = {user_filtered: {
                    objs.tb_to_ac_id_tool.tb_tool_id: [objs.tb_to_ac_id_tool.tb_tool_name,
                                                       objs.tb_to_ac_id_acc.tb_acc_name] for objs in tool_access}}
                return HttpResponse(json.dumps(dict_id_tool_name), content_type="application/json")


class ControleUserRedirect(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        path = 'C:/A1Fer/htdocs/a1ferramentas/weba1/static/img/a1_eletrica_images/random_images/'
        files = os.listdir(path)
        random_file = random.choice(files)
        return render(request, 'eletrica/ControleUserRedirect.html',
                      context={'random_file': f'a1_eletrica_images/random_images/{random_file}'})


class InfoCabos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        # Busca secções de cabos cadastradas
        secao = [str(i.tb_sec_nc_mm2).replace('.0', '').replace('.', ',')
                 for i in TbSecaoNominalCabos.objects.all()]

        # Busca secções nominais dos eletrodutos
        nominal = {i.pk: i.tb_info_cabo_diam_nom_desc
                   for i in TbInfoCabosDiamNominal.objects.all()}

        # Monta lista de formações de cabos
        formacao = list(
            set([i.tb_info_cabo_sec_diam_ext_formacao for i in TbInfoCabosSecaoMmDiamExterno.objects.all()]))
        formacao = sorted(formacao, key=lambda x: (len(x), x[4]))

        # Cria list comprehension diâmetro externo dos cabos
        list_diam_ext = [
            (i.tb_info_cabo_sec_diam_ext_formacao,
             str(i.tb_info_cabo_sec_diam_ext_id_secao.tb_sec_nc_mm2),
             i.tb_info_cabo_sec_diam_ext_valor)
            for i in TbInfoCabosSecaoMmDiamExterno.objects.all()]

        df_eletroduto = pd.DataFrame([(
            i.tb_info_cabo_elet_aco_carb_diam_nominal.tb_info_cabo_diam_nom_desc,
            str(i.tb_info_cabo_elet_aco_carb_interno).replace(".", ","),
            str(i.tb_info_cabo_elet_aco_carb_externo).replace(".", ","))
            for i in TbInfoCabosEletrodutoAcoCarbonoGalv.objects.all()])

        # Renomeia as colunas do dataframe
        df_eletroduto = df_eletroduto.rename(columns={0: 'Ø NOMINAL', 1: 'Ø EXTERNO (mm)', 2: 'Ø INTERNO (mm)'})

        df_eletroduto['ÁREA ÚTIL (mm2)'] = [
            str(round(((float(i.replace(',', '.')) / 2) ** 2) * 3.1416, 1)).replace('.', ',')
            for i in df_eletroduto['Ø INTERNO (mm)']]

        # Cria dicionários de dicionários usando list comprehension
        resultado = {}

        for chave, valor1, valor2 in list_diam_ext:
            valor1 = float(valor1.replace(',', '.'))
            resultado.setdefault(chave, {})[valor1] = valor2

        # Converte o dicionário em um DataFrame
        df = pd.DataFrame.from_dict(resultado, orient='index')
        df.index.name = 'Formacao'

        # Ordena as colunas do DataFrame
        df = df.reindex(sorted(df.columns, key=lambda x: float(x)), axis=1)

        # Formata os valores das células para o formato desejado
        df = df.applymap(lambda x: f"{x:.1f}".replace(".", ",")).replace("0,0", "-")

        # Monta cabeçalho da tabela
        df_header = [str(i).replace(".", ",").replace(",0", "") for i in df.columns]

        # Aplica fórmula (=((valor/2)*(valor/2))*3,1416) usando lambda e applymap()
        df_area = df.applymap(
            lambda value: str(round(((float(value.replace(',', '.')) / 2) ** 2) * 3.1416, 1)).replace('.',
                                                                                                      ',') if value != '-' else value)

        context = {'Secao': secao, 'Df_Diam_Ext': df.replace('nan', '-'), 'Df_Area_Cabos': df_area.replace('nan', '-'),
                   'DiamNomial': nominal,
                   'Df_Diam_Ext_Header': df_header, 'len_Header': len(df_header) + 1,
                   'Formacao': formacao, 'Df_Elet_Aco_Carb': df_eletroduto.replace('nan', '-')}

        return render(request, 'eletrica/InfoCabos.html', context=context)

    def post(self, request):
        dict_request = json.loads(request.POST.get('new_config'))
        message = return_message_register_info_cabos(dict_request)
        return JsonResponse({'message': message})


class TiposMaterialForcaControle(View):

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        msg_return = register_update_tipo_mat_fc(datas_front)
        return JsonResponse({'return': msg_return})

    def get(self, request, id_tipo_mat):
        ObjTipoMatFC = TbTiposMateriaisForca.objects.get(pk=id_tipo_mat)
        return JsonResponse({'datas': {'nome': ObjTipoMatFC.tb_tm_fc_nome, 'fix': ObjTipoMatFC.tb_tm_fc_fix}})


class AllTiposMaterialForcaControle(View):

    def get(self, request):
        tipos = [{'id': ObjTipoMatFC.pk, 'nome': ObjTipoMatFC.tb_tm_fc_nome, 'fix': ObjTipoMatFC.tb_tm_fc_fix} for
                 ObjTipoMatFC in TbTiposMateriaisForca.objects.all()]
        return JsonResponse({'tipos': tipos})


class ListaMateriaisDocTipicos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        num_os = request.COOKIES['OS']
        num_area = request.COOKIES['Area']
        list_os = TbOsProjeto.objects.all()
        obj_area = TbArea.objects.filter(tb_area_id_os_p__tb_os_p_num=num_os, tb_area_nome=num_area)
        if obj_area.exists():
            obj_area = obj_area.first()
        else:
            obj_area = None
        lista_num_docs = [(i.pk, i.tb_ddlm_n_doc_a1) for i in
                          TbDadosDocumentosListaMaterial.objects.filter(tb_ddlm_id_area=obj_area)]
        return render(request, 'eletrica/ListaMateriais.html',
                      context={'OS': num_os, 'list_os': list_os, 'list_num_docs': lista_num_docs})


class DatasInTalaLstMat(View):

    def get(self, request, tipo_tala):
        band_ele = request.GET.get('band_ele')
        tipo_mat = request.GET.get('tipo_mat')
        dict_return = {'filtros': [], 'mats_adc': []}
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=tipo_mat)
        search_tipo_tala_in_os = TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala=tipo_tala,
                                                              tb_lst_mat_t_band_ele=band_ele,
                                                              tb_lst_mat_t_id_tipo_material=ObjTipoMat)
        if search_tipo_tala_in_os:
            ObjTala = search_tipo_tala_in_os[first_element_queryset]
            search_filters = TbLstMatTalasFiltros.objects.filter(tb_lst_mat_tf_id_tala=ObjTala)
            if search_filters:
                for ObjTalaFiltro in search_filters:
                    dict_return['filtros'].append(ObjTalaFiltro.tb_lst_mat_tf_code)
            search_mats_adc = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=ObjTala)
            if search_mats_adc:
                for ObjMatAdc in search_mats_adc:
                    dict_return['mats_adc'].append({'code': ObjMatAdc.tb_lst_mat_talas_mats_adc_code,
                                                    'quant': ObjMatAdc.tb_lst_mat_talas_mats_adc_quant})
        return JsonResponse({'datas_in_tala': dict_return})

    def post(self, request, tipo_tala):
        datas_front = loads(request.POST.get('datas_front'))
        filters = datas_front['filtros']
        mats_adc = datas_front['mats_adc']
        band_ele = datas_front['band_ele']
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=datas_front['tipo_mat'])
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjTala = TbLstMatTalas.objects.get(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala=tipo_tala,
                                            tb_lst_mat_t_band_ele=band_ele, tb_lst_mat_t_id_tipo_material=ObjTipoMat) \
            if TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala=tipo_tala,
                                            tb_lst_mat_t_band_ele=band_ele, tb_lst_mat_t_id_tipo_material=ObjTipoMat) \
            else TbLstMatTalas(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala=tipo_tala, tb_lst_mat_t_band_ele=band_ele,
                               tb_lst_mat_t_id_tipo_material=ObjTipoMat)
        ObjTala.save()
        search_filters_exists = TbLstMatTalasFiltros.objects.filter(tb_lst_mat_tf_id_tala=ObjTala)
        if search_filters_exists:
            for ObjTalaFilter in search_filters_exists:
                ObjTalaFilter.delete()
        search_mats_adc_exists = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=ObjTala)
        if search_mats_adc_exists:
            for ObjTalaMatAdc in search_mats_adc_exists:
                ObjTalaMatAdc.delete()
        for filter in filters:
            NewObjTalaFilter = TbLstMatTalasFiltros(tb_lst_mat_tf_id_tala=ObjTala, tb_lst_mat_tf_code=filter)
            NewObjTalaFilter.save()
        for dict_mat_adc in mats_adc:
            NewObjMatAdc = TbLstMatTalasMatsAdc(tb_lst_mat_talas_mats_adc_id_tala=ObjTala,
                                                tb_lst_mat_talas_mats_adc_code=dict_mat_adc['CODE'],
                                                tb_lst_mat_talas_mats_adc_quant=dict_mat_adc['QUANT'])
            NewObjMatAdc.save()
        return JsonResponse({'return': 'Informações Salvas!'})


class ImportXlsxLstMat(View):

    def post(self, request):
        num_os = request.COOKIES['OS']
        num_area = request.COOKIES['Area']

        ################################ etapa de verificação tampa #############################################
        files_tampa_xlsx = upload(request.FILES.getlist('FilesComTampa'))
        lst_name_use_files_tampa = loads(request.POST.get('lst_files_tampa'))

        if not isinstance(lst_name_use_files_tampa, list):
            lst_name_use_files_tampa = [lst_name_use_files_tampa]

        files_tampa_xlsx = path_or_file_to_list_of_files(files_tampa_xlsx)
        lst_files_tampas = []

        if files_tampa_xlsx:
            for file_dir in files_tampa_xlsx:
                for dict_file in lst_name_use_files_tampa:
                    if dict_file:
                        if ('len' in dict(dict_file).keys()) and ('name_file' in dict(dict_file).keys()):
                            if dict_file['name_file'] in file_dir:
                                lst_files_tampas.append((dict_file['len'], file_dir))
        #########################################################################################################
        ################################ etapa de verificação tampa #############################################
        files_sem_tampa_xlsx = upload(request.FILES.getlist('FilesSemTampa'))
        lst_name_use_files_sem_tampa = loads(request.POST.get('lst_files_sem_tampa'))

        if not isinstance(lst_name_use_files_sem_tampa, list):
            lst_name_use_files_sem_tampa = [lst_name_use_files_sem_tampa]

        files_sem_tampa_xlsx = path_or_file_to_list_of_files(files_sem_tampa_xlsx)
        lst_files_sem_tampas = []

        if files_sem_tampa_xlsx:
            for file_dir in files_sem_tampa_xlsx:
                for dict_file in lst_name_use_files_sem_tampa:
                    if dict_file:
                        if ('len' in dict(dict_file).keys()) and ('name_file' in dict(dict_file).keys()):
                            if dict_file['name_file'] in file_dir:
                                lst_files_sem_tampas.append((dict_file['len'], file_dir))
        ###########################################################################################################
        #################################### etapa de verificação Perfis###########################################

        files_perfis_xlsx = upload(request.FILES.getlist('FilesPerfis'))
        lst_files_perfis = loads(request.POST.get('let_files_perfis'))

        if not isinstance(lst_files_perfis, list):
            lst_files_perfis = [lst_files_perfis]

        files_perfis_xlsx = path_or_file_to_list_of_files(files_perfis_xlsx)
        lst_perfis = []

        if files_perfis_xlsx:
            for file_dir in files_perfis_xlsx:
                for files in lst_files_perfis:
                    if files and (files in file_dir):
                        lst_perfis.append(file_dir)

        ###########################################################################################################
        #################################### etapa de verificação DWG #############################################

        files_dwg = upload(request.FILES.getlist('FilesDWG'))
        lst_dwg = loads(request.POST.get('let_dwgs'))
        id_tipo_tampa_eletrocalha = request.POST.get('id_tipo_tampa_eletrocalha')
        id_tipo_tampa_bandeja = request.POST.get('id_tipo_tampa_bandeja')
        filtro_trecho_reto_6m = request.POST.get('filtro_trecho_6m')
        num_doc = request.POST.get('num_doc')
        if not isinstance(lst_dwg, list):
            lst_dwg = [lst_dwg]

        files_dwg = path_or_file_to_list_of_files(files_dwg)
        lst_files_dwg = []

        if files_dwg:
            for file_dir in files_dwg:
                for files in lst_dwg:
                    if files and (files in file_dir):
                        lst_files_dwg.append(file_dir)

        ###########################################################################################################
        check_sapino = loads(request.POST.get('num_cliente'))
        check_fabricante = loads(request.POST.get('cod_forn'))
        task = create_list_materials.delay(lst_files_tampas, lst_files_sem_tampas, lst_perfis, lst_files_dwg, num_os,
                                           num_area, id_tipo_tampa_eletrocalha, id_tipo_tampa_bandeja, num_doc,
                                           filtro_trecho_reto_6m, check_sapino, check_fabricante)
        save_task_user_id(task)
        # task = create_list_materials(lst_files_tampas, lst_files_sem_tampas, lst_perfis, lst_files_dwg, num_os, num_area, id_tipo_tampa_eletrocalha, id_tipo_tampa_bandeja, num_doc, filtro_trecho_reto_6m, check_sapino, check_fabricante, debug=True)
        return JsonResponse({'task_id': task.id})


class LstMatTalaSimples(View):

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        mats_adc = datas_front['mats_adc']
        datas_gerenciar_mats = datas_front['datas_gerenciar_mats']
        band_ele = datas_front['band_ele']
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=datas_front['tipo_mat'])
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        msg_return = register_tala_simples_lst_mat(ObjOs, datas_gerenciar_mats, mats_adc, band_ele, ObjTipoMat)
        return JsonResponse({'return': msg_return})

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        band_ele = request.GET.get('band_ele')
        tipo_mat = request.GET.get('tipo_mat')
        dict_return = {'mats_adc': [], 'gerenc_mats': []}
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=tipo_mat)
        search_tala = TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala='SIMPLES',
                                                   tb_lst_mat_t_band_ele=band_ele,
                                                   tb_lst_mat_t_id_tipo_material=ObjTipoMat)
        if search_tala:
            ObjTala = search_tala[first_element_queryset]
            search_mats_adc = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=ObjTala)
            for ObjMatAdc in search_mats_adc:
                dict_return['mats_adc'].append({'CODE': ObjMatAdc.tb_lst_mat_talas_mats_adc_code, 'QUANT':
                    ObjMatAdc.tb_lst_mat_talas_mats_adc_quant})
            search_filter = TbLstMatGMatFiltros.objects.filter(tb_lst_mat_g_mat_ft_id_tala=ObjTala)
            for ObjGMatFiltro in search_filter:
                list_filhos = [ObjGMatFilho.tb_lst_mat_g_mat_ff_nome for ObjGMatFilho in
                               TbLstMatGMatFilhosFiltros.objects.filter(tb_lst_mat_g_mat_ff_id_ft=ObjGMatFiltro)]
                dict_return['gerenc_mats'].append({'FILTRO': {'NOME': ObjGMatFiltro.tb_lst_mat_g_mat_ft_filter_name,
                                                              'QUANT': ObjGMatFiltro.tb_lst_mat_g_mat_ft_qnt_talas},
                                                   'FILHOS': list_filhos})
        return JsonResponse({'return': dict_return})


class LstMatTiposMat(View):

    def get(self, request):
        return JsonResponse({'return': [{'id': ObjTipoMat.pk, 'nome': ObjTipoMat.tb_lst_mat_tipo_mater_nome} for
                                        ObjTipoMat in TbLstMatTipoMateriais.objects.all()]})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        msg_return = register_tipo_mat_lst_mat(datas_front['nome'], datas_front['desc'], datas_front['tipo_selected'])
        return JsonResponse({'return': msg_return})

    def delete(self, request, id_tipo_mat):
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=id_tipo_mat)
        name_del = ObjTipoMat.tb_lst_mat_tipo_mater_nome
        ObjTipoMat.delete()
        return JsonResponse({'return': f'{name_del} removido com sucesso!!'})


class LstMatTiposTamp(View):

    def get(self, request):
        return JsonResponse({'return': [{'id': ObjTipoTamp.pk, 'nome': ObjTipoTamp.tb_lst_mat_tipo_tamp_nome} for
                                        ObjTipoTamp in TbLstMatTipoTampas.objects.all()]})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        msg_return = register_tipo_mat_lst_tamp(datas_front['nome'], datas_front['desc'], datas_front['tipo_selected'])
        return JsonResponse({'return': msg_return})

    def delete(self, request, id_tipo_mat):
        ObjTipoTamp = TbLstMatTipoTampas.objects.get(pk=id_tipo_mat)
        name_del = ObjTipoTamp.tb_lst_mat_tipo_tamp_nome
        ObjTipoTamp.delete()
        return JsonResponse({'return': f'{name_del} removido com sucesso!!'})


class LstMatDatasTipoMat(View):

    def get(self, request, id_tipo_mat):
        ObjTipoMat = TbLstMatTipoMateriais.objects.get(pk=id_tipo_mat)
        return JsonResponse({'return': {'nome': ObjTipoMat.tb_lst_mat_tipo_mater_nome,
                                        'desc': ObjTipoMat.tb_lst_mat_tipo_mater_desc}})


class LstMatDatasTipoTamp(View):

    def get(self, request, id_tipo_tamp):
        ObjTipoTamp = TbLstMatTipoTampas.objects.get(pk=id_tipo_tamp)
        return JsonResponse({'return': {'nome': ObjTipoTamp.tb_lst_mat_tipo_tamp_nome,
                                        'desc': ObjTipoTamp.tb_lst_mat_tipo_tamp_desc}})


class FindCodsDeOaraTampas(View):
    def get(self, request):
        data_front = loads(request.GET.get('datas_front'))
        cod_1 = data_front['cod_1']
        cod_2 = data_front['cod_2']
        cod_3 = data_front['cod_3']

        return JsonResponse({'cod_1': return_data_field_in_tb_material('material_long_desc', cod_1),
                             'cod_2': return_data_field_in_tb_material('material_long_desc', cod_2),
                             'cod_3': return_data_field_in_tb_material('material_long_desc', cod_3)})


class CopyMateriaisLltMat(View):
    def get(self, request):
        datas_front = loads(request.GET.get('datas_front'))
        os_atual = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        os_copy = TbOsProjeto.objects.get(pk=datas_front['id_os'])
        copy_talas_from_os(os_atual, os_copy)
        return JsonResponse({'return': f'Dados da os {os_copy.tb_os_p_num} copiados!!'})


class LstMataDeParaTampas(View):

    def post(self, request, id_tipo_mat):
        datas_front = loads(request.POST.get('datas_front'))
        ObjTipoMat = TbLstMatTipoTampas.objects.get(pk=id_tipo_mat)
        band_ele = datas_front['band_ele']
        de_para_codes = datas_front['de_para']
        search_de_para_exists = TbLstMatDeParaTampas.objects.filter(tb_lst_mat_dpt_id_tipo_tamp=ObjTipoMat,
                                                                    tb_lst_mat_dpt_band_ele=band_ele)
        if search_de_para_exists:
            for ObjDePara in search_de_para_exists:
                ObjDePara.delete()
        for code in de_para_codes:
            NewObjDePara = TbLstMatDeParaTampas(tb_lst_mat_dpt_id_tipo_tamp=ObjTipoMat,
                                                tb_lst_mat_dpt_band_ele=band_ele, tb_lst_mat_dpt_cod=code['codigo'],
                                                tb_lst_mat_dpt_cod_tampa=code['codigo_tampa'],
                                                tb_lst_mat_dpt_presilha=code['presilhas'],
                                                tb_lst_mat_dpt_quant=convert_to_float(code['quant_presilhas']))
            NewObjDePara.save()
        return JsonResponse({'return': 'DePara salvo!!'})

    def get(self, request, id_tipo_mat):
        ObjTipoTamp = TbLstMatTipoTampas.objects.get(pk=id_tipo_mat)
        band_ele = request.GET.get('band_ele')
        lst_return = []
        search_de_paras = TbLstMatDeParaTampas.objects.filter(tb_lst_mat_dpt_id_tipo_tamp=ObjTipoTamp,
                                                              tb_lst_mat_dpt_band_ele=band_ele)
        for ObjDePara in search_de_paras:
            lst_return.append({
                'codigo': ObjDePara.tb_lst_mat_dpt_cod,
                'codigo_tampa': ObjDePara.tb_lst_mat_dpt_cod_tampa,
                'presilha': ObjDePara.tb_lst_mat_dpt_presilha,
                'quant_presilha': ObjDePara.tb_lst_mat_dpt_quant,
            })
        return JsonResponse({'lst_datas': lst_return})


class TipoCaboFunc(View):

    def get(self, request):
        return JsonResponse(
            {'return': [{'id': ObjTipoCabo.pk, 'nome': ObjTipoCabo.tb_tc_f_nome, 'sigla': ObjTipoCabo.tb_tc_f_sigla}
                        for ObjTipoCabo in TbTipoCaboFuncao.objects.all()]})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        msg_return = register_or_update_tipo_cabo_func(datas_front)
        return JsonResponse({'return': msg_return})


class DatasTipoCaboFunc(View):

    def get(self, request, id_tipo_cabo):
        ObjTipoCabo = TbTipoCaboFuncao.objects.get(pk=id_tipo_cabo)
        return JsonResponse({'return': {'nome': ObjTipoCabo.tb_tc_f_nome, 'sigla': ObjTipoCabo.tb_tc_f_sigla}})

    def delete(self, request, id_tipo_cabo):
        ObjTipoCabo = TbTipoCaboFuncao.objects.get(pk=id_tipo_cabo)
        name_del = ObjTipoCabo.tb_tc_f_nome
        ObjTipoCabo.delete()
        return JsonResponse({'return': f'{name_del} removido com sucesso!!'})


class GruposBandGT(View):

    def get(self, request):
        return JsonResponse({'return': [
            {'id': ObjGpBand.pk, 'nome': ObjGpBand.tb_gt_gp_band_nome, 'tipo': ObjGpBand.tb_gt_gp_band_tipo,
             'fixacao': ObjGpBand.tb_gt_gp_fixacao} for ObjGpBand in TbGerenciarTipicosGpsBandejas.objects.all()]})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        if datas_front['selected']:
            ObjGpBand = TbGerenciarTipicosGpsBandejas.objects.get(pk=datas_front['selected'])
            action = 'atualizado'
        else:
            ObjGpBand = TbGerenciarTipicosGpsBandejas()
            action = 'criado'
        ObjGpBand.tb_gt_gp_band_tipo = datas_front['tipo']
        ObjGpBand.tb_gt_gp_band_nome = datas_front['nome']
        ObjGpBand.tb_gt_gp_fixacao = datas_front['fixacao']
        ObjGpBand.tb_gt_gp_band_vista_planta = datas_front['vista_planta']
        ObjGpBand.save()
        return JsonResponse({'return': f'Grupo {action} com sucesso!!'})


class DatasGruposBandGT(View):

    def get(self, request, id_gp_band):
        ObjGpBand = TbGerenciarTipicosGpsBandejas.objects.get(pk=id_gp_band)
        return JsonResponse({'return': {'nome': ObjGpBand.tb_gt_gp_band_nome,
                                        'tipo': ObjGpBand.tb_gt_gp_band_tipo,
                                        'fixacao': ObjGpBand.tb_gt_gp_fixacao,
                                        'vista_planta': bool(ObjGpBand.tb_gt_gp_band_vista_planta)}})

    def delete(self, request, id_gp_band):
        ObjGpBand = TbGerenciarTipicosGpsBandejas.objects.get(pk=id_gp_band)
        nome_del = ObjGpBand.tb_gt_gp_band_nome
        ObjGpBand.delete()
        return JsonResponse({'return': f'Grupo {nome_del} removido!!'})


class AllDatasMatsGps(View):

    def get(self, request):
        mats = [{'id': ObjMat.pk, 'nome': ObjMat.tb_gt_mat_nome} for ObjMat in
                TbGerenciarTipicosMateriais.objects.all()]
        queryset_mats_gps_normal = TbGerenciarTipicosGrupos.objects.all()
        dict_mats_gps_normal = {ObjGp.tb_gt_gp_nome: [] for ObjGp in queryset_mats_gps_normal}
        dict_mats_gps_normal_tipo = {ObjGp.tb_gt_gp_nome: ObjGp.tb_gt_gp_tipo_grupo for ObjGp in
                                     queryset_mats_gps_normal}
        for ObjMatGp in TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp_band=None):
            dict_mats_gps_normal[ObjMatGp.tb_gt_mt_gp_id_gp.tb_gt_gp_nome].append({'pk': ObjMatGp.pk,
                                                                                   'id': ObjMatGp.tb_gt_mt_gp_id_mat.pk,
                                                                                   'nome': ObjMatGp.tb_gt_mt_gp_id_mat.tb_gt_mat_nome,
                                                                                   'id_gp': ObjMatGp.tb_gt_mt_gp_id_gp.pk,
                                                                                   'quant': ObjMatGp.tb_gt_mt_gp_quant})
        queryset_mats_gps_band = TbGerenciarTipicosGpsBandejas.objects.all()
        dict_mats_gps_band = {ObjGp.tb_gt_gp_band_nome: [] for ObjGp in queryset_mats_gps_band}
        for ObjMatGp in TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp=None):
            dict_mats_gps_band[ObjMatGp.tb_gt_mt_gp_id_gp_band.tb_gt_gp_band_nome].append({'pk': ObjMatGp.pk,
                                                                                           'id': ObjMatGp.tb_gt_mt_gp_id_mat.pk,
                                                                                           'nome': ObjMatGp.tb_gt_mt_gp_id_mat.tb_gt_mat_nome,
                                                                                           'id_gp': ObjMatGp.tb_gt_mt_gp_id_gp_band.pk,
                                                                                           'quant': ObjMatGp.tb_gt_mt_gp_quant})
        return JsonResponse({'datas_return': {'mats': mats,
                                              'mats_gp_normal': dict_mats_gps_normal,
                                              'mats_gp_tipo': dict_mats_gps_normal_tipo,
                                              'mats_gp_band': dict_mats_gps_band}})

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        ObjGpBand = None
        ObjGp = None
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=datas_front['id_mat'])
        if datas_front['tipo_gp'] == 'NORMAL':
            ObjGp = TbGerenciarTipicosGrupos.objects.get(pk=datas_front['id_gp'])
            name_gp = ObjGp.tb_gt_gp_nome
        else:
            ObjGpBand = TbGerenciarTipicosGpsBandejas.objects.get(pk=datas_front['id_gp'])
            name_gp = ObjGpBand.tb_gt_gp_band_nome
        ObjMatGp = TbGerenciarTipicosMatsGp.objects.get(tb_gt_mt_gp_id_mat=ObjMat, tb_gt_mt_gp_id_gp=ObjGp,
                                                        tb_gt_mt_gp_id_gp_band=ObjGpBand)
        ObjMatGp.delete()
        return JsonResponse({'return': f'Material removido do grupo {name_gp}!!'})


class AlteraQuantGpsMat(View):
    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        ObjMatGp = TbGerenciarTipicosMatsGp.objects.get(pk=datas_front['id_gp_mat'])
        ObjMatGp.tb_gt_mt_gp_quant = convert_to_float(datas_front['quant'])
        ObjMatGp.save()
        return JsonResponse({'return': f'Quantidade do grupo alterada!!'})


class MatInGrp(View):

    def post(self, request):
        datas_front = loads(request.POST.get('datas_front'))
        ObjGpBand = None
        ObjGp = None
        ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=datas_front['id_mat'])
        if datas_front['tipo_gp'] == 'NORMAL':
            ObjGp = TbGerenciarTipicosGrupos.objects.get(tb_gt_gp_nome=datas_front['name_gp'])
            name_gp = ObjGp.tb_gt_gp_nome
        else:
            ObjGpBand = TbGerenciarTipicosGpsBandejas.objects.get(tb_gt_gp_band_nome=datas_front['name_gp'])
            name_gp = ObjGpBand.tb_gt_gp_band_nome
        search_if_mat_exists_in_gp = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_mat=ObjMat,
                                                                             tb_gt_mt_gp_id_gp=ObjGp,
                                                                             tb_gt_mt_gp_id_gp_band=ObjGpBand)
        if search_if_mat_exists_in_gp:
            dict_return = {'msg': 'Material ja existente no grupo', 'erro': True}
        else:
            NewObjMatGp = TbGerenciarTipicosMatsGp(tb_gt_mt_gp_id_mat=ObjMat,
                                                   tb_gt_mt_gp_id_gp=ObjGp,
                                                   tb_gt_mt_gp_id_gp_band=ObjGpBand,
                                                   tb_gt_mt_gp_quant=1)
            NewObjMatGp.save()
            dict_return = {'msg': f'Material adicionado no grupo {name_gp}!!'}
        return JsonResponse({'return': dict_return})


class GerenciarTagsTipicos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        dict_gt_tem = pd.DataFrame([(i.tb_gt_tem_id
                                     , i.tb_gt_tem_tipico[0:12]
                                     , i.tb_gt_tem_tipico)
                                    for i in TbGtTemplates.objects.all()],
                                   columns=['id', 'header_code', 'full_code'])

        dict_manage_tag = pd.DataFrame([(i.pk
                                         , i.tb_gt_manage_tag_tem_codigo
                                         , i.tb_gt_manage_tag_tem_bloco)
                                        for i in TbGtManageTagsTemplates.objects.all()],
                                       columns=['id', 'header_code', 'full_code'])

        # Verificar se o valor da coluna 'CheckboxValue' do df1 está presente no df2
        dict_gt_tem['checked'] = dict_gt_tem['full_code'].isin(dict_manage_tag['full_code'])

        # Converte a coluna "checked" para string (True para "True" e False para "False")
        dict_gt_tem['checked'] = dict_gt_tem['checked'].map(str)

        # Agrupa os itens com o mesmo nome no segundo campo
        grouped_data = dict_gt_tem.groupby('header_code')

        # Cria uma lista de cards com os dados apropriados
        cards_data = []
        for name, group in grouped_data:
            checkboxes = [[val, check, idx] for idx, check, val in
                          zip(group['full_code'], group['checked'], group['id'])]
            cards_data.append({'header_code': name, 'checkbox': checkboxes})

        # Conta itens distintos na coluna 'header_text'
        num_distinct_items = dict_gt_tem['header_code'].nunique()

        return render(request, 'eletrica/GerenciarTagsTipicos.html',
                      context={'ListGtTemplates': cards_data, 'LenghtItens': num_distinct_items})

    def post(self, request):
        dict_tags = json.loads(request.POST.get('dictResult'))
        action = request.POST.get('action')
        list_message = []
        dict_message = {}

        if action == 'find':
            # task = register_tags_default_in_db_a1pro()
            task = register_tags_default_in_db_a1pro.delay()
            save_task_user_id(task)
            return JsonResponse({'success': "TAG dos blocos a serem usados atualizados!"})

        else:
            try:
                for key, value in dict_tags.items():
                    tb_manage_tags = TbGtManageTagsTemplates.objects.filter(tb_gt_manage_tag_tem_codigo=key)

                    # Verifica se o bloco existe
                    if tb_manage_tags.exists():
                        tb_manage_tags = tb_manage_tags[0]
                        tb_manage_tags.tb_gt_manage_tag_tem_codigo = key
                        tb_manage_tags.tb_gt_manage_tag_tem_bloco = value
                        tb_manage_tags.save()
                        list_message.append(f"Bloco referente ao código ('{key}') atualizado")
                        dict_message['success'] = list_message

                    else:
                        tb_manage_tags = TbGtManageTagsTemplates(tb_gt_manage_tag_tem_codigo=key,
                                                                 tb_gt_manage_tag_tem_bloco=value)
                        tb_manage_tags.save()
                        list_message.append(f"Bloco referente ao código ('{key}') relacionado")
                        dict_message['success'] = list_message
            except Exception as e:
                dict_message['error'] = f"Falha ao relacionar blocos. Erro: {str(e)}"

            # List comprehension para verificar se o valor é uma lista e fazer o join
            dict_message = {chave: ', '.join(valor) if isinstance(valor, list) else valor for chave, valor in
                            dict_message.items()}

            return JsonResponse(dict_message)


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class PlanoDeCorteConsolidarLivres(View):

    def post(self, request):
        func_consolida_livres(request)
        # ALEX: MODAL DE SUCESSO PARA O FRONT.
        dict_message = {}
        dict_message['success'] = f"True"
        dict_message['error'] = f"False"

        return JsonResponse(dict_message)


class PlanoDeCorteToExcel(View):

    def post(self, request):
        path_to_save = create_path()
        area_str = request.COOKIES['Area']
        os_str = request.COOKIES['OS']
        current_rev = search_current_rev_pc(os_str, area_str)
        # Aceita tanto data-valor ('1'/'2') quanto rótulos ('LIVRE'/'CONSOLIDADO')
        canal_raw = request.POST.get('canal', '1')
        if str(canal_raw).strip().upper() in ('2', 'CONSOLIDADO'):
            canal = 'CONSOLIDADO'
        else:
            canal = 'LIVRE'
        # task = gerar_plano_de_corte_to_excel.delay(os_str, area_str, current_rev, path_to_save,info_record)
        # task = gerar_plano_de_corte_to_excel(os_str, area_str, current_rev, path_to_save, debug=True)
        # save_task_user_id(task)
        # print("chegou aqui")
        excel = gerar_plano_de_corte_to_excel(os_str, area_str, current_rev, path_to_save, None, debug=True,
                                              canal=canal)
        # print(excel)
        file = open(os.path.normpath(excel), 'rb')
        response = HttpResponse(file.read(), content_type="application/zip")
        response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(path_to_save)
        return response
        # return JsonResponse({'task_id': task.id, 'status': True, 'mensage': 'OK'})


class PlanoDeCorteRender(View):
    # volte aqui
    @verify_user(tool='A1Pro')
    def get(self, request):
        area_str = request.COOKIES['Area']
        os_str = request.COOKIES['OS']
        template_name = 'eletrica/PlanoDeCorte.html'
        rev_const = search_current_rev_pc(os_str, area_str)
        context, context1, context2 = func_context_tela_pc(os_str, area_str)
        rev_const = search_current_rev_pc(os_str, area_str)
        filtro1 = saida_filtro(os_str, area_str)
        if not rev_const is None:
            rev_const = rev_const + 1
        else:
            rev_const = 0
        list_plano_de_corte = []
        return render(request, template_name, context={'list_coils_livres': context,
                                                       'list_coils_consolidado': context1,
                                                       'lista_chave_filtro': context2,
                                                       'PlanoDeCorte': list_plano_de_corte,
                                                       'filtro': filtro1,
                                                       'RevPlanoDeCorte': [],
                                                       'last_status': '',
                                                       'ItensLixeira': [],
                                                       'ListaDeTags': [],
                                                       'LenghtItens': len([]),
                                                       'LenghtItensLixeira': len([]),
                                                       'BobinasGerais': [],
                                                       'rev_consolidado': rev_const})
        # return render(request, template_name, context)

    def post(self, request):
        path_to_save = create_path()
        os_str = request.COOKIES['OS']
        area_str = request.COOKIES['Area']
        # task = gerar_plano_cortes(os_str, area_str, path_to_save, debug=True)
        task = gerar_plano_cortes.delay(os_str, area_str, path_to_save)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id, 'status': True, 'mensage': 'OK'})


class PlanoDeCorteFilter(View):
    """
    aqui vamos filtrar as bobinas
        """

    @verify_user(tool='A1Pro')
    def post(self, request):
        try:
            import json
            data = json.loads(request.body)

            tipo_filtro = data.get('tipo_filtro')
            valor_filtro = data.get('valor_filtro')
            area_str = data.get('area')
            os_str = data.get('os')
            valor_div = data.get('teste')
            print(valor_div)
            print("testando")

            if valor_div == '1':
                cond = 'LIVRE'
                pass
            elif valor_div == '2':
                cond = 'CONSOLIDADO'
                pass
            else:
                # lógica para outros valores
                pass

            print(cond)
            # bobinas
            os_id, area_id = search_id_area_os(os_str, area_str)

            # Banco das bobinas livres
            bobinas_query = TbPlanoDeCorteArea.objects.filter(
                tb_plano_corte_id_area=area_id,
                tb_plano_corte_status=cond
            )

            # Filtro para aplicar
            if tipo_filtro == 'isolacao':
                bobinas_query = bobinas_query.filter(
                    tb_plano_corte_id_class_isol__tb_list_ci_id=valor_filtro
                )
            elif tipo_filtro == 'formacao':
                # Frontend agora envia o texto da formação (ex.: '1x1').
                # Mantemos compatibilidade: se vier um número, tratamos como PK;
                # caso contrário, filtramos pelo campo de formação (tb_plano_corte_formacao).
                valor = str(valor_filtro).strip()
                if valor.isdigit():
                    bobinas_query = bobinas_query.filter(pk=valor)
                else:
                    bobinas_query = bobinas_query.filter(tb_plano_corte_formacao__iexact=valor)
            elif tipo_filtro == 'secao':
                bobinas_query = bobinas_query.filter(
                    tb_plano_corte_id_sec__tb_sec_nc_id=valor_filtro
                )
            elif tipo_filtro == 'origem':
                # filtro de formação
                pass
            elif tipo_filtro == 'comprimento':
                # filtro de comprimento
                pass
            elif tipo_filtro == 'descricao':
                # Filtrar bobinas que possuem cabos com a descrição especificada
                bobinas_com_descricao = []
                for bobina in bobinas_query:
                    # Se valor_filtro é um ID, buscar pela PK
                    if str(valor_filtro).isdigit():
                        cabos_desc = TbPlanoDeCorteCabos.objects.filter(
                            tb_plano_corte_cabos_id_bobina=bobina.pk,
                            tb_plano_corte_cabos_id=valor_filtro
                        )
                        if cabos_desc.exists():
                            bobinas_com_descricao.append(bobina.pk)
                    else:
                        # Se valor_filtro é texto, buscar na descrição
                        cabos_desc = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=bobina.pk)
                        for cabo_desc in cabos_desc:
                            if (cabo_desc.tb_plano_corte_cabos_desc and
                                    valor_filtro and
                                    str(valor_filtro).lower().strip() in cabo_desc.tb_plano_corte_cabos_desc.lower()):
                                bobinas_com_descricao.append(bobina.pk)
                                break
                bobinas_query = bobinas_query.filter(pk__in=bobinas_com_descricao)

            # dados filtrados
            bobinas_filtradas = []
            for bobina in bobinas_query:
                # Buscar descrições dos cabos da bobina
                cabos_desc = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=bobina.pk)
                descricoes = [cabo_desc.tb_plano_corte_cabos_desc for cabo_desc in cabos_desc if
                              cabo_desc.tb_plano_corte_cabos_desc]

                bobinas_filtradas.append({
                    'id': bobina.pk,
                    'codigo': bobina.tb_plano_corte_bobina_name,

                    'comprimento': func_diff_corte(bobina),
                    'descricoes': descricoes  # Incluir as descrições dos cabos
                })

            return JsonResponse({
                'success': True,
                'bobinas_filtradas': bobinas_filtradas,
                'total': len(bobinas_filtradas),
                'filtro_aplicado': {
                    'tipo': tipo_filtro,
                    'valor': valor_filtro
                }
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)


class DownloadPlanoDeCorte(View):
    def get(self, request, dir_file):
        try:
            if not isinstance(int(dir_file), str):
                Os = request.COOKIES['OS']
                area = TbArea.objects.filter(tb_area_nome=request.COOKIES['Area'], tb_area_id_os_p__tb_os_p_num=Os)
                dir_file = download_plano_de_corte(Os, area, dir_file)
        except:
            ...

        path = f'C:\\A1fer\\htdocs\\Temp\\{dir_file}'
        with open(path, 'rb') as excel:
            response = HttpResponse(excel.read(), content_type="application/zip")
            response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(path)
            return response


class PlanoDeCorteSearchSpecCoil(View):

    def get(self, request):
        id_coil = request.GET.get('id_pk')
        spec_coil = func_search_info_for_id_coil(id_coil)
        return JsonResponse(spec_coil)


class UpdatePlanoDeCorte(View):
    def post(self, request):
        element_request = json.loads(request.POST.get('dict'))

        try:
            Os = request.COOKIES['OS']
            area = request.COOKIES['Area']
            tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=Os)

            if element_request['item'] == 'unique':
                obj_cabo = TbPlanoDeCorteCabos.objects.filter(
                    tb_plano_corte_cabos_id_bobina=element_request['id_bobina'],
                    tb_plano_corte_cabos_desc=element_request['tag_cabo'])

                if obj_cabo.exists():
                    # Busca o elemento bobina
                    obj_bobina = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id=element_request['id_bobina'])[0]

                    # Registra o histórico de exclusão do cabo
                    obj_lixeira = TbPlanoDeCorteCabosLixeira(
                        tb_plano_corte_cabos_id_bobina=obj_bobina,
                        tb_plano_corte_cabos_desc=element_request['tag_cabo'],
                        tb_plano_corte_cabos_comp=obj_cabo[0].tb_plano_corte_cabos_comp,
                        tb_plano_corte_cabos_status=obj_cabo[0].tb_plano_corte_cabos_status,
                        tb_plano_corte_cabos_rev=obj_cabo[0].tb_plano_corte_cabos_rev)
                    obj_lixeira.save()

                    # Deleta o cabo do plano de corte
                    obj_cabo.delete()

                    # Compara revisões
                    last_status = busca_ultima_revisao_do_plano(tb_area)

                    return JsonResponse({'status': last_status,
                                         'success': f"({element_request['tag_cabo']}) - removido e revisão do plano atualizada com sucesso!"})
                else:
                    # Compara revisões
                    last_status = busca_ultima_revisao_do_plano(tb_area)
                    return JsonResponse(
                        {'status': last_status, 'error': f"({element_request['tag_cabo']}) - não encontrado no banco!"})

            elif element_request['item'] == 'all':
                # Busca a bobina existente
                obj_bobina = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id=element_request['id_bobina'])

                # Deleta a bobina e todos os cabos relacionados
                obj_bobina.delete()

                # Compara revisões
                last_status = busca_ultima_revisao_do_plano(tb_area)

                return JsonResponse({'status': last_status,
                                     'success': f"({element_request['tag_cabo']}) - removida e revisão do plano atualizada com sucesso!"})

        except Exception as e:
            return JsonResponse({'error': f"Falha na exclusão do item. Erro: {str(e)}"})

    def get(self, request):
        # Pega ação, OS e Area
        action = request.GET.get('action')
        Os = request.COOKIES['OS']
        area = request.COOKIES['Area']
        tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=Os)
        rev_plan_corte = list(set([i.tb_plano_corte_rev for i in
                                   TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area[0].pk)]))

        # Verifica o tipo de atualização e executa
        task = consolida_ou_restaura_revisao_plano_de_corte.delay(action, tb_area[0].pk, rev_plan_corte)
        # task = consolida_ou_restaura_revisao_plano_de_corte(action, tb_area[0].pk, rev_plan_corte, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class MemorialCalculoPDF(View):

    def post(self, request):
        os_num = request.COOKIES['OS']
        area = request.COOKIES['Area']
        capa = upload(request.FILES.get('Capa'))
        task = convert_excel_file_to_pdf_memorial.delay(os_num, area, capa)
        # task = convert_excel_file_to_pdf_memorial(os_num, area, capa, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class GtTemplatesForca(View):
    def get(self, request, id_tipico):
        QsetForca = TbGtFilesForca.objects.get(pk=id_tipico)

        imagem_tipico = QsetForca.tb_gfsf_img_dwg
        try:
            file = open(imagem_tipico, 'rb')
            base_64_img = base64.b64encode(file.read()).decode()
        except:
            base_64_img = empty_img
        medidas = {'x_footer': QsetForca.tb_gfsf_rodape_x, 'y_footer': QsetForca.tb_gfsf_rodape_y,
                   'x_table': QsetForca.tb_gfsf_tabela_x, 'y_table': QsetForca.tb_gfsf_tabela_y,
                   'x_logo': QsetForca.tb_gfsf_logo_x, 'y_logo': QsetForca.tb_gfsf_logo_y,
                   'group_talas': id_tipico}
        return JsonResponse({'img': base_64_img, 'name_file': ospath.basename(QsetForca.tb_gfsf_dir_dwg),
                             'tipo': QsetForca.tb_gfsf_tipo, 'medidas': medidas})

    def post(self, request):
        datas_forms = loads(request.POST.get('datas_forms'))
        dwgs = upload(request.FILES.getlist(datas_forms['key_form_data']))
        list_names_files_front = datas_forms['names_files']
        list_names_files_use = []
        if ospath.isfile(dwgs):
            if ospath.basename(dwgs) in list_names_files_front:
                list_names_files_use.append(str(dwgs))
        else:
            path_win = pathlib.Path(dwgs)
            for file in path_win.iterdir():
                if os.path.basename(file) in list_names_files_front:
                    if file.is_file():
                        list_names_files_use.append(str(file))
        task = convert_dwgs_forca_in_images_and_register.delay(datas_forms, list_names_files_use)
        # task = convert_dwgs_forca_in_images_and_register(datas_forms, list_names_files_use, debug=True)
        return JsonResponse({'task_id': task.id})

    def delete(self, request, id_tipico):
        ObjForca = TbGtFilesForca.objects.get(pk=id_tipico)
        tipo = ObjForca.tb_gfsf_tipo
        name_file = ospath.basename(ObjForca.tb_gfsf_nome)
        ObjForca.delete()
        return JsonResponse({'return': f'Arquivo {name_file} de {tipo} removido!!', 'tipo': tipo})


class TemplatesBlocos(View):
    def get(self, request):
        tipo_bloco = request.GET['TIPO BLOCO']
        QsetBloco = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo=tipo_bloco)
        imagem_tipico = QsetBloco.tb_gfbt_img_dwg
        try:
            file = open(imagem_tipico, 'rb')
            base_64_img = base64.b64encode(file.read()).decode()
        except:
            base_64_img = empty_img
        medidas = {'comprimento': QsetBloco.tb_gfbt_dist_max_x, 'altura': QsetBloco.tb_gfbt_dist_max_y,
                   'insercao_x': QsetBloco.tb_gfbt_posicao_insert_x, 'insercao_y': QsetBloco.tb_gfbt_posicao_insert_y}
        return JsonResponse({'img': base_64_img, 'name_file': ospath.basename(QsetBloco.tb_gfbt_dir_dwg),
                             'medidas': medidas})

    def post(self, request):
        print()
        datas_forms = loads(request.POST.get('datas_forms'))
        dwgs = upload(request.FILES.getlist(datas_forms['key_form_data']))
        list_names_files_front = datas_forms['names_files']
        list_names_files_use = []
        if ospath.isfile(dwgs):
            if ospath.basename(dwgs) in list_names_files_front:
                list_names_files_use.append(str(dwgs))
        else:
            path_win = pathlib.Path(dwgs)
            for file in path_win.iterdir():
                if os.path.basename(file) in list_names_files_front:
                    if file.is_file():
                        list_names_files_use.append(str(file))
        # task = convert_dwgs_blocos_in_images_and_register(datas_forms, list_names_files_use, debug=True)
        task = convert_dwgs_blocos_in_images_and_register.delay(datas_forms, list_names_files_use)
        return JsonResponse({'task_id': task.id})


class StatusBlocos(View):
    def get(self, request):
        lista_blocos = []
        for QsetBloco in TbGtFilesBlocosTipicos.objects.all():
            lista_blocos.append(QsetBloco.tb_gfbt_tipo)
        return JsonResponse({'LISTA CADASTRADOS': lista_blocos})


class DeleteTalasChumbs(View):

    def get(self, request):
        datas_front = loads(request.GET.get('datas_front'))
        queryset_del = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_id__in=datas_front['arrayIds'])
        names = [os.path.basename(ObjTalaChumbs.tb_gt_ftc_dir_dwg) for ObjTalaChumbs in queryset_del]
        queryset_del.delete()
        return JsonResponse({'return': f"Removidos: {', '.join(names)}"})


class ListaMateriaisPlanoDeCorte(View):

    def get(self, request):
        os_num = request.COOKIES['OS']
        area = request.COOKIES['Area']
        task = export_list_material_plano_de_corte.delay(os_num, area)
        # task = export_list_material_plano_de_corte(os_num, area, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class GerenciarTalasChumbsOs(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        len_talas = len(TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='TALAS'))
        len_chumbs = len(TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='CHUMBADORES'))
        len_band_elet = len(TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='BAND_ELET'))
        return render(request, 'eletrica/GerenciarTalasChumbsOs.html',
                      context={'len_talas': len_talas, 'len_chumbs': len_chumbs, 'len_band_elet': len_band_elet})

    def post(self, request):
        list_talas_in_os = loads(request.POST.get('talas_in_os'))
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        search_talas_in_os = TbGtTalasOs.objects.filter(tb_gt_t_os_id_os=ObjOs)
        if search_talas_in_os:
            for ObjTalaOs in search_talas_in_os:
                ObjTalaOs.delete()
        for id_tala in list_talas_in_os:
            ObjTala = TbGtFilesTalasChumb.objects.get(pk=id_tala)
            NewObjTalaOs = TbGtTalasOs(tb_gt_t_os_id_os=ObjOs, tb_gt_t_os_id_tala=ObjTala)
            NewObjTalaOs.save()
        return JsonResponse({'return': f'Talas Marcadas na OS: {ObjOs.tb_os_p_num}!!!'})


class GTalasAllTalas(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        AllTalas = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='TALAS')
        dict_return = {}
        for ObjTala in AllTalas:
            exists_in_os = False
            search_obj_tala_os = TbGtTalasOs.objects.filter(tb_gt_t_os_id_os=ObjOs, tb_gt_t_os_id_tala=ObjTala)
            if search_obj_tala_os:
                exists_in_os = True
            dict_return[ObjTala.pk] = {'name_file': ospath.basename(ObjTala.tb_gt_ftc_dir_dwg), 'check': exists_in_os}
        return JsonResponse({'return': dict_return})


class RenderDwgImageTalas(View):

    def get(self, request, id_tala):
        ObjTalaChumbs = TbGtFilesTalasChumb.objects.get(pk=id_tala)
        try:
            file = open(ObjTalaChumbs.tb_gt_ftc_img_dwg, 'rb')
            base_64_img = base64.b64encode(file.read()).decode()
        except:
            base_64_img = empty_img
        return JsonResponse({'img': base_64_img})


class GChumbsAllChumbs(View):

    def get(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        chumbs_groups = order_chumbs_per_groups(ObjOs)
        band_elet_groups = order_chumbs_per_groups(ObjOs, type_chumb='BAND_ELET')
        return JsonResponse({'chumbs_groups': chumbs_groups, 'bnad_elet_groups': band_elet_groups})

    def post(self, request):
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        list_id_chumbs = loads(request.POST.get('chumbs_checked'))
        type_chumbs = loads(request.POST.get('type_chumb'))
        if type_chumbs == 'chumbs':
            search_chumbs_in_os = TbGtChumbsOs.objects.filter(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_type='CHUMBADORES')
        else:
            search_chumbs_in_os = TbGtChumbsOs.objects.filter(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_type='BAND_ELET')
        for ObjChumbOs in search_chumbs_in_os:
            ObjChumbOs.delete()
        for id_chumbs in list_id_chumbs:
            ObjFileChumb = TbGtFilesTalasChumb.objects.get(pk=id_chumbs)
            if type_chumbs == 'chumbs':
                NewObjChumbOs = TbGtChumbsOs(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_id_chumb=ObjFileChumb,
                                             tb_gt_c_os_type='CHUMBADORES')
            else:
                NewObjChumbOs = TbGtChumbsOs(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_id_chumb=ObjFileChumb,
                                             tb_gt_c_os_type='BAND_ELET')
            NewObjChumbOs.save()
        return JsonResponse({'return': F'Chumbadores marcados na OS: {ObjOs.tb_os_p_num}'})


class DownloadBookPDF(View):

    def get(self, request, task_id):
        path = TaskResult.objects.get(task_id=task_id).result.replace('"', '')
        file = open(os.path.normpath(path), 'rb')
        return FileResponse(file, content_type='application/zip')


class MemorialCalculoExcel(View):

    def post(self, request):
        os_num = request.COOKIES['OS']
        area = request.COOKIES['Area']

        task = gera_book_excel_memorial.delay(os_num, area)
        # task = gera_book_excel_memorial(os_num, area, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})

    def get(self, request, task_id):
        path = TaskResult.objects.get(task_id=task_id).result.replace('"', '')
        file = open(os.path.normpath(path), 'rb')
        return FileResponse(file, content_type='application/zip')


class ListaMotores(View):

    def post(self, request):
        os_num = request.COOKIES['OS']
        list_files = []
        task = export_lista_motores.delay(os_num)
        # task = export_lista_motores(os_num, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


def dash_app(request):
    return render(request, 'antedeguemon.html')





class LastRev(View):

    def get(self, request):
        os_num = request.COOKIES['OS']
        area = request.COOKIES['Area']
        ob_os = TbOsProjeto.objects.get(tb_os_p_num=os_num)
        ob_area = TbArea.objects.get(tb_area_id_os_p=ob_os, tb_area_nome=area)
        rev = select_last_rev_lista_cabos(ob_os, ob_area)
        return JsonResponse({'rev': rev})


class materiais_tipicos(View):
    def get(self, request):
        # -----------ENDEREÇO DE ARQUIVOS CAD ------------
        # endereco_blocos = 'U:\GERAR TIPICOS\GERENCIAR TIPICOS\BLOCOS'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMAZENAR BLOCOS CADASTRADOS EM "GERENCIAR TÍPICOS"  ### tarja CANCELADO, linha MATERIAIS, LOGO, .. U:/cad test
        # endereco_chumbadores = 'U:\GERAR TIPICOS\GERENCIAR TIPICOS\CHUMBADORES'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMAZENAR TEMPLATES DE CHUMBADORES EM "GERENCIAR TÍPICOS"   U:/FWS/DT-CHUMBADORES
        # endereco_caderno = 'U:\GERAR TIPICOS\CADERNO'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMEZENAR CADERNO DE TÍPICO QUE ESTÁ SENDO GERADO   U:/cad test/Nova pasta
        # ------------------------------------------------

        print('haha')

        return HttpResponse("A view materiais_tipicos foi acessada com sucesso!")


class CaminhoTeste(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template = 'eletrica/HTMLTESTE.html'
        return render(request, template)


class GerarDiagramaInterligacao(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/GerarDiagramaInterligacao.html')

    def post(self, request):
        pass


class ExibeFuncoesDiagramaInterligacao(View):
    def get(self, request):
        OSA1Pro = request.GET['OSA1PRO']
        os_id = TbOsProjeto.objects.get(tb_os_p_num=OSA1Pro).pk
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_os=os_id)
        lista_funcao_ids = [celula.pk for celula in qs_funcao_os]
        qs_funcao_os = TbLigacao.objects.filter(tb_lig_id_fos__in=lista_funcao_ids)
        lista_funcao_geral = [celula.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome for celula in qs_funcao_os]
        lista_funcao_geral = list(set(lista_funcao_geral))
        return JsonResponse({'FUNCOES': lista_funcao_geral})

    def post(self, request):
        try:
            dict_request = json.loads(request.POST.get('data'))

            # Criar o DataFrame a partir do dicionário
            df = pd.DataFrame(dict_request['TABELA'])

            # Criar a nova linha mesclando as duas primeiras linhas
            nova_linha = [f"{df.iloc[0, i]} {df.iloc[1, i]}" for i in range(len(df.columns))]

            # Remover as duas primeiras linhas do DataFrame
            df = df.drop(index=[0, 1])

            # Adicionar a nova linha no início do DataFrame
            df.loc[-1] = nova_linha
            df.index = df.index + 1  # Ajusta os índices
            df = df.sort_index()  # Reordena os índices

            # Definir a nova linha como o cabeçalho das colunas
            df.columns = df.iloc[0]
            df = df.drop(df.index[0])

            # Iterar sobre cada linha do DataFrame a partir da segunda linha

            id_os = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk

            qs_funcao_geral = TbFuncaoGeral.objects.get(tb_fg_nome=dict_request['FUNCAO']).tb_fg_id
            id_funcao_os = TbFuncaoOs.objects.get(tb_fos_id_fg=qs_funcao_geral, tb_fos_id_os=id_os)

            QuerySetExistenciaCadastro = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao=id_funcao_os,
                                                                                    tb_dim_borne_formacao=dict_request[
                                                                                        'FORMACAO']).first()
            if QuerySetExistenciaCadastro:
                TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao=id_funcao_os).delete()

            for index, row in df.iterrows():
                if row['ORIGEM BORNES'] not in [None, ''] and row['ORIGEM VEIAS'] not in [None, '']:
                    QuerySetSalvarBornes = TbDiagramaInterligacaoBorne(tb_dim_borne_funcao=id_funcao_os,
                                                                       tb_dim_borne_tipo='ORIGEM',
                                                                       tb_dim_borne_regua=row['ORIGEM RÉGUA'],
                                                                       tb_dim_borne_nome=row['ORIGEM BORNES'],
                                                                       tb_dim_borne_cor=row['ORIGEM VEIAS'],
                                                                       tb_dim_borne_formacao=dict_request['FORMACAO'])
                    QuerySetSalvarBornes.save()

                if row['DESTINO BORNES'] not in [None, ''] and row['DESTINO VEIAS'] not in [None, '']:
                    QuerySetSalvarBornes = TbDiagramaInterligacaoBorne(tb_dim_borne_funcao=id_funcao_os,
                                                                       tb_dim_borne_tipo='DESTINO',
                                                                       tb_dim_borne_regua=row['DESTINO RÉGUA'],
                                                                       tb_dim_borne_nome=row['DESTINO BORNES'],
                                                                       tb_dim_borne_cor=row['DESTINO VEIAS'],
                                                                       tb_dim_borne_formacao=dict_request['FORMACAO'])
                    QuerySetSalvarBornes.save()

            return JsonResponse({'STATUS': 'success', 'MESSAGE': 'Bornes salvos com sucesso!'})
        except Exception as e:
            print(e)
            return JsonResponse({'STATUS': 'error', 'MESSAGE': 'Erro ao salvar bornes'})


class InfosBorneDiagramaInterligacao(View):
    def get(self, request):

        OSA1Pro = request.GET['OSA1PRO']
        fg_nome = request.GET['FUNCAO']
        formacao_selecionada = request.GET['FORMACAO SELECIONADA']

        id_os = TbOsProjeto.objects.get(tb_os_p_num=OSA1Pro).pk
        qs_funcao_geral = TbFuncaoGeral.objects.get(tb_fg_nome=fg_nome)
        descricao_funcao = qs_funcao_geral.tb_fg_tipo
        id_funcao_geral = qs_funcao_geral.pk
        qs_funcao_os = TbFuncaoOs.objects.get(tb_fos_id_fg=id_funcao_geral, tb_fos_id_os=id_os).pk
        qs_cadastros_bornes = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao=qs_funcao_os)

        #############################################################
        ids_area = [celula.pk for celula in TbArea.objects.filter(tb_area_id_os_p=id_os)]
        qs_ligacao = TbLigacao.objects.filter(tb_lig_id_fos=qs_funcao_os)
        lig_id = [celula.tb_lig_id for celula in qs_ligacao]
        qs_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=lig_id)
        cabos_id = [celula.tb_lista_cabos_id for celula in qs_lista_cabos]
        qs_lista_cabos_tags = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=cabos_id)
        form_cabo = [{
                         f'{celula.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome}': f'{celula.tb_lc_tags_form_cabo}'}
                     for celula in qs_lista_cabos_tags]
        cabos_tag = [celula.tb_lc_tags_tag_cabo for celula in qs_lista_cabos_tags]

        valores_lista = [list(d.values())[0] for d in form_cabo]
        primeiro_valor = list(set(valores_lista))

        if len(primeiro_valor) > 1 and formacao_selecionada == '---':
            # if formacao_selecionada == '---':
            todas_formacoes = ', '.join(primeiro_valor[:-1]) + ' e ' + primeiro_valor[-1]
            return JsonResponse({'DESCRICAO': descricao_funcao,
                                 'FORMACAO': todas_formacoes,
                                 'TABELA':
                                     [
                                         ['ORIGEM', 'ORIGEM', 'ORIGEM', 'DESTINO', 'DESTINO', 'DESTINO'],
                                         ['RÉGUA', 'BORNES', 'VEIAS', 'RÉGUA', 'BORNES', 'VEIAS'],
                                         ['', '', '', '', '', '']
                                     ],
                                 'POSSIBILIDADES': primeiro_valor})

        if len(primeiro_valor) > 1:
            comparacao = formacao_selecionada
        else:
            comparacao = primeiro_valor[0]
        qs_cadastros_bornes = qs_cadastros_bornes.filter(tb_dim_borne_formacao=comparacao)

        #############################################################

        # COR DO CABO
        ids_formacao_cabo = [celula.pk for celula in
                             TbPlanoDeCorteArea.objects.filter(tb_plano_corte_formacao=comparacao,
                                                               tb_plano_corte_id_area__in=ids_area)]
        QsetPlanoCorte = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_desc__in=cabos_tag,
                                                            tb_plano_corte_cabos_id_bobina__in=ids_formacao_cabo)
        codigos_materiais = [celula.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_bobina.tb_bobinas_coda1 for celula
                             in
                             QsetPlanoCorte]
        codigos_materiais = list(set(codigos_materiais))
        lista_cores = []
        for material in codigos_materiais:
            cor = get_colors_cables_a1mat(material)
            lista_cores.append(cor)

        lista_cores = converter_lista_de_textos(lista_cores)
        lista_cores = ordenar_lista_e_mover_vd(lista_cores)

        lista_cores = list(set(lista_cores))

        ##############################################################

        colunas = ['REGUA ORIGEM', 'BORNE ORIGEM', 'VEIA ORIGEM', 'REGUA DESTINO', 'BORNE DESTINO', 'VEIA DESTINO']
        df = pd.DataFrame(columns=colunas)
        if len(qs_cadastros_bornes) == 0:
            cabos_id = [celula.tb_lc_tags_tag_cabo for celula in qs_lista_cabos_tags]
        linha_origem = 0
        linha_destino = 0
        for borne in qs_cadastros_bornes:
            if borne.tb_dim_borne_tipo == 'ORIGEM':
                df.loc[linha_origem, 'REGUA ORIGEM'] = borne.tb_dim_borne_regua
                df.loc[linha_origem, 'BORNE ORIGEM'] = borne.tb_dim_borne_nome
                df.loc[linha_origem, 'VEIA ORIGEM'] = borne.tb_dim_borne_cor
                linha_origem = linha_origem + 1
            if borne.tb_dim_borne_tipo == 'DESTINO':
                df.loc[linha_destino, 'REGUA DESTINO'] = borne.tb_dim_borne_regua
                df.loc[linha_destino, 'BORNE DESTINO'] = borne.tb_dim_borne_nome
                df.loc[linha_destino, 'VEIA DESTINO'] = borne.tb_dim_borne_cor
                linha_destino = linha_destino + 1
        indice = [['ORIGEM', 'ORIGEM', 'ORIGEM', 'DESTINO', 'DESTINO', 'DESTINO'],
                  ['RÉGUA', 'BORNES', 'VEIAS', 'RÉGUA', 'BORNES', 'VEIAS']]
        df = df.fillna('')
        lista = df.values.tolist()
        if not qs_cadastros_bornes.first():
            if len(primeiro_valor) > 1:
                comparacao = formacao_selecionada
            else:
                comparacao = primeiro_valor[0]
            if comparacao.endswith('+ sh'):
                if '1 x 3' in comparacao:
                    qte = 4
                elif comparacao.lower().startswith('2p'):
                    qte = 3
                elif comparacao.lower().startswith('4p'):
                    qte = 5
                else:
                    # Aqui pegamos o dígito antes do 'P' e somamos 1
                    qte = int(comparacao[0]) + 1
            else:
                # Caso geral, pegamos o último dígito da string
                qte = int(comparacao[-1])
            if len(lista_cores) != 0:
                for i in range(len(lista_cores)):
                    lista.append(['', '', lista_cores[i], '', '', lista_cores[i]])
            else:
                for i in range(qte):
                    lista.append(['', '', '', '', '', ''])
        lista = indice + lista
        return JsonResponse(
            {'DESCRICAO': descricao_funcao, 'FORMACAO': primeiro_valor, 'TABELA': lista, 'POSSIBILIDADES': []})


class IntegracaoComos(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/IntegracaoComos.html')

    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_request'))
        rotina_exportacao_comos()
        export_to_comos(dict_request['OSA1PRO'])
        return JsonResponse({'STATUS': 'success', 'MESSAGE': 'Dados enviados para o Comos!'})


class ComparaClassesIntegracaoComos(View):
    def get(self, request):
        os = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        dict_request = importa_devices_motor(os, area)
        # dict_request = {'20-4300-517': {'STATUS COMOS': True, 'POTÊNCIA COMOS': '30kW', 'VELOCIDADE COMOS': '1800', 'STATUS A1PRO': True, 'POTÊNCIA A1PRO': '40kW', 'VELOCIDADE A1PRO': '1800'},
        #                '20-4300-521': {'STATUS COMOS': False, 'STATUS A1PRO': True, 'POTÊNCIA A1PRO': '30kW', 'VELOCIDADE A1PRO': '1800'},
        #                '20-4300-519': {'STATUS COMOS': True, 'POTÊNCIA COMOS': '30kW', 'VELOCIDADE COMOS': '1800', 'STATUS A1PRO': True, 'POTÊNCIA A1PRO': '40kW', 'VELOCIDADE A1PRO': '1800'}}
        return JsonResponse(dict_request)


class AtualizaPosicoesA1ProComos(View):
    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_request'))
        salva_novas_posicoes(dict_request['OSA1PRO'])
        return JsonResponse({'STATUS': 'success', 'MESSAGE': 'Posições do Comos inseridas no A1Pro'})


class IntegracaoCalcCabos(View):
    def get(self, request):
        return render(request, 'eletrica/IntegracaoCalcCabos.html')

    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_request'))
        dados = dict_request['WORKSHEET']
        df = pd.DataFrame(dados[1:], columns=dados[0])
        df = df.iloc[1:].reset_index(drop=True)
        new_column_names = ['TAG MOTOR', 'STATUS CALC CABOS', 'CORRENTE CALC CABOS', 'DISTÂNCIA CALC CABOS',
                            'TIPO PARTIDA CALC CABOS', 'STATUS A1PRO', 'CORRENTE A1PRO', 'DISTÂNCIA A1PRO',
                            'TIPO PARTIDA A1PRO']
        df.columns = new_column_names

        os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk
        for index, row in df.iterrows():
            tag_motor = row['TAG MOTOR']  # Valor da primeira coluna
            try:
                id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id)
                ########## busca corrente A1PRO ##########
                corrente_a1pro = id_eqp.tb_eq_ele_corrente
                id_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp.pk).first().pk
                QsRota = TbRotaPdms.objects.get(tb_r_pdms_id_lig=id_ligacao)
                ########## busca distância A1PRO ##########
                if QsRota.tb_r_pdms_dist_manual_checked == 1:
                    distancia_a1pro = QsRota.tb_r_pdms_dist_manual
                else:
                    distancia_a1pro = QsRota.tb_r_pdms_dist_rota
                ########## busca tipo de partida A1PRO ########
                try:
                    tipo_partida_a1pro = TbInfoMotor.objects.get(
                        tb_info_motor_id_eq_ele=id_eqp.pk).tb_info_motor_id_tp.tb_tp_tipo
                except:
                    tipo_partida_a1pro = ''
                # if corrente_a1pro != row['CORRENTE A1PRO'] or distancia_a1pro != row['DISTÂNCIA A1PRO'] or tipo_partida_a1pro != row['TIPO PARTIDA A1PRO']:
                #    print()
                # create_tags_with_method_calc_cc(QsLigacao, {})
            except:
                continue
            # col2_value = row['NewCol2']  # Valor da segunda coluna


class ComparaA1ProCalcCabos(View):
    def get(self, request):
        os = request.GET['OSA1PRO']
        area = request.GET['AREAA1PRO']
        try:
            dicionario_mesclado = comparacao_calc_cabos_a1pro(os, area)
        except Exception as e:
            print()
        return JsonResponse(dicionario_mesclado)


def get_os_area(request):
    os_numb = request.COOKIES['OS']
    area_numb = request.COOKIES['Area']
    return JsonResponse({'os': f'{os_numb}', 'area': f'{area_numb}'})

class GeraDiagInter(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template_name = 'eletrica/GeraDiagInter.html'
        lista_context_paineis = function_context_tela_inicial_din(request)
        context = {'lista_mo_pn': lista_context_paineis['MO PN'], 'lista_pna': lista_context_paineis['PNA']}
        return render(request, template_name, context)


class ListaNaoConsolidada(View):

    def get(self, request):
        os_id = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS']).pk
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=request.COOKIES['Area'])
        lista_context_diferencas = funcao_confere_aplicacoes(os_id, area_id)
        return JsonResponse({'LISTA': lista_context_diferencas})


class ShowDestinos(View):

    def get(self, request):
        list_paineis_destiny = viewfunc_show_destiny(request)
        print()
        return JsonResponse({'list_destiny': list_paineis_destiny})


class SalvarCabecalhoForca(View):

    def post(self, request):
        function_update_cabecalho(request)
        return JsonResponse({'STATUS': 'success', 'MESSAGE': 'Dados de cabeçalho salvos com sucesso!'})

    def get(self, request):
        valores_campos = function_show_cabecalho(request)
        return JsonResponse(valores_campos)


class PainelDiagInter(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template_name = 'eletrica/PainelDiagInter.html'
        lista_context = function_context_tela_dados_din(request)
        context = {'OS': request.COOKIES['OS'],
                   'list_names_access': lista_context[0],
                   'list_names_access_os': lista_context[1],
                   'list_names_acess_check': lista_context[2],
                   'lista_names_funcao_os_mo': lista_context[3],
                   'lista_names_funcao_os_pn': lista_context[4],
                   'lista_fos_name': lista_context[5],
                   'lista_names_funcao_os_sig_pn': lista_context[6][0],
                   'lista_names_funcao_os_sig_mo': lista_context[6][1],
                   'lista_names_sinal_check': lista_context[7],
                   'lista_names_templates': lista_context[8],
                   'lista_names_templates_std': lista_context[9],
                   'lista_names_templates_geral': lista_context[10],
                   'lista_painel_origem_pn': lista_context[11],
                   'lista_painel_origem_pna': lista_context[12],
                   'list_notes': lista_context[13],
                   'list_note_os': lista_context[14]}
        return render(request, template_name, context)

    def post(self, request):

        # Hint: Desencapsular request dentro da view quando o proposito da classe é enfileirar via celery.
        file_dwg = upload(request.FILES.get('FileAcessorio'))
        os = json.loads(request.POST.get('OS'))
        obj_os = TbOsProjeto.objects.filter(tb_os_p_num=os).first()
        name_std = json.loads(request.POST.get('acessorios_nome_padrao'))
        obj_name_std = TbAcessoriosNamesStandard.objects.filter(tb_ac_name_std=name_std).first()
        name_os = json.loads(request.POST.get('acessorios_nome_os'))
        obj_name_os = TbAcessorios.objects.filter(tb_acess_nome=name_os).first()
        y_delta = json.loads(request.POST.get('Y'))
        x_delta = json.loads(request.POST.get('X'))

        list_msg_front = function_update_acess_dwg(file_dwg, os, obj_os, name_std, obj_name_std, obj_name_os, y_delta,
                                                   x_delta)
        if not list_msg_front:
            # Feature que da liberdade de que o import seja feito de qualquer forma.
            # task = dwg_explode_purge_save_cad(way_dwg_block_geral + os + '\\' + name_std, debug=True)
            # save_task_user_id(task)
            # return JsonResponse({'STATUS': list_msg_front, 'task_id': task.id})
            return JsonResponse({'STATUS': list_msg_front})
        else:
            return JsonResponse({'STATUS': list_msg_front})


class SaveOrDeleteNotesCards(View):

    def post(self, request):
        x = request.POST.get('type')
        if request.POST.get('type') == 'geral_os':
            msg = viewfunc_update_cards(request)
        elif request.POST.get('type') == 'standard':
            msg = viewfunc_update_cards_os(request)
        return JsonResponse({"message": msg}, status=200)


class SaveOrDeleteNotesCardsStandard(View):

    def post(self, request):
        msg = viewfunc_update_cards(request)
        return JsonResponse({"message": msg}, status=200)


class PainelEquipamento(View):

    def get(self, request):
        dict_info_func = function_equipamento_dia_inter(request)
        return JsonResponse(dict_info_func)

    def post(self, request):
        list_msg_front = function_update_equip_dwg(request)
        return JsonResponse({'STATUS': list_msg_front})


class PainelSinais(View):

    def post(self, request):
        list_msg_front = function_update_sinal_dwg(request)
        return JsonResponse({'STATUS': list_msg_front})


class PainelTemplate(View):

    def post(self, request):
        list_msg_front = function_update_template_dwg(request)
        return JsonResponse({'STATUS': list_msg_front})


class DeleteAcessorioOs(View):

    def post(self, request):
        function_delete_acessorio_dwg(request)
        return JsonResponse({"message": "Acessório atualizado com sucesso!"}, status=200)


class DeleteEquipOs(View):

    def post(self, request):
        function_delete_equip_dwg(request)
        return JsonResponse({"message": "Acessório atualizado com sucesso!"}, status=200)


class DeleteSinaisOs(View):

    def post(self, request):
        function_delete_sig_dwg(request)
        return JsonResponse({"message": "Acessório atualizado com sucesso!"}, status=200)


class DeleteTemplateOs(View):

    def post(self, request):
        function_delete_template_dwg(request)
        return JsonResponse({"message": "Acessório atualizado com sucesso!"}, status=200)


class DeleteTemplateGeralOs(View):

    def post(self, request):
        function_delete_template_geral_dwg(request)
        return JsonResponse({"message": "Acessório atualizado com sucesso!"}, status=200)


class ViewImgDwgDiagramInter(View):

    def get(self, request):
        dwg_acess_base64 = function_call_img_dwg(request)
        return JsonResponse({'img': dwg_acess_base64})


class PainelTemplateGeral(View):

    def post(self, request):
        list_msg_front = function_update_template_geral_dwg(request)
        return JsonResponse({'STATUS': list_msg_front})


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class GerenciamentoTemplatesExcel(View):
    @verify_user(tool='A1Pro')
    def get(self, request):
        return render(request, 'eletrica/PainelDiagInter.html', )


class DadosDocumentosListaCabos(View):
    def get(self, request):
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        result = {
            "num_doc_a1": '',
            "num_doc_cliente": '',
            "num_rev_a1": '',
            "num_rev_cliente": '',
            "tb_ddlc_path_capa": False,
            "tb_ddlc_path_templates": False,
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        objdoc = TbDadosDocumentosListaCabos.objects.filter(tb_ddlc_id_area=ObjArea)

        if objdoc.exists():
            objdoc = objdoc.first()
            result["num_doc_a1"] = objdoc.tb_ddlc_n_doc_a1
            result["num_doc_cliente"] = objdoc.tb_ddlc_n_doc_cliente
            result["num_rev_a1"] = objdoc.tb_ddlc_n_rev_a1
            result["num_rev_cliente"] = objdoc.tb_ddlc_n_rev_cliente
            result["tb_ddlc_path_capa"] = True if objdoc.tb_ddlc_path_capa else False
            result["tb_ddlc_path_templates"] = True if objdoc.tb_ddlc_path_templates else False

        return JsonResponse({'data': result})

    def post(self, request):
        n_doc_a1 = request.POST.get("n_doc_a1")
        n_doc_cliente = request.POST.get("n_doc_cliente")
        n_rev_a1 = request.POST.get("n_rev_a1")
        n_rev_cliente = request.POST.get("n_rev_cliente")
        capa_file = upload(request.FILES.get("capa_file"))
        template_file = upload(request.FILES.get("template_file"))
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        path_file_capa = None
        path_file_template = None
        if capa_file:
            dir_templates_capa = dir_dados_documentos_lista_cabos + rf'\{osNum}\template'
            path_file_capa = create_or_update_file(capa_file, dir_templates_capa)
        if template_file:
            dir_templates = dir_dados_documentos_lista_cabos + rf'\{osNum}\capa'
            path_file_template = create_or_update_file(template_file, dir_templates)

        obj_doc_info = TbDadosDocumentosListaCabos.objects.filter(tb_ddlc_id_area=ObjArea)
        if obj_doc_info.exists():

            obj_doc_info = obj_doc_info.first()
            obj_doc_info.tb_ddlc_n_doc_a1 = n_doc_a1
            obj_doc_info.tb_ddlc_n_doc_cliente = n_doc_cliente
            obj_doc_info.tb_ddlc_n_rev_a1 = n_rev_a1
            obj_doc_info.tb_ddlc_n_rev_cliente = n_rev_cliente
            obj_doc_info.tb_ddlc_path_capa = path_file_capa
            obj_doc_info.tb_ddlc_path_templates = path_file_template
            obj_doc_info.save()
        else:
            # Save data to the database
            obj_doc_info = TbDadosDocumentosListaCabos.objects.create(
                tb_ddlc_n_doc_a1=n_doc_a1,
                tb_ddlc_id_area=ObjArea,
                tb_ddlc_n_doc_cliente=n_doc_cliente,
                tb_ddlc_n_rev_a1=n_rev_a1,
                tb_ddlc_n_rev_cliente=n_rev_cliente,
                tb_ddlc_path_capa=path_file_capa,
                tb_ddlc_path_templates=path_file_template,
            )
            obj_doc_info.save()

        return JsonResponse({"message": "Data saved successfully!"}, status=200)


class DadosDocumentosListaMaterial(View):
    def get(self, request):
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        doc_num = request.GET.get('num_doc')
        result = {
            "num_doc_a1": '',
            "num_doc_cliente": '',
            "num_rev_a1": '',
            "num_rev_cliente": '',
            "tb_ddlc_path_capa": False,
            "tb_ddlc_path_templates": False,
            "tb_ddlc_path_templates_abas": False,
        }
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        objdoc = TbDadosDocumentosListaMaterial.objects.filter(tb_ddlm_id_area=ObjArea, tb_ddlm_n_doc_a1=doc_num)

        if objdoc.exists():
            objdoc = objdoc.first()
            result["num_doc_a1"] = objdoc.tb_ddlm_id
            result["num_doc_cliente"] = objdoc.tb_ddlm_n_doc_cliente
            result["num_rev_a1"] = objdoc.tb_ddlm_n_rev_a1
            result["num_rev_cliente"] = objdoc.tb_ddlm_n_rev_cliente
            result["tb_ddlc_path_capa"] = True if objdoc.tb_ddlm_path_capa else False
            result["tb_ddlc_path_templates"] = True if objdoc.tb_ddlm_path_templates else False
            result["tb_ddlc_path_templates_abas"] = True if objdoc.tb_ddlm_path_templates_abas else False

        return JsonResponse({'data': result})

    def post(self, request):
        n_doc_a1 = request.POST.get("n_doc_a1")
        n_doc_cliente = request.POST.get("n_doc_cliente")
        n_rev_a1 = request.POST.get("n_rev_a1")
        n_rev_cliente = request.POST.get("n_rev_cliente")
        capa_file = upload(request.FILES.get("capa_file"))
        template_file = upload(request.FILES.get("template_file"))
        template_file_abas = upload(request.FILES.get("template_file_abas"))
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        path_file_capa = None
        path_file_template = None
        path_file_template_abas = None
        if capa_file:
            dir_templates_capa = dir_dados_documentos_lista_material + rf'\{osNum}\capa'
            path_file_capa = create_or_update_file(capa_file, dir_templates_capa)
        if template_file:
            dir_templates = dir_dados_documentos_lista_material + rf'\{osNum}\template'
            path_file_template = create_or_update_file(template_file, dir_templates)
        if template_file_abas:
            dir_templates_abas = dir_dados_documentos_lista_material + rf'\{osNum}\template_abas'
            path_file_template_abas = create_or_update_file(template_file, dir_templates_abas)

        obj_doc_info = TbDadosDocumentosListaMaterial.objects.filter(tb_ddlm_id_area=ObjArea, tb_ddlm_n_doc_a1=n_doc_a1)
        if obj_doc_info.exists():

            obj_doc_info = obj_doc_info.first()
            obj_doc_info.tb_ddlm_n_doc_a1 = n_doc_a1
            obj_doc_info.tb_ddlm_n_doc_cliente = n_doc_cliente
            obj_doc_info.tb_ddlm_n_rev_a1 = n_rev_a1
            obj_doc_info.tb_ddlm_n_rev_cliente = n_rev_cliente
            obj_doc_info.tb_ddlm_path_capa = path_file_capa
            obj_doc_info.tb_ddlm_path_templates = path_file_template
            obj_doc_info.tb_ddlm_path_templates_abas = path_file_template_abas
            obj_doc_info.save()
        else:
            # Save data to the database
            obj_doc_info = TbDadosDocumentosListaMaterial.objects.create(
                tb_ddlm_n_doc_a1=n_doc_a1,
                tb_ddlm_id_area=ObjArea,
                tb_ddlm_n_doc_cliente=n_doc_cliente,
                tb_ddlm_n_rev_a1=n_rev_a1,
                tb_ddlm_n_rev_cliente=n_rev_cliente,
                tb_ddlm_path_capa=path_file_capa,
                tb_ddlm_path_templates=path_file_template,
                tb_ddlm_path_templates_abas=path_file_template_abas,
            )
            obj_doc_info.save()

        return JsonResponse({"message": "Data saved successfully!"}, status=200)


def create_or_update_file(path_area_file, file_path):
    if os.path.isdir(file_path):
        for dr in os.listdir(file_path):
            os.remove(file_path + '\\' + dr)
    else:
        os.makedirs(file_path)

    shutil.copy2(path_area_file, file_path)
    return file_path + '\\' + str(path_area_file).split('\\')[-1]


class DataListInOs(View):

    def get(self, request):
        return JsonResponse({'datasReturn': [{'name': str(os.tb_os_p_num), 'id': str(os.tb_os_p_num)}
                                             for os in TbOsProjeto.objects.filter(tb_os_p_finish_proj=False)]})


class Paineis(View):
    def get(self, request, os_num):
        list_paineis = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p__tb_os_p_num=os_num,
                                                     tb_eq_ele_tipo__startswith='PN')
        list_paineis = [(i.tb_eq_ele_id, i.tb_eq_ele_tag) for i in list_paineis]
        return JsonResponse({'data': list_paineis})


class Gavetas(View):
    def get(self, request, id_painel, id_cub):
        all_datas_with_lig = {}
        obj_gav = {}
        index = 0  # index de cada objeto no dict
        list_equips = find_equips_in_painel(id_painel, id_cub)
        gavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_id=id_painel,
                                    tb_gav_id_cub=id_cub)  # pesq de todas gavetas do painel

        for gav in gavs:
            carga = 0  # inicia no 0
            search_carga_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)  # pesquisa primeiro em origem
            if search_carga_orig:
                carga = 1
            else:
                search_carga_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)  # se n encontrou pega no destino
                if search_carga_dest:
                    carga = 1
                else:  # se não achou continua 0
                    carga = 0
            obj_gav['tb_gav_id'] = gav.tb_gav_id
            obj_gav['tb_gav_id_cub'] = gav.tb_gav_id_cub.tb_cub_nome
            obj_gav['tb_gav_nome'] = gav.tb_gav_nome
            obj_gav['tb_gav_reserve'] = gav.tb_gav_reserve
            obj_gav['carga'] = carga
            all_datas_with_lig[index] = obj_gav
            obj_gav = {}
            index += 1
        return JsonResponse({'data': all_datas_with_lig, 'list_equips': list_equips})


class Cubiculos(View):

    def get(self, request, id_painel):
        cubs = TbCub.objects.filter(tb_cub_id_eq_ele__pk=id_painel)
        list_cubs = [(i.tb_cub_id, i.tb_cub_nome) for i in cubs]
        list_equips = find_equips_in_painel(id_painel)
        return JsonResponse({'data': list_cubs, 'list_equips': list_equips})


class GavReserve(View):

    def post(self, request, id_painel, id_gav):
        gav = TbGav.objects.get(pk=id_gav)
        list_equips = find_equips_in_painel(id_painel, id_gav=id_gav)
        reserved = gav.tb_gav_reserve
        return JsonResponse({'data': reserved, 'list_equips': list_equips})

    def put(self, request, id_painel, id_gav):
        gav = TbGav.objects.get(pk=id_gav)
        bool_reserva = True if 'true' in str(request.body).split('=')[1] else False
        gav.tb_gav_reserve = bool_reserva
        gav.save()
        string_reserva = 'RESERVADA' if bool_reserva else 'NÃO RESERVADA'
        return JsonResponse({'sucess': f'Gaveta atualizada para {string_reserva}!!'})


class DadosDocumentosPlanoDeCorte(View):

    def get(self, request):
        os_str_request = request.COOKIES['OS']
        context = {'OS': os_str_request}
        template_name = 'eletrica/PlanoDeCorte.html'
        return render(request, template_name, context)

    def post(self, request):
        n_doc_a1 = request.POST.get("n_doc_a1")
        n_doc_cliente = request.POST.get("n_doc_cliente")
        n_rev_a1 = request.POST.get("n_rev_a1")
        n_rev_cliente = request.POST.get("n_rev_cliente")
        capa_file = upload(request.FILES.get("capa_file"))
        template_file = upload(request.FILES.get("template_file"))
        osNum = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=osNum)
        ObjArea = TbArea.objects.get(tb_area_nome=Area, tb_area_id_os_p=ObjOs)
        path_file_capa = None
        path_file_template = None
        if capa_file:
            dir_templates_capa = dir_dados_documentos_plano_de_corte + rf'\{osNum}\template'
            path_file_capa = create_or_update_file(capa_file, dir_templates_capa)
        if template_file:
            dir_templates = dir_dados_documentos_plano_de_corte + rf'\{osNum}\capa'
            path_file_template = create_or_update_file(template_file, dir_templates)

        obj_doc_info = TbDadosDocumentosPlanoDeCorte.objects.filter(tb_ddpc_id_area=ObjArea)
        if obj_doc_info.exists():

            obj_doc_info = obj_doc_info.first()
            obj_doc_info.tb_ddpc_n_doc_a1 = n_doc_a1
            obj_doc_info.tb_ddpc_n_doc_cliente = n_doc_cliente
            obj_doc_info.tb_ddpc_n_rev_a1 = n_rev_a1
            obj_doc_info.tb_ddpc_n_rev_cliente = n_rev_cliente
            obj_doc_info.tb_ddpc_path_capa = path_file_capa
            obj_doc_info.tb_ddpc_path_templates = path_file_template
            obj_doc_info.save()
        else:
            # Save data to the database
            obj_doc_info = TbDadosDocumentosPlanoDeCorte.objects.create(
                tb_ddpc_n_doc_a1=n_doc_a1,
                tb_ddpc_id_area=ObjArea,
                tb_ddpc_n_doc_cliente=n_doc_cliente,
                tb_ddpc_n_rev_a1=n_rev_a1,
                tb_ddpc_n_rev_cliente=n_rev_cliente,
                tb_ddpc_path_capa=path_file_capa,
                tb_ddpc_path_templates=path_file_template,
            )
            obj_doc_info.save()

        return JsonResponse({"message": "Data saved successfully!"}, status=200)


class DownloadBobinas(View):
    def get(self, request):
        temp = create_path()
        data = []

        try:
            list_obj_bob = TbBobinas.objects.all()
            list_specs_bob_all = []
            for obj in list_obj_bob:
                isol = obj.tb_bobinas_id_isol.tb_isol_material
                clas_isol = obj.tb_bobinas_id_class_isol.tb_list_ci_desc
                form = obj.tb_bobinas_formacao
                tipo_form = obj.tb_bobinas_tipo_formacao
                sec = obj.tb_bobinas_id_sec.tb_sec_nc_mm2
                fab = obj.tb_bobinas_id_fabg.tb_fabg_nome
                comp = obj.tb_bobinas_comprimento
                cod_mat = obj.tb_bobinas_coda1
                list_specs_bob = [isol, clas_isol, form, tipo_form, sec, fab, comp, cod_mat]
                list_specs_bob_all.append(list_specs_bob)
            data = pd.DataFrame(
                list_specs_bob_all

                ,
                columns=[
                    STRING_PC_ISOLACAO,
                    STRING_PC_CLASSE_ISOLACAO,
                    STRING_PC_FORMACAO,
                    STRING_PC_TIPO_FORMACAO,
                    STRING_PC_SECAO,
                    'FABRICANTE',
                    'COMPRIMENTO',
                    STRING_PC_MATERIAL,
                ],
            )
        except Exception as e:
            print(e)

        data.to_excel(f'{temp}\\Download.xlsx')
        file = open(os.path.normpath(f'{temp}\\Download.xlsx'), 'rb')
        response = HttpResponse(file.read(), content_type="application/zip")
        response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(temp)
        return response


class ExportTxtIdEquip(View):

    def get(self, request):
        os_str = request.COOKIES['OS']
        task = viewfunc_create_txt_equip_id.delay(os_str)
        # task = viewfunc_create_txt_equip_id(os_str, debug=True)
        # dict_id_equip = search_all_id_equip_in_os(request.COOKIES['OS'])
        # path_to_copy = create_path()
        # create_txt_from_dict(dict_id_equip, path_to_copy, '\\lista_id_equipamentos')
        save_task_user_id(task)
        return JsonResponse({'id': task.id})


class DatasPlanoDC(View):

    def get(self, request, id_cabo):
        area = request.COOKIES['Area']
        datas_return = {}
        os_num = request.COOKIES['OS']
        ObjBobinas = TbPlanoDeCorteCabos.objects.get(pk=id_cabo)
        obj_pc_area = TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=id_cabo).tb_plano_corte_cabos_id_bobina
        id_coil_catalogo = obj_pc_area.tb_plano_corte_id_bobina
        size_corte_current = obj_pc_area.tb_plano_corte_comprimento
        cod_coil = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_coda1
        formation_coil = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_formacao
        length_cabos = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_comprimento
        tipo_formation = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_tipo_formacao
        isolation = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_id_isol.tb_isol_material
        class_isol = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_id_class_isol.tb_list_ci_desc
        section_coil = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_id_sec.tb_sec_nc_mm2
        manufacturer = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_id_fabg.tb_fabg_nome

        datas_return = {
            'tag_carga': isolation,
            'gav_carga': class_isol,
            'tag_ali': formation_coil,
            'gav_ali': tipo_formation,
            'section': section_coil,
            'manufacturer': manufacturer,
            'length': length_cabos,
            'cod_coil': cod_coil,
        }
        return JsonResponse({'DatasCabo': datas_return})


class PlanoDeCorteA1(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template_name = 'eletrica/NovaAbaPlanoC.html'

        return render(request, template_name)
        # return render(request, template_name, context)


class FiltroPlano(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template_name = 'eletrica/Filtro_Plano.html'

        return render(request, template_name)



class PrintDadosArea(View):
    """
    Classe que exibe os dados na tela inicial de acordo com o numero da OS
    """

    def get(self, request):
        num_area = request.GET.get('num_area')
        num_os = request.GET.get('num_os') # numero da OS que veio do front end
        search_os = TbOsProjeto.objects.filter(tb_os_p_num=num_os)

          # pesquisa o numero da os no banco
        if not search_os:  # se não encontrar da erro
            print("Nada foi encontrado")
            return JsonResponse({'erro': 'Não encontramos nenhuma OS com esse numero'})
        else:  # se encontrar manda pro front end
            obj = search_os[0]
            desc_area = TbArea.objects.filter(tb_area_id_os_p=obj.tb_os_p_id, tb_area_nome=num_area).first().tb_area_desc  ## EXEMPLO IMPORTANTE OLHAR DEPOIS
            datas = {

                'desc_area': desc_area,
            }

            return JsonResponse(datas)



class LiderOsConfig(View):

    @verify_user(tool='A1Pro')
    def get(self, request):

        template_name =  'eletrica/lider-os-config.html'

        return render(request, template_name)



class ListaMateriais(View):

    @verify_user(tool='A1Pro')
    def get(self, request):

        template_name =  'eletrica/ListaMateriasDiv.html'

        return render(request, template_name)







# ----------------------------------------------------------------------------------------------------------------------
# Chamadas de renderização de templates HTML.

class RenderBornesConfigGlobal(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        ...





#class RenderBornesConfigOsNew(View):

#    @verify_user(tool='A1Pro')
#    def get(self, request):
#        return render(request, return_html_bornes_config_new(), {'context_functions_os': render_bornes_config_info_dropdown(os_str=request.COOKIES['OS'], global_config=False)})

class RenderListMaterials(View):

    @verify_user(tool='A1Pro')
    def get(self,request):

        return render(request, return_html_list_materials())

# ----------------------------------------------------------------------------------------------------------------------
# Funcionalidades ambiente configuração de bornes por OS e global.

class BornesConfigGlobal(View):

    def get(self, request):
        ...

    def post(self, request):
        ...

class BornesConfigOs(View):

    def get(self, request):
        """
        Request:
            id_fg → Id da função geral, ou seja, do cadastro global da função. (Int)
            os_str → Valor dá OS setado no ambiente. (String)
        return:
            dict_info_f → Dicionário com todas as informações necessárias para o cadastro de bornes. (Dict)
        """
        id_fg = request.GET['id_fg']
        os_str = request.COOKIES['OS']
        dict_info_f = view_search_info_reguas_bornes(os_str, id_fg)
        return JsonResponse(dict_info_f)

    def post(self, request):
        """
        Request:
            tabela_bornes → Tabela com os dados de cadastro bornes. (Int)
            os_str → Valor dá OS setado no ambiente. (String)
        return:
            Mensagem de sucesso/fracasso.
        """
        data_regua_bornes = loads(request.POST.get('tabela_bornes'))
        result_msg, result_icon = view_update_reguas_bornes_in_db(data_regua_bornes)
        return JsonResponse({'result_msg': result_msg, 'result_icon': result_icon})

# ----------------------------------------------------------------------------------------------------------------------


# Configurações acesso só para Devs.
class ConfigDevs(View):

    @verify_user(tool='A1Pro')
    def get(self, request):
        template_name = 'geral/base.html'

        return render(request, template_name)



# ----------------------------------------------------------------------------------------------------------------------
# Monitoramento de Tasks Celery.
class TaskMonitorAPI(View):

    def get(self, request):
        tasks = TbQueueTaskCelery.objects.all().order_by('-tb_que_tas_cel_created_at')[:50]

        data = []
        for task in tasks:
            # Lógica simples de duração
            duration = "-"
            if task.finished_at and task.started_at:
                duration = str(task.finished_at - task.started_at).split('.')[0]
            elif task.started_at:
                from django.utils import timezone
                duration = str(timezone.now() - task.started_at).split('.')[0]

            # Lógica do Link de Download
            # Assumindo que se for SUCCESS, o arquivo está na pasta Temp
            # O link real depende da sua configuração de MEDIA/STATIC do Django.
            # Aqui estou gerando um link relativo assumindo que htdocs é a raiz.
            download_url = None
            if task.status == 'SUCCESS':
                # Exemplo: Se o nome do arquivo estiver no result ou for padrão
                # Ajuste conforme sua lógica de nomes de arquivos
                filename = f"Plano_{task.os_num}_{task.area_num}.dwg"
                download_url = f"/Temp/{filename}"

            data.append({
                'task_id': task.task_id,
                'name': task.task_name,
                'user': task.user_name,
                'status': task.get_status_display(),
                'status_raw': task.status,  # (PENDING, STARTED, SUCCESS, FAILURE)
                'os': task.os_num or '-',
                'area': task.area_num or '-',
                'created_at': task.created_at.strftime('%d/%m/%Y %H:%M'),
                'duration': duration,
                'download_url': download_url
            })

        return JsonResponse({'tasks': data})



class TaskLoader(View):
    
    def get(self, request):
        try:
            tasks = TbQueueTaskCelery.objects.all().order_by('-created_at')[:50]

            data = []
            for task in tasks:
                # totalmente inspirada na do mateus ali em cima
                duration = "-"
                if task.finished_at and task.started_at:
                    duration = str(task.finished_at - task.started_at).split('.')[0]
                elif task.started_at:
                    from django.utils import timezone
                    duration = str(timezone.now() - task.started_at).split('.')[0]

                if task.finished_at == None:
                    finalizado = str("-")
                elif task.finished_at != None:
                    finalizado = task.finished_at.strftime('%d/%m/%Y %H:%M')


                # Lógica do Link de Download,baseado no resultado real da task 
                download_url = None
                if task.status == 'SUCCESS' and task.result:
                    # Gera URL para download usando o task_id de sempre para todos os arquivos já gerados
                    download_url = f"/app/eletrica/a1pro/download-task/{task.task_id}/"

                data.append({
                    'task_id': task.task_id,
                    'name': task.task_name or '-',
                    'user': task.user_name or '-',
                    'status': task.get_status_display(),
                    'status_raw': task.status,
                    'download_url': download_url,
                    'type1' : task.type1,
                    'os': task.os_num or '-',
                    'area': task.area_num or '-',
                    'created_at': task.created_at.strftime('%d/%m/%Y %H:%M'),
                    'duration': duration,
                    'finished_at': finalizado,
                })

            return JsonResponse({'tasks': data})
        except Exception as e:
            import traceback
            print(f"[TaskLoader] ERRO: {str(e)}")
            print(traceback.format_exc())
            return JsonResponse({'error': str(e), 'tasks': []}, status=500)


class DownloadTaskFile(View):
    """View para servir arquivos gerados pelas tasks para download"""
    
    def get(self, request, task_id):
        try:
            # Busca a task no banco
            task = TbQueueTaskCelery.objects.get(task_id=task_id)
            
            # Verifica se a task foi concluída com sucesso se sim ela continua                  
            if task.status != 'SUCCESS':
                return JsonResponse({'error': 'Task não concluída ou falhou'}, status=400)
            
            # Pega o caminho do arquivo do result base
            if not task.result:
                return JsonResponse({'error': 'Nenhum arquivo disponível'}, status=404)
            
            # Remove aspas extras que podem vir do JSON base
            file_path = task.result.replace('"', '').strip()
            
            # Caminho 
            file_path = os.path.normpath(file_path)
            
            # Verifica se o arquivo existe
            if not os.path.exists(file_path):
                return JsonResponse({'error': 'Arquivo não encontrado no servidor'}, status=404)
            
            # Abre e serve o arquivo
            file_handle = open(file_path, 'rb')
            filename = os.path.basename(file_path)
            
            # Determina o type base
            content_type = 'application/octet-stream'
            if filename.endswith('.zip'):
                content_type = 'application/zip'
            elif filename.endswith('.dwg'):
                content_type = 'application/acad'
            elif filename.endswith('.xlsx'):
                content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            elif filename.endswith('.pdf'):
                content_type = 'application/pdf'
            
            response = FileResponse(file_handle, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
            # tirar depois 
        except TbQueueTaskCelery.DoesNotExist:
            return JsonResponse({'error': 'Task não encontrada'}, status=404)
        except Exception as e:
            print(f"[DownloadTaskFile] Erro: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return JsonResponse({'error': f'Erro ao baixar arquivo: {str(e)}'}, status=500)



# ----------------------------------------------------------------------------------------------------------------------
# Funcionalidade ambiente/tela EXTRAÇÃO LISTA DE MATERIAIS.
class ListMaterials(View):

    def post(self, request):

        # Abrir o arquivo e manter o descritor aberto, mantendo também o caminho em file_xlsx
        file_xlsx = upload(request.FILES.getlist('filesXLSX'))

        if file_xlsx == None:
            file_xlsx = dir_template_tipicos
            file_xlsx_handle = open(dir_template_tipicos, 'rb')
            name_file = os.path.basename(file_xlsx)
        else:
            file_xlsx = upload(request.FILES.getlist('filesXLSX'))
            name_file = request.POST.get('Name_file_xlsx')

        dir_dwg = upload(request.FILES.getlist('filesDWG'))
        checkbox = json.loads(request.POST.get('Dict_check'))
        list_id = json.loads(request.POST.get('listID'))
        list_file_dwg = []
        path_win = pathlib.Path(dir_dwg)

        # Verifica se file_xlsx contém ".xlsx" no nome
        if ".xlsx" not in file_xlsx:
            file_xlsx += f'\\{name_file}'

        if '.dwg' not in dir_dwg:
            for file in path_win.iterdir():
                if os.path.basename(file) in list_id:
                    if file.is_file():
                        list_file_dwg.append(str(file))
        else:
            list_file_dwg.append(dir_dwg)
        # percorre arquivo para encontrar lista de materiais
        task = percorre_dwg.delay(list_file_dwg, file_xlsx, checkbox['num_cliente'], checkbox['cod_fornecedor'],
                                  debug=False)
        # task = percorre_dwg(list_file_dwg, file_xlsx, False, False, debug=True)
        save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})

# ----------------------------------------------------------------------------------------------------------------------
# # Funcionalidade ambiente/tela LISTA DE CABOS.
class CreateTagsInOs(View):

    def get(self, request):

        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Geração lista de cabos.",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg')

            task = create_cabos_in_os.apply_async(args=[os_str, area_str],
                                                  task_id=new_task_id,
                                                  countdown=1,
                                                  queue='files_using_dwg')

            save_task_user_id(task)
            # task = create_cabos_in_os.delay(request.COOKIES['OS'], request.COOKIES['Area'])
            # task = create_cabos_in_os(request.COOKIES['OS'], request.COOKIES['Area'], debug=True)
            # return JsonResponse({'task_id': task.id})
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class ExportLc(View):

    def get(self, request):

        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Exportar lista de cabos. (Padrão A1Pro)",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg')

            cols_selected = loads(request.GET.get('cols_selected'))
            task = export_lista_cabos_rev.apply_async(args=[os_str, area_str, cols_selected],
                                                      task_id=new_task_id,
                                                      countdown=1,
                                                      queue='files_using_dwg')
            save_task_user_id(task)
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)



class ExportLcPdms(View):

    def get(self, request):

        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Exportar lista de cabos. (Padrão E3D)",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg')

            task = export_lista_cabos_pdms.apply_async(args=[os_str, area_str],
                                                       task_id=new_task_id,
                                                       countdown=1,
                                                       queue='files_using_dwg')
            save_task_user_id(task)
            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class ConsolidacaoListaCabos(View):

    def post(self, request):

        try:
            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Consolidação da lista de cabos.",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg')

            task = create_ponto_consolidado_lista_cabos.apply_async(args=[os_str, area_str],
                                                                    task_id=new_task_id,
                                                                    countdown=1,
                                                                    queue='files_using_dwg')

            save_task_user_id(task)

            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class ExportRotasE3d(View):

    def get(self, request):

        os_numb = request.COOKIES['OS']
        area = request.COOKIES['Area']
        task = export_rotas_padrao_e3d.delay(os_numb, area)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})
# ----------------------------------------------------------------------------------------------------------------------



# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class GTFilesDwgsTalasChumbs(View):

    def post(self, request):

        try:

            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(
                task_id=new_task_id,
                task_name="Salvando talas/chumbadores.",
                user_id=user_id if user_id else 0,
                user_name=user_name,
                os_num=os_str,
                area_num=area_str,
                status='PENDING',
                worker_queue='files_using_dwg',
                type='HEAVY'
            )

            datas_forms = loads(request.POST.get('datas_forms'))
            dwgs = upload(request.FILES.getlist(datas_forms['key_form_data']))
            list_names_files_front = datas_forms['names_files']
            band_elet_info = {}
            if 'data_band_elet' in request.POST:
                band_elet_info = loads(request.POST.get('data_band_elet'))
            list_names_files_use = []
            if ospath.isfile(dwgs):
                if ospath.basename(dwgs) in list_names_files_front:
                    list_names_files_use.append(str(dwgs))
            else:
                path_win = pathlib.Path(dwgs)
                for file in path_win.iterdir():
                    if os.path.basename(file) in list_names_files_front:
                        if file.is_file():
                            list_names_files_use.append(str(file))

            convert_dwgs_in_images_and_register.apply_async(args=[datas_forms, list_names_files_use, band_elet_info],
                                                            task_id=new_task_id,
                                                            countdown=1,
                                                            queue='files_using_dwg')

            return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)



    def get(self, request, id_tala_chumbs):
        ObjTalaChumbs = TbGtFilesTalasChumb.objects.get(pk=id_tala_chumbs)
        group_talas = '0'
        if ObjTalaChumbs.tb_gt_ftc_tipo == 'TALAS':
            ObjGroupTalas = TbGtTalasGroup.objects.filter(tb_gt_ta_gr_id_gt_ftc=ObjTalaChumbs)
            if ObjGroupTalas.exists():
                ObjGroupTalas = ObjGroupTalas[first_element_queryset]
                group_talas = ObjGroupTalas.tb_gt_ta_gr_id_gt_gp.pk
        try:
            file = open(ObjTalaChumbs.tb_gt_ftc_img_dwg, 'rb')
            base_64_img = base64.b64encode(file.read()).decode()
        except:
            base_64_img = empty_img
        medidas = {'x_footer': ObjTalaChumbs.tb_gt_ftc_rodape_x, 'y_footer': ObjTalaChumbs.tb_gt_ftc_rodape_y,
                   'x_table': ObjTalaChumbs.tb_gt_ftc_tabela_x, 'y_table': ObjTalaChumbs.tb_gt_ftc_tabela_y,
                   'x_logo': ObjTalaChumbs.tb_gt_ftc_logo_x, 'y_logo': ObjTalaChumbs.tb_gt_ftc_logo_y,
                   'group_talas': group_talas}
        return JsonResponse({'img': base_64_img, 'name_file': ospath.basename(ObjTalaChumbs.tb_gt_ftc_dir_dwg),
                             'tipo': ObjTalaChumbs.tb_gt_ftc_tipo, 'medidas': medidas})

    def delete(self, request, id_tala_chumbs):
        ObjTalasChumbs = TbGtFilesTalasChumb.objects.get(pk=id_tala_chumbs)
        tipo = ObjTalasChumbs.tb_gt_ftc_tipo
        name_file = ospath.basename(ObjTalasChumbs.tb_gt_ftc_dir_dwg)
        ObjTalasChumbs.delete()
        return JsonResponse({'return': f'Arquivo {name_file} de {tipo} removido!!', 'tipo': tipo})


#class GTFilesDwgsTalasChumbs(View):
#
#    def post(self, request):
#
#        datas_forms = loads(request.POST.get('datas_forms'))
#        dwgs = upload(request.FILES.getlist(datas_forms['key_form_data']))
#        list_names_files_front = datas_forms['names_files']
#        band_elet_info = {}
#        if 'data_band_elet' in request.POST:
#            band_elet_info = loads(request.POST.get('data_band_elet'))
#        list_names_files_use = []
#        if ospath.isfile(dwgs):
#            if ospath.basename(dwgs) in list_names_files_front:
#                list_names_files_use.append(str(dwgs))
#        else:
#            path_win = pathlib.Path(dwgs)
#            for file in path_win.iterdir():
#                if os.path.basename(file) in list_names_files_front:
#                    if file.is_file():
#                        list_names_files_use.append(str(file))
#        task = convert_dwgs_in_images_and_register.delay(datas_forms, list_names_files_use, band_elet_info)
#        # task = convert_dwgs_in_images_and_register(datas_forms, list_names_files_use, band_elet_info, debug=True)
#        return JsonResponse({'task_id': task.id})
#
#    def get(self, request, id_tala_chumbs):
#        ObjTalaChumbs = TbGtFilesTalasChumb.objects.get(pk=id_tala_chumbs)
#        group_talas = '0'
#        if ObjTalaChumbs.tb_gt_ftc_tipo == 'TALAS':
#            ObjGroupTalas = TbGtTalasGroup.objects.filter(tb_gt_ta_gr_id_gt_ftc=ObjTalaChumbs)
#            if ObjGroupTalas.exists():
#                ObjGroupTalas = ObjGroupTalas[first_element_queryset]
#                group_talas = ObjGroupTalas.tb_gt_ta_gr_id_gt_gp.pk
#        try:
#            file = open(ObjTalaChumbs.tb_gt_ftc_img_dwg, 'rb')
#            base_64_img = base64.b64encode(file.read()).decode()
#        except:
#            base_64_img = empty_img
#        medidas = {'x_footer': ObjTalaChumbs.tb_gt_ftc_rodape_x, 'y_footer': ObjTalaChumbs.tb_gt_ftc_rodape_y,
#                   'x_table': ObjTalaChumbs.tb_gt_ftc_tabela_x, 'y_table': ObjTalaChumbs.tb_gt_ftc_tabela_y,
#                   'x_logo': ObjTalaChumbs.tb_gt_ftc_logo_x, 'y_logo': ObjTalaChumbs.tb_gt_ftc_logo_y,
#                   'group_talas': group_talas}
#        return JsonResponse({'img': base_64_img, 'name_file': ospath.basename(ObjTalaChumbs.tb_gt_ftc_dir_dwg),
#                             'tipo': ObjTalaChumbs.tb_gt_ftc_tipo, 'medidas': medidas})
#
#    def delete(self, request, id_tala_chumbs):
#        ObjTalasChumbs = TbGtFilesTalasChumb.objects.get(pk=id_tala_chumbs)
#        tipo = ObjTalasChumbs.tb_gt_ftc_tipo
#        name_file = ospath.basename(ObjTalasChumbs.tb_gt_ftc_dir_dwg)
#        ObjTalasChumbs.delete()
#        return JsonResponse({'return': f'Arquivo {name_file} de {tipo} removido!!', 'tipo': tipo})
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~



class GeraCadernoDiagInter(View):

    def post(self, request):

        # AJUSTAR!

        try:

            os_str = request.COOKIES.get('OS', '')
            area_str = request.COOKIES.get('Area', '')
            user_info = request.session.get('user_info', {})
            user_id = user_info.get('id_user')

            raw_user_name = request.META.get('USERNAME', 'Desconhecido')
            user_name = raw_user_name.replace('.', ' ')

            new_task_id = str(uuid.uuid4())

            TbQueueTaskCelery.objects.create(task_id=new_task_id,
                                             task_name="Geração diagrama de interligação.",
                                             user_id=user_id if user_id else 0,
                                             user_name=user_name,
                                             os_num=os_str,
                                             area_num=area_str,
                                             status='PENDING',
                                             worker_queue='files_using_dwg',
                                             type='HEAVY')

            path_to_save = create_path()
            id_painel_origem = request.POST.get('id_pk_painel')
            tag_painel_origem = request.POST.get('tag_painel')
            ordem_servico = request.COOKIES['OS']
            area = request.COOKIES['Area']
            list_checkbox = json.loads(request.POST.get('filter_checkbox'))
            if tag_painel_origem != '---' and len(list_checkbox) != 0:

                dict_dados_geracao = function_generate_data_din(ordem_servico, area, tag_painel_origem, function_take_cabecalho(ordem_servico, tag_painel_origem, id_painel_origem))
                dict_dados_geracao_filter = function_filter_destiny(dict_dados_geracao, list_checkbox)

                if len(dict_dados_geracao) == len(dict_dados_geracao_filter):
                    all_journal = True
                else:
                    all_journal = False

                # task = funcao_dwg_diagram_inter(ordem_servico, dict_dados_geracao_filter, path_to_save, all_journal, debug=True)
                task = funcao_dwg_diagram_inter.apply_async(args=[ordem_servico, dict_dados_geracao_filter, path_to_save, all_journal],
                                                            task_id=new_task_id,
                                                            countdown=1,
                                                            queue='files_using_dwg')

                save_task_user_id(task)
                return JsonResponse({'task_id': new_task_id, 'status': 'Task iniciada.'})
            else:
                return JsonResponse(
                    {'STATUS': 'Escolha um painel de origem.', 'MESSAGE': 'Escolha um painel de origem!'})
        except Exception as e:
            print(f"Erro ao iniciar task: {e}")
            return JsonResponse({'error': str(e)}, status=500)




#class GeraCadernoDiagInter(View):
#
#    def post(self, request):
#        try:
#            path_to_save = create_path()
#            id_painel_origem = request.POST.get('id_pk_painel')
#            tag_painel_origem = request.POST.get('tag_painel')
#            ordem_servico = request.COOKIES['OS']
#            area = request.COOKIES['Area']
#            list_checkbox = json.loads(request.POST.get('filter_checkbox'))
#            if tag_painel_origem != '---' and len(list_checkbox) != 0:
#                x = function_take_cabecalho(ordem_servico, tag_painel_origem, id_painel_origem)
#                dict_dados_geracao = function_generate_data_din(ordem_servico, area, tag_painel_origem, x)
#
#                dict_dados_geracao_filter = function_filter_destiny(dict_dados_geracao, list_checkbox)
#                if len(dict_dados_geracao) == len(dict_dados_geracao_filter):
#                    all_journal = True
#                else:
#                    all_journal = False
#                # task = funcao_dwg_diagram_inter(ordem_servico, dict_dados_geracao_filter, path_to_save, all_journal, debug=True)
#                task = funcao_dwg_diagram_inter.delay(ordem_servico, dict_dados_geracao_filter, path_to_save,
#                                                      all_journal)
#                save_task_user_id(task)
#                return JsonResponse({'task_id': task.id})
#            else:
#                return JsonResponse(
#                    {'STATUS': 'Escolha um painel de origem.', 'MESSAGE': 'Escolha um painel de origem!'})
#        except Exception as e:
#            print(e)

# ----------------------------------------------------------------------------------------------------------------------
@require_POST
def django_calls_csharp(request):
    import requests
    payload = json.loads(request.body)

    # parâmetros que chegam do cliente para o Django
    name = payload.get("name", "mundo")
    action = payload.get("action", "hello")

    try:
        r = requests.post(
            "http://127.0.0.1:5148/cad/hello",
            json={"name": name, "action": action},
            timeout=5,  # importante: sem timeout pode “pendurar”
        )
        r.raise_for_status()
        data = r.json()

        return JsonResponse({
            "ok": True,
            "from": "django",
            "csharp_response": data
        }, status=200)

    except requests.RequestException as e:
        return JsonResponse({
            "ok": False,
            "from": "django",
            "error": str(e)
        }, status=502)


#class RenderPanelDevTests(View):
#
#    def get(self, request):
#        return render(request, 'eletrica/dev-tests.html')


class PanelDevTests(View):

    def get(self, request):

        import requests
        try:

            r = requests.get(f"{settings.CSHARP_API_BASE}/health", timeout=(2, 10), )
            r.raise_for_status()

            return JsonResponse({"ok": True, "from": "django", "csharp": r.json(), }, status=200)

        except requests.RequestException as e:
            return JsonResponse({"ok": False, "from": "django", "error": str(e), }, status=502)

    def post(self, request):

        try:
            payload = json
            name = payload.get("name", "mundo")
            action = payload.get("action", "heavy")

            # teste = cad_heavy_csharp('', name, action, debug=True)
            async_result = cad_heavy_csharp.apply_async(args=[name, action], queue="files_using_dwg_csharp", )

            return JsonResponse({"ok": True, "from": "django", "task_id": async_result.id}, status=202)
        except Exception as e:
            print(e)







class SaasCadControl(View):

    def get(self, request):

        import requests
        try:

            r = requests.get(f"{settings.CSHARP_API_BASE}/health", timeout=(2, 10), )
            r.raise_for_status()

            return JsonResponse({"ok": True, "from": "django", "csharp": r.json(), }, status=200)

        except requests.RequestException as e:
            return JsonResponse({"ok": False, "from": "django", "error": str(e), }, status=502)

    def post(self, request):

        try:
            payload = json
            name = payload.get("name", "mundo")
            action = payload.get("action", "heavy")

            # teste = cad_heavy_csharp('', name, action, debug=True)
            async_result = cad_heavy_csharp.apply_async(args=[name, action], queue="files_using_dwg_csharp", )

            return JsonResponse({"ok": True, "from": "django", "task_id": async_result.id}, status=202)
        except Exception as e:
            print(e)


#class RenderMaterialsList(View):
#
#    def get(self, request):
#        return render(request, 'eletrica/materials-list.html')

