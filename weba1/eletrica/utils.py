import os.path
from datetime import timezone, timedelta

import PyPDF2
from pdfrw import PdfFileReader, PdfFileWriter
from win32com import client
import numpy as np
import openpyxl
import pandas
import xlwings
import pythoncom
from openpyxl.styles import Border, Side, Font, Alignment, PatternFill
from a1hub.models import TbServiceOrder
from calc_cabos.utils import calc_cabos_bt, calc_cabos_mt, discover_formacao_cabo_mt
import calc_cabos.models as cc_md

from django.utils.datetime_safe import datetime
from openpyxl import load_workbook
from pandas import DataFrame
from .models import *
from .defines import *
import pandas as pd
from os import path as ospath
import shutil
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from a1hub.utils import create_path, zip_path
from django.db import transaction
from django.db.models import Q
from django.db import IntegrityError
from django.shortcuts import render
from openpyxl.utils import get_column_letter, column_index_from_string
import xlrd
from time import sleep
import xlwings as xw
import shutil
import pythoncom
import copy
from pyodbc import connect
from weba1.settings import host_intra, password_intra, user_intra
from threadlocals.threadlocals import get_current_request
from materials.models import TbMaterial, TbRule
from calc_cabos.defines import DMPAPER_A4
from engenharia.convertdocs import path_format, settings_pdf
import re
from calc_cabos.models import *
from .plano_de_corte import find_code_a1mat_registered, return_veia_in_cabo, get_colors_cables_a1mat
from materials.models import TbMaterial
import calc_cabos.models as md_calccabos
from calc_cabos.models import TbCalculos, TbMemorialCalculo
from math import ceil
from .utils_general import search_route_cabo, search_id_area_os
from .plano_de_corte import func_adjust_object_tag
from .bornes_config import aux_generate_dict_regua_borne, aux_choice_regua_borne


def return_list(tb, info=None):
    """
    Função que retorna as listas para completar os comboboxes com inputs no front-end.
    :param tb: str
        Tabela para pesquisa, enviado por AJAX diretamente do front-end em função da entrybox que o usuário selecionou
    :param info: str (opcional)
        String do item pré-selecionado para revisão completa dos dados
    :return: list
        Lista com os atributos da os em questão
    """
    # Houve a tentativa de estruturar em forma de dicionário, contudo ao criar com as queries, ele chamava as funções
    if tb == 'TbOsProjeto':
        return [str(os.tb_os_p_num) for os in TbOsProjeto.objects.all()]
    elif tb == 'TbArea':
        qr = TbArea.objects.filter(tb_area_id_os_p=TbOsProjeto.objects.filter(tb_os_p_num=info).first().pk)
        return [str(area.tb_area_nome) for area in qr]
    elif tb == 'TbSubArea':
        qr = TbSubArea.objects.filter(tb_sub_area_id_area=TbArea.objects.filter(tb_area_nome=info).first().pk)
        return [str(subarea.tb_sub_area_nome) for subarea in qr]
    elif tb == 'TbStatus':
        qr = TbStatus.objects.objects.all()
        return [str(status.tb_stt_nome) for status in qr]
    elif tb == 'TbTipoPartida':
        qr = TbTipoPartida.objects.objects.all()
        return [str(tipo.tb_tp_nome) for tipo in qr]
    else:
        return ['erro', f'A tabela {tb} não foi encontrada!']


def selected_opt(tb, val):
    """
    Função que realiza pesquisas em função do item selecionado pelo usuário no front-end
    :param tb: str
        Tabela para pesquisa, enviado por AJAX diretamente do front-end em função da entrybox que o usuário selecionou
    :param val: str
        Valor selecionado pelo usuário
    :return: list
        Lista com os atributos da os em questão
    """
    if tb == 'TbOsProjeto':
        return [os for os in TbOsProjeto.objects.filter(tb_os_p_num=val)]
    elif tb == '':
        return [os.tb_os_p_num for os in TbOsProjeto.objects.filter()]


def return_tb_os(num_os, register=True, **kwargs):
    """
    Função para retornar TbServiceOrder e/ou atualizar a OS recebida, a atualização da OS só acontece se Kwargs é recebido
    :param num_os: Número da Os
    :param kwargs: desc=str(), projeto=str(), cliente=str(), path=str(), uni_fabril=str(), caracter_tag=str(), cod_cliente=str()
    :param register: Paramentro para deletar registro caso register for False
    :return: Retorna TbServiceOrder
    """

    tb_os = TbServiceOrder.objects.filter(tb_so_num=num_os)  # pesquisa os no A1hub
    if tb_os.exists():
        tb_os = tb_os[first_element_queryset]
    else:
        tb_os = None
    tb_os_pro = TbOsProjeto.objects.filter(tb_os_p_num=num_os)  # pesquisa os no A1pro
    # caso não haja algum registro cria-se um registro com valores default
    if register:
        if tb_os_pro:
            tb_os_pro = tb_os_pro[first_element_queryset]
        else:

            tb_os_pro = TbOsProjeto(tb_os_p_id_os=tb_os, tb_os_p_num=num_os, tb_os_p_desc=default_text,
                                    tb_os_p_projeto=default_text, tb_os_p_cliente=default_text,
                                    tb_os_p_path=default_text)
        tb_os_pro.save()
        # caso não haja kwargs retorna o tb_os_pro, se há kwargs atualiza os dados com os kwargs passados
        if not kwargs:
            return tb_os_pro
        else:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_os_pro.tb_os_p_desc = value
                elif key == key_projeto:
                    tb_os_pro.tb_os_p_projeto = value
                elif key == key_cliente:
                    tb_os_pro.tb_os_p_cliente = value
                elif key == key_path:
                    tb_os_pro.tb_os_p_path = value
                elif key == key_unidade_fabril:
                    tb_os_pro.tb_os_p_uni_fabril = value
                elif key == key_caracter_tag:
                    tb_os_pro.tb_os_p_caracter_tag = value
                elif key == key_cod_cliente:
                    tb_os_pro.tb_os_p_cod_cliente = value
            tb_os_pro.save()
            return tb_os_pro
    else:
        if tb_os_pro:
            tb_os_pro = tb_os_pro[first_element_queryset]
            try:
                tb_os_pro.delete()
                return True
            except:
                return False

    return False


def return_tb_area(tb_os_pro: TbOsProjeto, area, register=True, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    :param tb_os_pro: objeto de TbOsProjeto
    :param area: str() nome da area
    :param kwargs: desc: str()
    :param register: Paramentro para deletar registro caso register for False
    :return: retorna TbArea
    """
    tb_area = TbArea.objects.filter(tb_area_id_os_p=tb_os_pro, tb_area_nome=area)
    if register:
        if not tb_area:
            tb_area = TbArea(tb_area_id_os_p=tb_os_pro, tb_area_nome=area, tb_area_desc='default')
        else:
            tb_area = tb_area[first_element_queryset]
        tb_area.save()
        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_area.tb_area_desc = value
            tb_area.save()
        return tb_area
    else:
        if tb_area:
            tb_area = tb_area[first_element_queryset]
            try:
                tb_area.delete()
                return True
            except:
                return False
    return False


def return_tb_sub_area(tb_area: TbArea, sub_area, register=True, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    :param tb_os_pro: objeto de TbOsProjeto
    :param area: str() nome da area
    :param kwargs: desc: str()
    :param register: Paramentro para deletar registro caso register for False
    :return: retorna TbArea
    """
    tb_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=tb_area, tb_sub_area_nome=sub_area)
    if register:
        if not tb_sub_area:
            tb_sub_area = TbSubArea(tb_sub_area_id_area=tb_area, tb_sub_area_nome=sub_area, tb_sub_area_desc='default')
        else:
            tb_sub_area = tb_sub_area[first_element_queryset]
        tb_sub_area.save()
        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_sub_area.tb_sub_area_desc = value
            tb_sub_area.save()
        return tb_sub_area
    else:
        if tb_sub_area:
            tb_sub_area = tb_sub_area[first_element_queryset]
            try:
                tb_sub_area.delete()
                return True
            except:
                return False
    return False


def return_tb_funcao(tb_nome_func, tipo, register=True, only_data=False, **kwargs):  # alterar docstring posteriormente.
    """
    Função para retornar TbTipoCabo e/ou inserir um registro no banco de dados
    :param tb_tipo_cabo: obj() TbTipoCabo
    :param tipo: ''
    :param tb_nome_func: str() nome da função
    :param kwargs: {desc=dict()}
    :param register: Paramentro para deletar registro caso register for False
    :return: TbFuncaoGersal
    :param only_data:

    """
    tb_funcao = TbFuncaoGeral.objects.filter(tb_fg_nome=tb_nome_func)
    if register:
        if not tb_funcao:
            tb_funcao = TbFuncaoGeral(tb_fg_nome=tb_nome_func, tb_fg_tipo=tipo)
            if only_data:
                return None
        else:
            tb_funcao = tb_funcao[first_element_queryset]
            if only_data:
                return tb_funcao
        tb_funcao.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_funcao.tb_fg_desc = value
                if key == key_tipo_cabo:
                    tb_funcao.tb_fg_is_tc = value
            tb_funcao.save()
        return tb_funcao
    else:
        if tb_funcao:
            tb_funcao = tb_funcao[first_element_queryset]
            try:
                tb_funcao.delete()
                return True
            except:
                return False
    return False


def return_tb_funcao_os(tb_funcao: TbFuncaoGeral, tb_os_proj: TbOsProjeto, register=True,
                        only_data=False):
    """
    Função para inserir em tb_funcao_os as informações de tb_funcao_geral para uma determinada Os
    :param tb_funcao: obj() instancia de TbFuncaoGeral
    :param tb_os_proj: obj() instância de TbOsProjeto
    :param register: Bool() variavel para informar se é para inserir ou deletar False -> delete, True -> insert
    :param register: Paramentro para deletar registro caso register for False
    :param only_data: Paramentro para verificar se há uma função cadastrada nessa os caso True só trás o objeto se ele estiver na os
    :return: retorna um objeto de TbFuncaoOs ou um None caso seja deletado o registro
    :param only_data:
    """
    if not tb_funcao:
        return None
    if not tb_os_proj:
        return None

    tb_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg=tb_funcao, tb_fos_id_os=tb_os_proj)
    if register:

        if tb_funcao_os:
            return tb_funcao_os[first_element_queryset]
        else:
            if only_data:
                return None
            tb_funcao_os = TbFuncaoOs(tb_fos_id_fg=tb_funcao, tb_fos_id_os=tb_os_proj)
            tb_funcao_os.save(force_insert=True)
            return tb_funcao_os
    else:
        if tb_funcao_os:
            tb_funcao_os = tb_funcao_os[first_element_queryset]
            try:
                tb_funcao_os.delete()
                return True
            except:
                return False
    return False


def return_tb_status(nome, register=True, **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    :param nome: str() Nome do status para a criação ou a busca
    :param register: Bool() booleano para diferenciar a inserção da deleção
    :param kwargs: {desc=descrição}
    :return: Retorna instância de TbStatus ou (True/False) caso register=False
    """
    tb_status = TbStatus.objects.filter(tb_stt_nome=nome)
    if register:
        if not tb_status:
            tb_status = TbStatus(tb_stt_nome=nome, tb_stt_desc='')
        else:
            tb_status = tb_status[first_element_queryset]
        tb_status.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_status.tb_stt_desc = value
            tb_status.save()
        return tb_status
    else:
        if tb_status:
            tb_status = tb_status[first_element_queryset]
            try:
                tb_status.delete()
                return True
            except:
                return False
    return False


def return_tb_sinais(nome_sinal, register=True, **kwargs):
    """
    Função para retornar TbSinais ou para deletar o status criado.
    :param nome_sinal: str() nome do sinal
    :param register: Bool() booleano para diferenciar a inserção da deleção
    :param kwargs: {desc: 'descrição dos sinais', tipo_cabo: 'instancia de TbTipoCabo'}
    :return: TbTipoCabo ou status da deleção, depende de register
    """
    tb_sinal = TbSinais.objects.filter(tb_sinais_nome=nome_sinal)
    if register:
        if not tb_sinal:
            tb_sinal = TbSinais(tb_sinais_nome=nome_sinal)
        else:
            tb_sinal = tb_sinal[first_element_queryset]
        tb_sinal.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_sinal.tb_sinais_desc = value
            tb_sinal.save()
        return tb_sinal
    else:
        if tb_sinal:
            tb_sinal = tb_sinal[first_element_queryset]
            try:
                tb_sinal.delete()
                return True
            except:
                return False
    return False


def return_tb_sinais_os(tb_sinais: TbSinais, tb_os: TbOsProjeto, register=True):
    """
    Função para retornar TbSinaisOs ou para deletar o status criado.
    :param tb_sinais: obj() TbSinais
    :param tb_os: obj() TbOsProjeto
    :param register: Bool() booleano para diferenciar a inserção da deleção
    :return: obj() TbSinaisOs
    """
    tb_sinal_os = TbSinaisOs.objects.filter(tb_sos_id_sinais=tb_sinais, tb_sos_id_os_p=tb_os)
    if register:

        if tb_sinal_os:
            return tb_sinal_os[first_element_queryset]
        else:
            tb_sinal_os = TbSinaisOs(tb_sos_id_sinais=tb_sinais, tb_sos_id_os_p=tb_os)
            tb_sinal_os.save(force_insert=True)
            return tb_sinal_os
    else:
        if tb_sinal_os:
            tb_sinal_os = tb_sinal_os[first_element_queryset]
            try:
                tb_sinal_os.delete()
                return True
            except:
                return False
    return False


def return_tb_acessorios(nome_acessorio, register=True, **kwargs):
    """
    Função para retornar TbAcessorio ou para deletar o status criado.
    :param nome_acessorio: str() nome do acessorio
    :param register: Bool() booleano para diferenciar a inserção da deleção
    :param kwargs: {desc: 'descrição dos sinais', tipo_cabo: 'instancia de TbTipoCabo'}
    :return: obj() TbAcessorios
    """
    tb_acessorios = TbAcessorios.objects.filter(tb_acess_nome=nome_acessorio)
    if register:
        if not tb_acessorios:
            tb_acessorios = TbAcessorios(tb_acess_nome=nome_acessorio)
        else:
            tb_acessorios = tb_acessorios[first_element_queryset]
        tb_acessorios.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == key_desc:
                    tb_acessorios.tb_acess_desc = value
            tb_acessorios.save()
        return tb_acessorios
    else:
        if tb_acessorios:
            tb_acessorios = tb_acessorios[first_element_queryset]
            try:
                tb_acessorios.delete()
                return True
            except:
                return False
    return False


def return_tb_acessorios_os(tb_acessorios: TbAcessorios, tb_os: TbOsProjeto, register=True):
    """
    Função para retornar TbAcessorio ou para deletar o status criado.
    :param tb_acessorios: obj() TbAcessorios
    :param tb_os: ob() TbOsProjeto
    :param register: Bool() booleano para diferenciar a inserção da deleção
    :return: obj() TbAcessoriosOs
    """
    tb_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_acess=tb_acessorios, tb_acess_os_id_os_p=tb_os)
    if register:

        if tb_acessorio_os:
            return tb_acessorio_os[first_element_queryset]
        else:
            tb_acessorio_os = TbAcessoriosOs(tb_acess_os_id_acess=tb_acessorios, tb_acess_os_id_os_p=tb_os)
            tb_acessorio_os.save(force_insert=True)
            return tb_acessorio_os
    else:
        if tb_acessorio_os:
            tb_acessorio_os = tb_acessorio_os[first_element_queryset]
            try:
                tb_acessorio_os.delete()
                return True
            except:
                return False
    return False


def return_tb_ligacao(EquipOrig: TbEquipEletric, EquipDest: TbEquipEletric, FuncaoOs: TbFuncaoOs, TipoLigacao,
                      GavOrig=None,
                      GavDest=None, AcessOs=None,
                      Sinal_os=None, register=True, gera_cabos=True):
    """
    Função para retornar TbLigacao ou para deletar a ligação criada.
    :param EquipOrig: obj() TbEquipamento de origem
    :param EquipDest: obj() TbEquipamento de destino
    :param GavOrig: obj() TbGav gaveta de origem
    :param GavDest: obj() TbGav gaveta de destino
    :param AcessOs: obj() TbAcessorioOs acessorio do equipamento
    :param Sinal_os: obj() TbSinalOs sinal do equipamento
    :param register: bool(), padrão retorna uma instancia de TbLigacao, caso False exclui o registro
    :return:
    """
    tb_lig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=EquipOrig, tb_lig_id_dest_eq_ele=EquipDest,
                                      tb_lig_id_fos=FuncaoOs, tb_lig_id_tali=TipoLigacao)
    if register:
        if tb_lig:
            tb_lig = tb_lig[first_element_queryset]
        else:
            tb_lig = TbLigacao(tb_lig_id_orig_eq_ele=EquipOrig, tb_lig_id_dest_eq_ele=EquipDest, tb_lig_id_fos=FuncaoOs,
                               tb_lig_id_tali=TipoLigacao, tb_lig_gera_cabos=gera_cabos)
            tb_lig.save()
        tb_lig.tb_lig_id_orig_gav = GavOrig
        tb_lig.tb_lig_id_dest_gav = GavDest
        tb_lig.tb_lig_id_acess_os = AcessOs
        tb_lig.tb_lig_id_sos = Sinal_os
        tb_lig.save()

        return tb_lig
    else:
        if tb_lig:
            tb_lig = tb_lig[first_element_queryset]
            try:
                tb_lig.delete()
                return True
            except:
                return False
    return False


def return_tb_equip_eletric(Os: TbOsProjeto, TagEquip, TipoEquip, TipoLigacao=None, register=True, TbEquip=None,
                            **kwargs):
    """
    Função para retornar instancia de TbEquipEletric ou deletar esse registro no banco
    :param TipoLigacao: obj() TbTipoAlimentacao
    :param Os:obj() Objeto de TbSubArea
    :param TagEquip:str() Tag de TbOsProjeto
    :param TipoEquip:str() 'PN' -> painel, 'CA' -> carga auxiliar, 'MO' -> motor, 'TR' -> Transformado
    :param register:bool() padrão retorna uma instancia de TbEquipEletric, caso False exclui o registro
    :param TbEquip:obj() Objeto de TbEquipEletric
    :param kwargs: dict() Informações de equipamentos elétricos
    :return:obj()
    """
    tb_status = TbStatus.objects.filter(tb_stt_nome=kwargs[column_status])
    if tb_status.exists():
        tb_status = tb_status[first_element_queryset]
    else:
        tb_status = TbStatus.objects.get(tb_stt_nome=status_equip_preliminar)
    if TbEquip:
        tb_equip = TbEquip
        tb_equip.tb_eq_ele_tag = TagEquip
        tb_equip.save()
        tb_equip = [tb_equip]
    else:
        tb_equip = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=Os, tb_eq_ele_tag=TagEquip)

    if register:
        if tb_equip:
            tb_equip = tb_equip[first_element_queryset]
        else:
            tb_equip = TbEquipEletric(tb_eq_ele_id_stt=tb_status, tb_eq_ele_id_os_p=Os, tb_eq_ele_tag=TagEquip,
                                      tb_eq_ele_tipo=TipoEquip, tb_eq_ele_gerar_cabo=True)
            tb_equip.save()
        is_lig_aux = False
        tb_ali_aux = None
        if TipoLigacao:
            if TipoLigacao.tb_tali_nome != type_ligacao_prin:
                tb_ali_aux, create = TbAlimentacaoAux.objects.update_or_create(tb_ali_aux_id_eq_ele=tb_equip,
                                                                               tb_ali_aux_id_tali=TipoLigacao)
                is_lig_aux = True
        if kwargs:

            for key, value in kwargs.items():
                if key == key_desc_pt:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_desc_pt = value
                    else:
                        tb_ali_aux.tb_ali_aux_desc = value
                elif key == key_desc_en:
                    tb_equip.tb_eq_ele_desc_en = value
                elif key == key_fluxograma:
                    tb_equip.tb_eq_ele_fluxograma = value
                elif key == key_localizacao:
                    tb_equip.tb_eq_ele_local_planta = value
                elif key == key_pot_kw and value:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_potencia_kw = value
                    else:
                        tb_ali_aux.tb_ali_aux_potencia_kw = value
                elif key == key_pot_kva and value:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_potencia_kva = value
                    else:
                        tb_ali_aux.tb_ali_aux_potencia_kva = value
                elif key == key_pot_cv and value:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_potencia_cv = value
                    else:
                        tb_ali_aux.tb_ali_aux_potencia_cv = value
                elif key == key_corrente and value:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_corrente = value
                    else:
                        tb_ali_aux.tb_ali_aux_corrente = value
                elif key == key_tensao and value:
                    if not is_lig_aux:
                        if TipoEquip == type_equip_trafo:
                            for i, vl in enumerate(value):
                                if i == 0:
                                    return_tb_io_trafo(tb_equip, vl, trafo_input)
                                else:
                                    return_tb_io_trafo(tb_equip, vl, trafo_output)
                        tb_equip.tb_eq_ele_tensao = float(value[first_element_list])
                    else:
                        tb_ali_aux.tb_ali_aux_tensao = float(value[first_element_list])
                elif key == key_fator_potencia and value:
                    if not is_lig_aux:
                        tb_equip.tb_eq_ele_fp = value
                    else:
                        tb_ali_aux.tb_ali_aux_fp = value
                elif key == key_tag_cliente:
                    tb_equip.tb_eq_ele_tag_cliente = value
                elif key == key_rendimento and value:
                    tb_equip.tb_eq_ele_rendimento = value
                elif key == key_forma_constru:
                    tb_equip.tb_eq_ele_forma_construtiva = value
                elif key == key_fabricante:
                    tb_equip.tb_eq_ele_fabricante = value
                elif key == key_fornecedor:
                    tb_equip.tb_eq_ele_fornecedor = value
                elif key == key_grau_protecao:
                    tb_equip.tb_eq_ele_grau_protecao = value
                elif key == key_obs:
                    tb_equip.tb_eq_ele_obs = value
                elif key == key_ver and value:
                    tb_equip.tb_eq_ele_rev = value
                elif key == key_status:
                    if isinstance(value, TbStatus):
                        tb_equip.tb_eq_ele_id_stt = value
                elif key == key_tipo_carga:
                    if value == type_equip_motor or value == type_equip_painel or \
                            value == type_equip_carga_auxiliar or \
                            value == type_equip_trafo or value == type_equip_barramento:
                        tb_equip.tb_eq_ele_tipo = value
                elif key == key_gerar_cabo:
                    tb_equip.tb_eq_ele_gerar_cabo = True
            if is_lig_aux:
                tb_ali_aux.save()
            else:
                tb_equip.save()
        return tb_equip
    else:
        if tb_equip:
            tb_equip = tb_equip[first_element_queryset]
            try:
                tb_equip.delete()
                return True
            except:
                return False
    return False


def return_tb_io_trafo(Equip: TbEquipEletric, tensao, tipo_conexao, register=True):
    """
    Função para retornar as intradas e saídas do transformador
    :param Equip: obj() instancia de TbEquipEletric
    :param tensao: str() valor da tensão
    :param tipo_conexao: str() 'IN' ou 'OUT'
    :param register:  bool() padrão retorna uma instancia de TbIoTrafo, caso False exclui o registro
    :return: obj()
    """
    tb_io_trafo = TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=Equip, tb_io_trf_tensao=tensao,
                                           tb_io_trf_tipo=tipo_conexao)
    if register:
        if tb_io_trafo:
            return tb_io_trafo[first_element_queryset]
        else:
            tb_io_trafo = TbIoTrafo(tb_io_trf_id_eq_ele=Equip, tb_io_trf_tensao=tensao, tb_io_trf_tipo=tipo_conexao)
            tb_io_trafo.save()
            return tb_io_trafo
    else:
        if tb_io_trafo:
            tb_io_trafo = tb_io_trafo[first_element_queryset]
            try:
                tb_io_trafo.delete()
                return True
            except:
                return False
    return False


def return_tb_motor(Equip: TbEquipEletric, register=True, **kwargs):
    """
    Função para retornar instancia de TbMotor ou deletar esse registro no banco
    :param Equip: obj() instancia de TbEquipEletric
    :param register: bool() padrão retorna uma instancia de TbMotor, caso False exclui o registro
    :param kwargs: dict() informações do motor
    :return: obj() TbMotor
    """
    tb_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=Equip)
    if register:
        if tb_motor:
            tb_motor = tb_motor[first_element_queryset]
        else:
            tb_motor = TbInfoMotor(tb_info_motor_id_eq_ele=Equip)
            tb_motor.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == key_tipo_partida:
                    if isinstance(value, TbTipoPartida):
                        tb_motor.tb_info_motor_id_tp = value
                elif key == key_n_polos and value:
                    tb_motor.tb_info_motor_npolos = value
                elif key == key_ip_in:
                    tb_motor.tb_info_motor_ip_in = value
                elif key == key_tipo_rotor:
                    tb_motor.tb_info_motor_tipo_rotor = value
                elif key == key_fator_potencia_partida:
                    tb_motor.tb_info_motor_fp_partida = value
                elif key == key_tipo_motor:
                    tb_motor.tb_info_motor_tipo_motor = value
                elif key == key_carcaca:
                    tb_motor.tb_info_motor_carcaca = value
                elif key == key_rpm and value:
                    tb_motor.tb_info_motor_rotacao = value
            tb_motor.save()

        return tb_motor
    else:
        if tb_motor:
            tb_motor = tb_motor[first_element_queryset]
            try:
                tb_motor.delete()
                return True
            except:
                return False
    return False


def return_tb_cub(Equip: TbEquipEletric, nome_cubiculo, register=True):
    """
    Função para retornar instancia de TbCub ou deletar esse registro no banco
    :param Equip: obj() instancia de TbEquipEletricc
    :param nome_cubiculo: str() nome do cubiculo
    :param register: bool() padrão retorna uma instancia de TbCub, caso False exclui o registro
    :return:obj() TbCub
    """
    tb_cub = TbCub.objects.filter(tb_cub_id_eq_ele=Equip, tb_cub_nome=nome_cubiculo)
    if register:
        if tb_cub:
            return tb_cub[first_element_queryset]
        else:
            tb_cub = TbCub(tb_cub_id_eq_ele=Equip, tb_cub_nome=nome_cubiculo)
            tb_cub.save()
            return tb_cub
    else:
        if tb_cub:
            tb_cub = tb_cub[first_element_queryset]
            try:
                tb_cub.delete()
                return True
            except:
                return False
    return False


def return_tb_gav(Cub: TbCub, nome_gaveta, register=True, tb_gav_reserve=0):
    """
    Função para retornar instancia de TbGav ou deletar esse registro no banco
    :param tb_gav_reserve: bool() variavel para setar a reserva da gaveta
    :param Cub: obj() instancia de TbCub
    :param nome_gaveta:str() nome da gaveta
    :param register: bool() padrão retorna uma instancia de TbGav, caso False exclui o registro
    :return:obj()
    """
    tb_gav = TbGav.objects.filter(tb_gav_id_cub=Cub, tb_gav_nome=nome_gaveta)
    if register:
        if tb_gav:
            tb_gav = tb_gav[first_element_queryset]
        else:
            tb_gav = TbGav(tb_gav_id_cub=Cub, tb_gav_nome=nome_gaveta)
            tb_gav.save()

        if tb_gav_reserve is not None:
            tb_gav.tb_gav_reserve = tb_gav_reserve
            tb_gav.save()
        return tb_gav
    else:
        if tb_gav:
            tb_gav = tb_gav[first_element_queryset]
            try:
                tb_gav.delete()
                return True
            except:
                return False
    return False


def return_tb_tag_sub_area(SubArea: TbSubArea, Tag, register=True, replace_if_exists=True):
    """
    Função para registrar a sub area de uma determinada tag
    :param SubArea: obj() instancia de TbSubArea
    :param Tag: str() string com informação da tag
    :param register: bool() padrão retorna uma instancia de TbGav, caso False exclui o registro
    :return: obj() Retorna o registro de TbEquipSubArea
    """
    tb_tag_sub_area = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=SubArea.tb_sub_area_id_area.tb_area_id_os_p,
        tb_eq_sub_area_tag=Tag)
    if register:
        if tb_tag_sub_area.exists() and replace_if_exists:
            for index, obj in enumerate(tb_tag_sub_area):
                obj.delete()
        else:
            if not replace_if_exists and tb_tag_sub_area.exists():
                tb_tag_sub_area = tb_tag_sub_area[first_element_queryset]
                return tb_tag_sub_area
        tb_tag_sub_area = TbEquipSubArea(tb_eq_sub_area_id_sub_area=SubArea, tb_eq_sub_area_tag=Tag)
        tb_tag_sub_area.save()
        return tb_tag_sub_area
    else:
        if tb_tag_sub_area:
            for index, obj in enumerate(tb_tag_sub_area):
                obj.delete()
            return True
        else:
            return False


def return_acessorio_equip(Equip: TbEquipEletric, acess_os: TbAcessoriosOs):
    """
    Função para registrar em TbAcessorioEquip
    :param Equip: obj() -> Equipamento
    :param acess_os: obj() AcessorioOs
    :return: Obj
    """
    obj = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=Equip, tb_ace_eqp_id_acess_os=acess_os)

    if obj.exists():
        return obj[first_element_queryset]
    else:
        obj = TbAcessorioEqp(tb_ace_eqp_id_eqp=Equip, tb_ace_eqp_id_acess_os=acess_os)
        obj.save()
        return obj


def find_area_sub_area_by_os_tag(Os: TbOsProjeto, Tag):
    """
    Função para achar area e subarea de uma tag cadastrada em uma determinada OS
    :param Os: obj() instancia de TbOsProjeto
    :param Tag: str() tag do equipamento
    :return: tuple() (area, subarea)
    """
    tb_obj_tag_subarea = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=Os, tb_eq_sub_area_tag=Tag)
    if tb_obj_tag_subarea.exists():
        tb_obj_tag_subarea = tb_obj_tag_subarea[first_element_queryset]
        sub_area_nome = tb_obj_tag_subarea.tb_eq_sub_area_id_sub_area.tb_sub_area_nome
        area_nome = tb_obj_tag_subarea.tb_eq_sub_area_id_sub_area.tb_sub_area_id_area.tb_area_nome
        return area_nome, sub_area_nome
    else:
        return None, None


def return_tipo_alimentacao(nome, desc=None, search=False):
    """
    Função para inserir na tablela de tipo de alimentação
    :param nome:  str() nome do tipo de alimentação
    :param desc: str() descrição do tipo de alimentacao
    :param search: bool() valiavel para pesquisar casi = true
    :return: obj() TbTipoAlimentacao
    """
    tipo_alimentacao = TbTipoAlimentacao.objects.filter(tb_tali_nome=nome)
    if tipo_alimentacao.exists():
        tipo_alimentacao = tipo_alimentacao[first_element_queryset]
        if not search and desc:
            tipo_alimentacao.tb_tali_desc = desc
            tipo_alimentacao.save()
        return tipo_alimentacao
    else:
        if search:
            return None
        else:
            tipo_alimentacao = TbTipoAlimentacao(tb_tali_nome=nome, tb_tali_desc=desc)
            tipo_alimentacao.save()
            return tipo_alimentacao


def return_tipo_partida(nome):
    """
    Função para retornar instancia do tipo de partida
    :param nome: str() nome do tipo de partida
    :return: obj() TbTipoPartida
    """
    tipo_partida = TbTipoPartida.objects.filter(tb_tp_nome=nome)
    if tipo_partida.exists():
        return tipo_partida[first_element_queryset]


def return_type_funcoes(funcao):
    """
    função para retornar o tipo da função se estiver cadastrada no banco
    :param funcao: str() nome da função
    :return: str() None, 'ALIMENTACAO', 'SINAL', 'ACESSORIO'
    """
    ret_funcao = TbFuncaoGeral.objects.filter(tb_fg_nome=funcao)
    if ret_funcao:
        ret_funcao = ret_funcao[first_element_queryset]
        value = ret_funcao.tb_fg_tipo
    else:
        value = None
    return value


@shared_task(bind=True, name='weba1.eletrica.import_plan_cargas')
def import_cargas(self, diretorio_temp, os, debug=False):
    """
    Função para inserir as cargas dentro do banco de dados
    :param self: Parametro não precisa ser passado, é usado internamente para uso de @shared_task
    :param diretorio_temp: str() diretório onde o relatório de saída irá ficar
    :param os: str() informação da OS
    :param debug: bool() parametro para que a função possa ser debugada
    :return: str() diretório com o relatório gerado
    """
    # pega as informações da OS
    ob_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
    if ob_os:
        ob_os = ob_os[first_element_queryset]
    else:
        return None

    if not debug:
        progress = ProgressRecorder(import_cargas)
        progress.set_progress(1, 3, 'Abrindo o excel')
    # Fas algumas transformações importantes para o inicio da importação essas
    # transformações consistem em transformar o nome em objetos
    dataframe_equip_ele = pandas.read_excel(diretorio_temp, header=index_row_header_plan_import,
                                            names=header_import_equipamentos)
    dataframe_equip_ele = dataframe_equip_ele.drop(invalid_index, axis=axis_x)
    dataframe_equip_ele = dataframe_equip_ele.where(pd.notnull(dataframe_equip_ele), '')
    dataframe_equip_ele[column_aux_import_tipo_funcao] = [return_type_funcoes(i) for i in
                                                          dataframe_equip_ele[column_funcao]]
    dataframe_equip_ele[column_funcao] = [return_tb_funcao(i[column_funcao], tipo_funcao_alimentacao, only_data=True)
                                          for index, i in dataframe_equip_ele.iterrows()]
    dataframe_equip_ele[column_aux_import_funcao_os] = [return_tb_funcao_os(i[column_funcao], ob_os) for index, i in
                                                        dataframe_equip_ele.iterrows()]
    dataframe_equip_ele[column_aux_import_os] = [ob_os for i in dataframe_equip_ele[column_funcao]]
    dataframe_equip_ele[column_area] = [return_tb_area(ob_os, i) for i in dataframe_equip_ele[column_area]]
    dataframe_equip_ele[column_sub_area] = [return_tb_sub_area(i[column_area], i[column_sub_area]) for index, i in
                                            dataframe_equip_ele.iterrows()]
    dataframe_equip_ele[column_aux_import_tipo_alimentacao] = [
        return_tipo_alimentacao(i[column_tipo_ligacao], search=True) for index, i in dataframe_equip_ele.iterrows()]
    dataframe_equip_ele[column_aux_duplicated] = dataframe_equip_ele.duplicated(
        subset=[column_tag_projeto, column_funcao, column_tag_alimentador], keep=False)

    ###################### Tirando todos os espaços das colunas que são numerais ##################################
    for column in list_column_numeric:
        dataframe_equip_ele[column] = [str(i[column]).replace(" ", '') for index, i in dataframe_equip_ele.iterrows()]

    # Parte mais importante da importante, a função check_alimentação retorna os possiveis erros que estão na planilha
    dataframe_equip_ele[column_aux_status_check] = check_alimentacao(dataframe_equip_ele)

    if not debug:
        progress.set_progress(2, 3, 'Tratando os dados')

    ctrl = 1  # variável de controle para verificar se os status recebidos de check_alimentação é um status de ERRO
    # se houver algum problema ela muda para o zero

    list_bad_status = TbProblemStatusPro.objects.filter(
        tb_psttp_status=error_status_import)  # pesquisa status que foram cadastrados como erro
    for i, row in dataframe_equip_ele.iterrows():
        status = row[column_aux_status_check]
        list_only_errors = []
        for stt in status:
            if stt in list_bad_status:
                list_only_errors.append(stt)
                ctrl = 0
        row[column_aux_status_check] = list_only_errors

    if ctrl:  # se não houver nenhum problema na durante a verificação ele entra nesse if
        # aqui está tratando os dados para tirar números problemáticos
        dataframe_equip_ele[column_tipo_partida] = [return_tipo_partida(vlr[column_tipo_partida]) for i, vlr in
                                                    dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_kw] = [convert_to_num(vlr[column_pot_kw]) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_kva] = [convert_to_num(vlr[column_pot_kva]) for i, vlr in
                                               dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_cv] = [convert_to_num(vlr[column_pot_cv]) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_corrente] = [convert_to_num(vlr[column_corrente]) for i, vlr in
                                                dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_tensao] = [convert_to_num(vlr[column_tensao], is_trafo=True) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_fator_potencia_partida] = [convert_to_num(vlr[column_fator_potencia_partida]) for
                                                              i, vlr in dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]] = \
            dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]].fillna(
                0)

        # dataframe_equip_ele = tidy_up_tag_alimentado(dataframe_equip_ele)

        put_dados(dataframe_equip_ele)  # chama a função que insere no banco
        if not debug:
            progress.set_progress(3, 3, 'Concluido')
        path = show_problems(dataframe_equip_ele)
        dict_path = {'path': path, 'status': 'Success'}
        return dict_path
    else:
        path = show_problems(dataframe_equip_ele)
        dict_path = {'path': path, 'status': 'Failure'}
        return dict_path


def check_equip(row):
    """
    Função que verifica se os equipamentos elétricos estão em condições de serem inseridos no banco
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    QSetEquip = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=row[column_aux_import_os],
                                              tb_eq_ele_tag=row[column_tag_projeto])
    if QSetEquip:
        Equip = QSetEquip[first_element_queryset]
        if Equip.tb_eq_ele_id != row[column_id]:
            return TbProblemStatusPro.objects.get(
                tb_psttp_cod=code_status_id_dif)  # Há uma diferença entre o id equipamento cadastrado
        else:
            if Equip.change_tipo(row[column_tipo_carga]):
                return TbProblemStatusPro.objects.get(
                    tb_psttp_cod=code_status_dif_db)  # O tipo do equipamento cadastrado anteriormente está diferente

            for key, value in DeParaEquip.items():
                old_value = getattr(Equip, value, 'Problema com a inserção')
                new_value = row[key]
                if old_value != new_value:
                    return TbProblemStatusPro.objects.get(
                        tb_psttp_cod=code_status_equip_no_change)  # Não houve uma alteração nos dados do equipamento
            return TbProblemStatusPro.objects.get(
                tb_psttp_cod=code_status_equip_no_change)  # houve uma alteração nos dados do equipamento
    else:
        if row[column_id]:  # and row[tag]:
            EquipById = TbEquipEletric.objects.filter(tb_eq_ele_id=row[column_id],
                                                      tb_eq_ele_id_os_p=row[column_aux_import_os])
            if not EquipById.exists():
                return TbProblemStatusPro.objects.get(
                    tb_psttp_cod=code_status_id_not_found)  # O id que consta na planilha não está no banco
            else:
                return TbProblemStatusPro.objects.get(
                    tb_psttp_cod=code_status_tag_change)  # Tag mudou nessa versão da planilha
        return None  # TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_no_equip_register)  # Não há equipametos com essa tag cadastrados no banco


def check_conection(row):
    """
    Verifica se a ligação já existe no banco
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if not row[column_tag_projeto] or not row[column_tipo_carga]:
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_no_tag)
    if not row[column_tag_alimentador] or not row[column_tipo_alimentador]:
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_no_tag)

    EquipOrig = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=row[column_aux_import_os],
                                              tb_eq_ele_tag=row[column_tag_projeto],
                                              tb_eq_ele_tipo=row[column_tipo_carga])
    EquipDest = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=row[column_aux_import_os],
                                              tb_eq_ele_tag=row[column_tag_alimentador],
                                              tb_eq_ele_tipo=row[column_tipo_alimentador])

    if EquipOrig:
        EquipOrig = EquipOrig[first_element_queryset]
    else:
        return None  # TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_no_link_register)  # Não há uma ligação cadastrada pois um dos equipamentos não está cadastrada

    if EquipDest:
        EquipDest = EquipDest[first_element_queryset]
    else:
        return TbProblemStatusPro.objects.get(
            tb_psttp_cod=code_status_no_link_register)  # Não há uma ligação cadastrada pois um dos equipamentos não está cadastrada

    QSetLigL = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=EquipOrig, tb_lig_id_dest_eq_ele=EquipDest)
    if QSetLigL:
        QSetLigL = QSetLigL[0]

        GavOrig = QSetLigL.tb_lig_id_orig_gav
        if GavOrig:
            CubOrig = GavOrig.tb_gav_id_cub
        else:
            CubOrig = None

        GavDest = QSetLigL.tb_lig_id_dest_gav
        if GavDest:
            CubDest = GavDest.tb_gav_id_cub
        else:
            CubDest = None
        CubInPlanOrig, GavInPlanOrig = None, None
        CubInPlanDest, GavInPlanDest = None, None

        if row[column_cub_gav_saida] and str(row[column_cub_gav_saida]).find(
                '/') != -1:  # se o campo de cubiculo e gaveta não estiver vazio e a string ter um '/'
            CubInPlanOrig, GavInPlanOrig = tuple(str(row[column_cub_gav_saida]).split('/'))

            if GavOrig and CubOrig:
                if not (
                        GavOrig.tb_gav_nome == GavInPlanOrig and CubOrig.tb_cub_nome == CubInPlanOrig):  # o nome na planilha está diferente do banco
                    return TbProblemStatusPro.objects.get(
                        tb_psttp_cod=code_status_gav_modify)  # Houve uma modificação no cubículo e na gaveta necessário reinserir

        else:  # caso não haja informações sobre cubiculo e gaveta na planilha ou essas informações estão corrompidas

            if isinstance(row[column_cub_gav_saida], str) and str(
                    row[column_cub_gav_saida]).strip():  # se a string do cubiculo e gaveta está corrompido
                return TbProblemStatusPro.objects.get(
                    tb_psttp_cod=code_status_gav_name_problem)  # Cubiculo e gaveta estão escritos de forma errada
            else:  # se caso não haja informações na planilha
                if GavOrig and CubOrig:
                    if GavOrig.tb_gav_nome or CubOrig.tb_cub_nome:  # Se caso não haja dados na planilha mas haja anteriomente no banco
                        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_is_gav)

        if row[column_cub_gav_ent] and str(row[column_cub_gav_ent]).find(
                '/') != -1:  # se o campo de cubiculo e gaveta não estiver vazio e a string ter um '/'
            CubInPlanDest, GavInPlanDest = tuple(str(row[column_cub_gav_ent]).split('/'))

            if GavDest and CubDest:
                if not (
                        GavDest.tb_gav_nome == GavInPlanDest and CubDest.tb_cub_nome == CubInPlanDest):  # o nome na planilha está diferente do banco
                    return TbProblemStatusPro.objects.get(
                        tb_psttp_cod=code_status_gav_modify)  # Houve uma modificação no cubículo e na gaveta necessário reinserir

        else:  # caso não haja informações sobre cubiculo e gaveta na planilha ou essas informações estão corrompidas
            if isinstance(row[column_cub_gav_ent], str) and str(
                    row[column_cub_gav_ent]).strip():  # se a string do cubiculo e gaveta está corrompido
                return TbProblemStatusPro.objects.get(
                    tb_psttp_cod=code_status_gav_name_problem)  # Cubiculo e gaveta estão escritos de forma errada
            else:  # se caso não haja informações na planilha
                if GavDest and CubDest:
                    if GavDest.tb_gav_nome or CubDest.tb_cub_nome:  # Se caso não haja dados na planilha mas haja anteriomente no banco
                        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_is_gav)

        return TbProblemStatusPro.objects.get(
            tb_psttp_cod=code_status_there_is_link)  # Há um link entre os equipamentos
    return TbProblemStatusPro.objects.get(
        tb_psttp_cod=code_status_no_link_in_db)  # Os dois equipamentos estão cadastrados porém não há uma ligação entre os dois


def check_tipo_equip(row):
    """
    Função para verificar se o tipo do equipamento é condizente com aquilo que está no banco
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    # se tanto o equipamento de origem quanto o de destino tiverem tipos não reconhecidos então ele retorna a TbProblemStatus
    type_equip = row[column_tipo_carga]
    type_alimentador = row[column_tipo_alimentador]
    if not (type_equip in list_type_equip):
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_invalid_type_equip)
    if not (type_alimentador in list_type_equip_aliment):
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_invalid_type_equip)


def check_signal(row):
    """
    Função que verifica se há alguma informação na coluna de sinal quando a função é do tipo sinal
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if row[column_aux_import_tipo_funcao] == tipo_funcao_sinal:
        if not row[column_sinal]:
            return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_sinal_value_is_invalid)


def check_acessorios(row):
    """
    Função que verifica se há alguma informação na coluna de acessorios quando a função é do tipo acessorios
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if row[column_aux_import_tipo_funcao] == tipo_funcao_acessorio:
        if not row[column_acessorio]:
            return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_acessorio_value_is_invalid)


def check_duplicated(row):
    """
    Função que verifica se há alguma informação na coluna de acessorios quando a função é do tipo acessorios
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if row[column_aux_duplicated]:
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_duplicated)


def get_tipo_partida(Motor: TbInfoMotor):
    """
    Função para retornar o nome do tipo de partida a partir de uma instancia do tb_info_motor
    :param row: obj() instancia de TbInfoMotor
    :return: str() Nome do tipo de partida
    """
    if Motor.tb_info_motor_id_tp:
        return Motor.tb_info_motor_id_tp.tb_tp_nome


def check_tipo_alimentacao(row):
    """
    Função que verifica se o tipo de alimentação está dentro do banco
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if not row[column_aux_import_tipo_alimentacao]:
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_tipo_alim)


def check_alimentacao(data_alim: DataFrame):
    """
    Função que verifica todos os possiveis problemas da planilha enviada e cria uma lista com esses problemas
    :param data_alim: dataframe vindo da planilha
    :return: list() retorna lista com os Objetos de TbProblemStatusPro
    """
    list_status = list()
    for index, row in data_alim.iterrows():
        status = list()
        if not row[column_aux_import_tipo_funcao]:
            status.append(TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_no_funcao))
        result = check_equip(row)
        if result:
            status.append(result)
        result = check_conection(row)
        if result:
            status.append(result)
        result = check_tipo_equip(row)
        if result:
            status.append(result)
        result = check_signal(row)
        if result:
            status.append(result)
        result = check_acessorios(row)
        if result:
            status.append(result)
        result = check_columns_numeric(row)
        if result:
            status.extend(result)
        result = check_partida(row)
        if result:
            status.append(result)
        result = check_duplicated(row)
        if result:
            status.append(result)
        result = check_tipo_alimentacao(row)
        if result:
            status.append(result)
        list_status.append(status)
    return list_status


def convert_to_num(string, is_trafo=False):
    """
    Função para converter uma string para número, considera a questão do transformador que é uma string que pode ser splitada por ';'
    :param string: str() valor que se deseja converter
    :param is_trafo: bool() se for True, valor é splitado por ';'
    :return:
    """
    vec_num = list()
    if string:
        try:
            if is_trafo:
                vec_str = str(string).split(';')
                for value in vec_str:
                    vec_num.append(float(value))
                return vec_num
            else:
                return float(str(string).replace(',', '.'))
        except:
            return None
    else:
        return None


def return_gav_in_equip(Equip: TbEquipEletric, cub_gav):
    """
    Função para cadastrar gaveta e cubiculo no equipamento e retornar TbGav
    :param Equip: obj() Objeto de TbEquipEletric
    :param cub_gav: str() string no formato 'cub/gav'
    :return:
    """
    split_cub_gav = str(cub_gav).strip().split('/')
    Cub, Gav = None, None
    if len(split_cub_gav) == len_gav_plus_cub:
        CubOr = return_tb_cub(Equip, split_cub_gav[index_cub])
        Gav = return_tb_gav(CubOr, split_cub_gav[index_gav])
    return Gav


def put_dados(dataframe: DataFrame):
    """
    Função que recebe o dataframe de cargas já tratado e insere no banco
    :param dataframe: DataFrame() dados da planilha
    :return: None
    """
    TbEquip = None
    for i, row in dataframe.iterrows():
        TbEquip = None
        if row[column_id]:
            TbEquip = TbEquipEletric.objects.get(tb_eq_ele_id=row[column_id])

        return_tb_tag_sub_area(row[column_sub_area], row[column_tag_projeto])
        return_tb_tag_sub_area(row[column_sub_area], row[column_tag_alimentador], replace_if_exists=False)

        EquipOrig = return_tb_equip_eletric(row[column_aux_import_os], row[column_tag_projeto], row[column_tipo_carga],
                                            TipoLigacao=row[column_aux_import_tipo_alimentacao], register=True,
                                            TbEquip=TbEquip, **row)
        EquipDest = return_tb_equip_eletric(row[column_aux_import_os], row[column_tag_alimentador],
                                            row[column_tipo_alimentador], status=row[column_status])

        GavOr = return_gav_in_equip(EquipOrig, row[column_cub_gav_saida])
        GavDt = return_gav_in_equip(EquipDest, row[column_cub_gav_ent])
        sinal_equip = None
        acessorio_equip = None

        if row[column_tipo_carga] == type_equip_motor:
            Motor = return_tb_motor(EquipOrig, **row)
        if row[column_aux_import_tipo_funcao] == tipo_funcao_sinal:
            sinal = return_tb_sinais(row[column_sinal])
            sinal_equip = return_tb_sinais_os(sinal, row[column_aux_import_os])
        if row[column_aux_import_tipo_funcao] == tipo_funcao_acessorio:
            acessorio = return_tb_acessorios(row[column_acessorio])
            acessorio_equip = return_tb_acessorios_os(acessorio, row[column_aux_import_os])
            obj = return_acessorio_equip(EquipOrig, acessorio_equip)

        tb_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_tag=row[column_tag_projeto],
                                              tb_lig_id_fos=row[column_aux_import_funcao_os],
                                              tb_lig_id_dest_eq_ele__tb_eq_ele_tag=row[column_tag_alimentador])
        if not tb_ligacao.exists():
            return_tb_ligacao(EquipOrig, EquipDest, GavOrig=GavOr,
                              GavDest=GavDt, Sinal_os=sinal_equip, AcessOs=acessorio_equip,
                              FuncaoOs=row[column_aux_import_funcao_os],
                              TipoLigacao=row[column_aux_import_tipo_alimentacao], gera_cabos=True)
        else:
            tb_ligacao = tb_ligacao[first_element_queryset]
            tb_ligacao.tb_lig_id_orig_gav = GavOr
            tb_ligacao.tb_lig_id_dest_gav = GavDt
            tb_ligacao.tb_lig_id_acess_os = acessorio_equip
            tb_ligacao.tb_lig_id_sos = sinal_equip
            tb_ligacao.tb_lig_id_tali = row[column_aux_import_tipo_alimentacao]
            tb_ligacao.save()


def show_problems(dataframe: DataFrame, tempate_eletrica=False):
    """
    Função que gera um excel com os status dos warnings e erros que deram durante a verificação dos dados
    :param tempate_eletrica: bool() parametro para diferenciar template eletrica com template SEA
    :param dataframe: DataFrame() dados
    :return:str() retorna o caminho onde o excel foi salvo
    """
    dataframe.reset_index(drop=True, inplace=True)
    dataframe[column_area] = [i.tb_area_nome if i else None for i in dataframe[column_area]]
    dataframe[column_sub_area] = [i.tb_sub_area_nome if i else None for i in dataframe[column_sub_area]]
    if not tempate_eletrica:
        dataframe[column_funcao] = [i.tb_fg_nome if i else None for i in dataframe[column_funcao]]
        dataframe[column_aux_import_funcao_os] = [i.tb_fos_id_fg.tb_fg_desc if i else None for i in
                                                  dataframe[column_aux_import_funcao_os]]
    dataframe[column_aux_import_os] = [i.tb_os_p_num if i else None for i in dataframe[column_aux_import_os]]

    dataframe[column_aux_import_tipo_alimentacao] = [i.tb_tali_nome if i else None for i in
                                                     dataframe[column_aux_import_tipo_alimentacao]]

    list_status = [None for i in dataframe[column_aux_status_check]]
    list_style = [None for i in dataframe[column_aux_status_check]]

    for index, list_value in enumerate(dataframe[column_aux_status_check]):
        list_style[index] = class_bootstrap_success  # leva do backend informações de coloração para a planilha
        string_status = str()
        for j in list_value:
            if j.tb_psttp_status == error_status_import:  # se caso houver um dos objetos de status que são erro ele altera a cor da linha na no frontend
                list_style[index] = class_bootstrap_danger
            string_status += j.tb_psttp_desc + ', '
        list_status[index] = string_status
    dataframe[column_aux_style] = list_style
    dataframe[column_aux_status_check] = list_status
    if not tempate_eletrica:
        dataframe.drop(columns=[column_aux_import_funcao_os], axis=axis_y)

    dataframe.rename(
        columns={column_aux_duplicated: key_duplicado, column_aux_status_check: key_sta_ali, key_ver: key_rev},
        inplace=True)
    new_temp = create_path()
    path = str(new_temp) + '\\' + arq_import_equipamentos
    path_not_styles = str(new_temp) + '\\' + name_file_export_table_errors
    dataframe.to_excel(path)
    df_not_col_styles = dataframe.drop([column_aux_style], axis=axis_y, inplace=False)
    df_not_col_styles.to_excel(path_not_styles)
    return {'path_styles': path, 'path_not_styles': path_not_styles}


@shared_task(bind=True, name='weba1.eletrica.export_plan_cargas')
def export_plan(self, os_num, area, debug=False):
    """
    Função para montar o mapa de preenchimento e inserir dentro da planilha os valores que estão no banco de dados
    há algumas outras informações sobre map_plan_import_equipamentos em defines.py
    :param self: não é utilizado, paramentro necessário somente por @shared_task
    :param os_num: str() numero da os
    :param area: str() numero da area
    :param debug: bool() paramentro para se debugar a task
    :return: str() retorna os valores
    """
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=os_num)
    list_tags_equips = [i.tb_eq_sub_area_tag for i in TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area)]
    map_to_fill = list()
    # criando a parte do mapa para ser preenchido as informações de OS
    map_to_fill.append({key_row: row_plan_carga_os, key_column: column_plan_carga_os, key_value: [TbOs.tb_os_p_num]})
    map_to_fill.append(
        {key_row: row_plan_carga_projeto, key_column: column_plan_carga_projeto, key_value: [TbOs.tb_os_p_projeto]})
    map_to_fill.append(
        {key_row: row_plan_carga_clente, key_column: column_plan_carga_cliente, key_value: [TbOs.tb_os_p_cliente]})

    QSetligList = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                           tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=list_tags_equips)
    if not debug:
        progress = ProgressRecorder(export_plan)
        progress.set_progress(1, 3, 'Iniciando a exportação')
    # parte para colocar as informações de cargas na planilha.
    map_to_fill.append({**map_plan_import_equipamentos[column_id].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_id for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_area].copy(), **{
        key_value: [find_area_sub_area_by_os_tag(TbOs, i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[tuple_select_area] for i
                    in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_sub_area].copy(), **{
        key_value: [find_area_sub_area_by_os_tag(TbOs, i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[tuple_select_sub_area] for
                    i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_projeto].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_cliente].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag_cliente for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_carga].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_funcao].copy(), **{
        key_value: [i.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_ligacao].copy(), **{
        key_value: [i.tb_lig_id_tali.tb_tali_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_desc_pt].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_pt if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_desc for i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_desc_en].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_en for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fluxograma].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fluxograma for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_detalhe_tipico].copy(),
         **{key_value: [funcao_find_detalhe_tip_of_motor(i.tb_lig_id_orig_eq_ele) for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_localizacao].copy(),
         **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_local_planta for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_status].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_kw].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kw if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_kw for
                            i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_kva].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kva if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_kva
                            for i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_cv].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_cv if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_cv for
                            i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_corrente].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_corrente if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_corrente for i
                            in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tensao].copy(), **{key_value: [';'.join(
        [str(j.tb_io_trf_tensao) for j in
         TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=i.tb_lig_id_orig_eq_ele).order_by(
             'tb_io_trf_tensao').reverse()]) if i.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo == type_equip_trafo else
                                                                                             i.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else TbAlimentacaoAux.objects.get(
                                                                                                 tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                                                                 tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_tensao
                                                                                             for i in
                                                                                             QSetligList]}})

    map_to_fill.append({**map_plan_import_equipamentos[column_fator_potencia].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_fp if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_fp for i
                            in QSetligList]}})
    if not debug:
        progress.set_progress(2, 3, 'Um pouco mais de paciencia!')
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_rendimento].copy(), **{key_value: [None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_rpm].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_rotacao if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_n_polos].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_npolos if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_ip_in].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_ip_in if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_t_rotor].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_tipo_rotor if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_fator_potencia_partida].copy(), **{key_value: [TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_fp_partida if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_carcaca].copy(), **{key_value: [TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_carcaca if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_tipo_partida].copy(),
         **{key_value: [get_tipo_partida(TbInfoMotor.objects.get(
             tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele)) if TbInfoMotor.objects.filter(
             tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_motor].copy(), **{key_value: [
        TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_tipo_motor if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_forma_constru].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_forma_construtiva for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fabricante].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fabricante for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fornecedor].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fornecedor for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_grau_protecao].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_grau_protecao for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_alimentador].copy(),
                        **{key_value: [i.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_alimentador].copy(),
                        **{key_value: [i.tb_lig_id_dest_eq_ele.tb_eq_ele_tipo for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_tensao_alimentador].copy(), **{key_value: [None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_cub_gav_saida].copy(), **{key_value: [
        f'{TbCub.objects.get(tb_cub_id=i.tb_lig_id_orig_gav.tb_gav_id_cub.tb_cub_id).tb_cub_nome}/{TbGav.objects.get(tb_gav_id=i.tb_lig_id_orig_gav.tb_gav_id).tb_gav_nome}' if i.tb_lig_id_orig_gav else None
        for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_cub_gav_ent].copy(), **{key_value: [
        f'{TbCub.objects.get(tb_cub_id=i.tb_lig_id_dest_gav.tb_gav_id_cub.tb_cub_id).tb_cub_nome}/{TbGav.objects.get(tb_gav_id=i.tb_lig_id_dest_gav.tb_gav_id).tb_gav_nome}' if i.tb_lig_id_dest_gav else None
        for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_sinal].copy(), **{
        key_value: [i.tb_lig_id_sos.tb_sos_id_sinais.tb_sinais_nome if i.tb_lig_id_sos else None for i in
                    QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_acessorio].copy(), **{
        key_value: [i.tb_lig_id_acess_os.tb_acess_os_id_acess.tb_acess_nome if i.tb_lig_id_acess_os else None for i in
                    QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_obs].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_obs for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_ver].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_rev for i in QSetligList]}})
    file_path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                            app_name,
                            arq_import_equipamentos)

    if not debug:
        progress.set_progress(3, 3, 'Finalizando o arquivo')
    # Cria a pasta temporária.
    tmp = create_path()
    shutil.copy(file_path, tmp, follow_symlinks=True)
    file_path_temp = tmp + '\\' + arq_import_equipamentos
    path_file_import = fill_excel(file_path_temp, map_to_fill)
    return path_file_import


def fill_excel(path_arq_import, map_to_fill: list):
    """
    Função para preencher o excel a partir do mapa de preenchimento
    :param path_arq_import: str() caminho de importação
    :param map_to_fill: dict() mapa de preencimento baseado em map_plan_import_equipamentos
    :return: str() retorna o caminho do arquivo
    """
    workbook = openpyxl.load_workbook(path_arq_import)
    sheet = workbook.active
    for dict_map in map_to_fill:
        row_position = dict_map[key_row]
        column_position = dict_map[key_column]
        values_list = dict_map[key_value]
        for index, value in enumerate(values_list):
            sheet.cell((row_position + index), column_position, value=value)
    workbook.save(path_arq_import)
    workbook.close()
    return path_arq_import


def replace_no_data_per_none(Dict):
    for key in Dict:
        if Dict[key] == '' or Dict[key] == 'none':
            Dict[key] = None
    return Dict


def register_acess_in_eqp(list_id_acess, Equip: TbEquipEletric):
    """
    Registra ou atualiza os acessorios do equipamento
    param: list_id_acess -> Lista de ids dos acessorios que o usuario selecionou no front end
    param: Equip -> Objeto de TbEquipEletric
    return: None
    """
    list_id_acess_alter = [int(i) for i in list_id_acess]
    search_acess_in_equip = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=Equip)
    IdsAcessEqpDb = [obj_acess_eqp.tb_ace_eqp_id_acess_os.pk for obj_acess_eqp in search_acess_in_equip]
    for id_acess in IdsAcessEqpDb:
        if id_acess not in list_id_acess_alter:
            ListObjAcessEqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=Equip,
                                                            tb_ace_eqp_id_acess_os__tb_acess_os_id=id_acess)
            for ObjAcessEqp in ListObjAcessEqp:
                ObjAcessEqp.delete()

            ListSearchAcessLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip,
                                                          tb_lig_id_acess_os__tb_acess_os_id=id_acess)
            for SearchAcessLig in ListSearchAcessLig:
                SearchAcessLig.delete()
        else:
            # remove elemento da lista list_id_acess e tbm remove do banco
            continue
            # ObjAcess = TbAcessoriosOs.objects.get(pk=id_acess)
            # SearchAcessLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip, tb_lig_id_acess_os=ObjAcess)
            # if SearchAcessLig:
            #     ObjLig = SearchAcessLig[0]
            #     ObjLig.delete()
            # ObjAcessEqp = TbAcessorioEqp.objects.get(tb_ace_eqp_id_eqp=Equip, tb_ace_eqp_id_acess_os=ObjAcess)
            # ObjAcessEqp.delete()

    if len(list_id_acess) > 0:
        for id_acess_register in list_id_acess:
            ObjAcess = TbAcessoriosOs.objects.get(pk=id_acess_register)

            RegisterAcessEquip, status = TbAcessorioEqp.objects.update_or_create(tb_ace_eqp_id_eqp=Equip,
                                                                                 tb_ace_eqp_id_acess_os=ObjAcess)
            # RegisterAcessEquip.save()


def insert_or_update_equip(Equip, Motor, NumOs, tipo):
    """
    Função para registrar ou atualizar um equipamento
    :param Equip: dict() Informações do equipamento
    :param Motor: dict() Informações do motor
    :param NumOs: str() Número da Os
    :return msg_return: str() Mensagem avisando o que ocorreu na função, se foi atualizado ou inserido.
    """
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=NumOs)
    EquipAdjusted = replace_no_data_per_none(Equip)
    Status = None
    AreaEqp = None
    SubAreaEqp = None
    TipoAlim = None
    if EquipAdjusted['TypePn'] == 'PRIN':
        Status = TbStatus.objects.get(tb_stt_id=EquipAdjusted['Status'])
        AreaEqp = return_tb_area(TbOs, EquipAdjusted['Area'])
        SubAreaEqp = return_tb_sub_area(AreaEqp, EquipAdjusted['SubArea'])  # pega o objeto da sub area dentro da area
        TipoAlim = TbTipoAlimentacao.objects.get(tb_tali_nome=EquipAdjusted['TypePn'])
    else:
        TipoAlim = TbTipoAlimentacao.objects.get(tb_tali_nome=EquipAdjusted['TypePn'])
    if EquipAdjusted['Tensao']:
        EquipAdjusted['Tensao'] = [EquipAdjusted['Tensao']]
    dict_for_func = {column_tag_cliente: EquipAdjusted['TagCliente'], column_tipo_ligacao: EquipAdjusted['TypePn'],
                     column_desc_pt: EquipAdjusted['DescPT'], column_desc_en: EquipAdjusted['DescEN'],
                     column_fluxograma: EquipAdjusted['Fluxograma'], column_tag_alimentador: EquipAdjusted['TagEqp'],
                     column_status: Status, column_pot_kw: EquipAdjusted['PotKW'],
                     column_pot_kva: EquipAdjusted['PotKVA'],
                     column_pot_cv: EquipAdjusted['PotCV'], column_corrente: EquipAdjusted['PotA'],
                     column_tensao: EquipAdjusted['Tensao'],
                     column_fator_potencia: None, column_rendimento: None, column_obs: EquipAdjusted['Obs'],
                     column_forma_constru: EquipAdjusted['FConst'],
                     column_fabricante: EquipAdjusted['Fabricante'], column_fornecedor: EquipAdjusted['Fornecedor'],
                     column_grau_protecao: EquipAdjusted['GrProt'], column_localizacao: EquipAdjusted['LocalPlanta'],
                     column_ver: EquipAdjusted['Rev'], column_gerar_cabo: EquipAdjusted['gerar_cabo']}

    if tipo == 'Alterar':

        id_equip = Equip['IdEqp']
        if not id_equip:
            id_equip = 0
        else:
            id_equip = id_equip[first_element_list]
        VerifyTagExistsOs = TbEquipEletric.objects.filter(~Q(tb_eq_ele_id=id_equip),
                                                          tb_eq_ele_tag=EquipAdjusted['TagEqp'], tb_eq_ele_id_os_p=TbOs)
        if VerifyTagExistsOs:
            msg_return = f"{EquipAdjusted['TagEqp']} já existente, não é possível alterar!"
        else:
            ObjEqp = TbEquipEletric.objects.get(pk=EquipAdjusted['IdEqp'][0])
            try:
                if EquipAdjusted['TypePn'] == 'PRIN':
                    UpdateSubAreaTagEqp = return_tb_tag_sub_area(SubAreaEqp,
                                                                 ObjEqp.tb_eq_ele_tag)  # atualiza a sub area do equipamento e retorna o objeto de TbEquipSubArea
                    UpdateSubAreaTagEqp.tb_eq_sub_area_tag = EquipAdjusted['TagEqp']  # Atualiza a Tag da TbEquipSubArea
                    UpdateSubAreaTagEqp.save()
                    if EquipAdjusted['TipoEqp'] == 'TR':
                        register_saidas_in_trafo(ObjEqp, EquipAdjusted['saidas'])
                return_tb_equip_eletric(TbOs, EquipAdjusted['TagEqp'], EquipAdjusted['TipoEqp'], TipoAlim,
                                        register=True,
                                        TbEquip=ObjEqp, **dict_for_func)
                register_acess_in_eqp(EquipAdjusted['Acessorios'], ObjEqp)
                if EquipAdjusted['TipoEqp'] == 'MO':
                    MotorAdjusted = replace_no_data_per_none(Motor)
                    InfoMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=ObjEqp)
                    Tpartida = TbTipoPartida.objects.get(tb_tp_id=MotorAdjusted['TPartida'])
                    InfoMotor.tb_info_motor_id_tp = Tpartida
                    InfoMotor.tb_info_motor_npolos = MotorAdjusted['NPolos']
                    InfoMotor.tb_info_motor_rotacao = MotorAdjusted['Rot']
                    InfoMotor.tb_info_motor_ip_in = MotorAdjusted['IpIn']
                    InfoMotor.tb_info_motor_tipo_rotor = MotorAdjusted['TRotor']
                    InfoMotor.tb_info_motor_tipo_motor = MotorAdjusted['TMotor']
                    InfoMotor.tb_info_motor_carcaca = MotorAdjusted['Carcaca']
                    InfoMotor.tb_info_motor_fp_partida = MotorAdjusted['FpPartida']
                    InfoMotor.save()
                msg_return = f'{ObjEqp.tb_eq_ele_tag} Atualizado com sucesso!!'
            except IntegrityError:
                msg_return = EquipAdjusted[
                                 'TagEqp'] + ' ja existe, não podemos atualizar, tente novamente com outra Tag!!'

    elif tipo == 'Novo':
        VerifyTagExistsOs = TbEquipEletric.objects.filter(tb_eq_ele_tag=EquipAdjusted['TagEqp'], tb_eq_ele_id_os_p=TbOs)
        if VerifyTagExistsOs:
            msg_return = EquipAdjusted['TagEqp'] + ' ja existe, registre seu equipamento com uma outra Tag'
        else:
            Eqp = return_tb_equip_eletric(TbOs, EquipAdjusted['TagEqp'], EquipAdjusted['TipoEqp'],
                                          TipoAlim, register=True, TbEquip=None, **dict_for_func)
            register_acess_in_eqp(EquipAdjusted['Acessorios'], Eqp)
            if EquipAdjusted['TypePn'] == 'PRIN':
                return_tb_tag_sub_area(SubAreaEqp, Eqp.tb_eq_ele_tag)
                if EquipAdjusted['TipoEqp'] == 'TR':
                    register_saidas_in_trafo(Eqp, EquipAdjusted['saidas'])
            if EquipAdjusted['TipoEqp'] == 'MO':
                MotorAdjusted = replace_no_data_per_none(Motor)
                Tpartida = TbTipoPartida.objects.get(tb_tp_id=MotorAdjusted['TPartida'])
                RegisterInfoMotor = TbInfoMotor(tb_info_motor_id_eq_ele=Eqp, tb_info_motor_id_tp=Tpartida,
                                                tb_info_motor_npolos=MotorAdjusted['NPolos'],
                                                tb_info_motor_rotacao=MotorAdjusted['Rot'],
                                                tb_info_motor_ip_in=MotorAdjusted['IpIn'],
                                                tb_info_motor_tipo_rotor=MotorAdjusted['TRotor'],
                                                tb_info_motor_tipo_motor=MotorAdjusted['TMotor'],
                                                tb_info_motor_carcaca=MotorAdjusted['Carcaca'],
                                                tb_info_motor_fp_partida=MotorAdjusted['FpPartida'])
                RegisterInfoMotor.save()

            msg_return = f'{Eqp.tb_eq_ele_tag} registrado com sucesso!!'
    return msg_return


def register_saidas_in_trafo(ObjEqp, saidas):
    search_saidas_in_eqp = TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=ObjEqp)
    if search_saidas_in_eqp:
        for ObjIoTrafo in search_saidas_in_eqp:
            ObjIoTrafo.delete()
    for saida in saidas:
        ObjIoTrafo = TbIoTrafo(tb_io_trf_id_eq_ele=ObjEqp, tb_io_trf_tensao=saida, tb_io_trf_tipo='IN')
        ObjIoTrafo.save()


def verify_if_exists_link(Origem, Alimentador, Os):
    TagOrigem = Origem['tag_projeto']
    TagAlimentador = Alimentador['tag_alimentador']
    Funcao = Origem['funcao']
    OsObj = TbOsProjeto.objects.get(tb_os_p_num=Os)
    QsetLigacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_tag=TagOrigem,
                                           tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=OsObj,
                                           tb_lig_id_fos=Funcao,
                                           tb_lig_id_dest_eq_ele__tb_eq_ele_tag=TagAlimentador)
    mensage = ''
    if QsetLigacao.exists():
        mensage += 'Uma ligação semelhante já existe, troque a função ou a TAG'
    return mensage


def check_columns_numeric(row):
    """
    Função para verificar as colunas que são númericas
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    list_errors = []
    for i in list_column_numeric:
        if not is_number(row[i]) and (row[i] is not None) and row[i] != '':
            key = i
            if key == key_tensao:
                if convert_to_num(row[i], is_trafo=True):
                    continue
                else:
                    if key == column_ver:
                        key = 'rev'
                    obj_prob_stt = TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_invalid_value)
                    obj_prob_stt.tb_psttp_desc = str(obj_prob_stt.tb_psttp_desc) % str(key).replace('_', ' ').upper()
                    list_errors.append(obj_prob_stt)
            else:
                if key == column_ver:
                    key = 'rev'
                obj_prob_stt = TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_invalid_value)
                obj_prob_stt.tb_psttp_desc = str(obj_prob_stt.tb_psttp_desc) % str(key).replace('_', ' ').upper()
                list_errors.append(obj_prob_stt)

    return list_errors


def check_partida(row):
    """
    Função para verificar a coluna de IP/IN
    :param row: dict() linha do dataframe de importação
    :return: obj() Retorna uma instancia de TbProblemStatusPro
    """
    if (row[column_ip_in] == '' or not is_number(row[column_ip_in])) and row[column_tipo_carga] == type_equip_motor:
        return TbProblemStatusPro.objects.get(tb_psttp_cod=code_status_invalid_ip_in)


def is_number(value: str):
    """
    Função para verificar se o valor recebido é um numeral
    :param value: valor a ser verificado
    :return: bool() True para númeral, False para uma string qualquer
    """
    try:
        float(str(value).replace(' ', '').replace('.', '').replace(',', '.'))
        return True
    except ValueError:
        return False


def return_type_equip(Bool_PN, Bool_MO, Bool_CA, Bool_TR):
    """
    Função que recebe um booleano e verifica qual o tipo de equipamento, Trata dados do front-end
    :param Bool_PN: bool() -> Painel
    :param Bool_MO: bool() -> Motor
    :param Bool_CA: bool() -> Carga Auxiliar
    :param Bool_TR: bool() -> trafo
    :return:
    """
    if Bool_PN:
        return type_equip_painel
    elif Bool_TR:
        return type_equip_trafo
    elif Bool_MO:
        return type_equip_motor
    elif Bool_CA:
        return type_equip_carga_auxiliar


def exclude_conection(Id_Ligacao):
    """
    Função que exclui a ligação e passa pelos seguintes paços
    * excluir a ligação
    * mover gavetas para outro painel com o mesmo nome (origem e destino)
    * excluir gavetas do painel atual (origem e destino)
    * Exluit equipamentos (origem e destino)
    :param Id_Ligacao: int() id ta tabela TbLigacao
    :return: True -> Ação bem sucedida, False -> Mal sucedido
    """

    Ligacao = TbLigacao.objects.get(pk=Id_Ligacao)
    EquipOrig = Ligacao.tb_lig_id_orig_eq_ele
    EquipDest = Ligacao.tb_lig_id_dest_eq_ele

    try:
        with transaction.atomic():
            Ligacao.delete()
            if not check_other_link(EquipOrig, Id_Ligacao):
                transfer_cub_gav_to_other_equip(EquipOrig)
                delete_all_cub_gav_equip(EquipOrig)
                return_tb_motor(EquipOrig, register=False)
                delete_all_trafo(EquipOrig)
                EquipOrig.delete()

            if not check_other_link(EquipDest, Id_Ligacao):
                transfer_cub_gav_to_other_equip(EquipDest)
                delete_all_cub_gav_equip(EquipDest)
                return_tb_motor(EquipDest, register=False)
                delete_all_trafo(EquipDest)
                EquipDest.delete()

            return True
    except IntegrityError:
        return False


def transfer_cub_gav_to_other_equip(EquipEletr: TbEquipEletric):
    """
    Função para transferir todos os cubiculos e gavetas de um determinada equipamento para outro de mesmo nome
    :param EquipEletr: obj() Instancia de TbEquipEletric
    :return: None
    """
    Os = EquipEletr.tb_eq_ele_id_os_p
    tag_equip = EquipEletr.tb_eq_ele_tag
    OtherEquipEletric = TbEquipEletric.objects.filter(~Q(tb_eq_ele_id=EquipEletr.tb_eq_ele_id), tb_eq_ele_id_os_p=Os,
                                                      tb_eq_ele_tag=tag_equip, tb_eq_ele_tipo=type_equip_painel)
    QsetCubInEquip = TbCub.objects.filter(tb_cub_id_eq_ele=EquipEletr)

    if OtherEquipEletric.exists():
        OtherEquipEletric = OtherEquipEletric[first_element_queryset]
        for OldCub in QsetCubInEquip:
            OldGav = TbGav.objects.filter(tb_gav_id_cub=OldCub)
            if OldGav.exists():  # Garantia que se houver algum cubiculo sem gaveta esse erro não vai ser replicado
                OldGav = OldGav[first_element_queryset]
                NewCub = return_tb_cub(OtherEquipEletric, OldCub.tb_cub_nome)
                NewGav = return_tb_gav(NewCub, OldGav.tb_gav_nome, tb_gav_reserve=OldGav.tb_gav_reserve)


def delete_all_cub_gav_equip(EquipEletr: TbEquipEletric):
    """
    Função que deleta todas as gavetas e cubiculos em um determinado equipamento
    :param EquipEletr: obj() Intancia de TbEquipEletric
    :return: None
    """
    QsetCubInEquip = TbCub.objects.filter(tb_cub_id_eq_ele=EquipEletr)
    QsetGav = TbGav.objects.filter(tb_gav_id_cub__in=QsetCubInEquip)
    for OldGav in QsetGav:
        OldGav.delete()
    for OldCub in QsetCubInEquip:
        OldCub.delete()


def check_other_link(EquipEletr: TbEquipEletric, id_ligacao):
    """
    Função que verifica a existencia de outros registros na TbLigacao do equipamento passado como
    parametro
    :param EquipEletr: obj() instancia de TbEquipEletric
    :param id_ligacao: int() número referente ao id da ligação no banco
    :return:
    """
    id_equip_eletric = EquipEletr.tb_eq_ele_id
    QsetLigacao = TbLigacao.objects.filter(
        Q(tb_lig_id_orig_eq_ele=id_equip_eletric) | Q(tb_lig_id_dest_eq_ele=id_equip_eletric), ~Q(tb_lig_id=id_ligacao))
    if QsetLigacao.exists():
        return True
    else:
        return False


def delete_all_trafo(EquipEletr: TbEquipEletric):
    """
    Função que recebe uma instancia de TbEquipEletric e exclui todos os transformadores associados
    :param EquipEletr: obj() instancia de TbEquipEletric
    :return: None
    """
    QsetTrafo = TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=EquipEletr)
    for IoTrafo in QsetTrafo:
        IoTrafo.delete()


def clear_sinais_acess_ligacao(Ligacao: TbLigacao):
    Ligacao.tb_lig_id_orig_gav = None
    Ligacao.tb_lig_id_dest_gav = None
    Ligacao.tb_lig_id_acess_os = None
    Ligacao.tb_lig_id_sos = None
    Ligacao.save()


def create_morring_ci(func_os, morrings, os):
    """
    Função utilizada para criar as amarrações da classe de isolação com função por OS
    param func_os: id da função os no banco
    param morrings: Dicionario referenciado com os tipos de tensões e todas as amarrações que precisam ser feitas
    return: Mensagem de fim da execução para mandar pro front end
    """
    list_msg_return_create = []
    list_msg_return_update = []
    if func_os != 'ALL':  # verifica se não é para aplicar em todas as funções
        obj_func = TbFuncaoOs.objects.get(pk=func_os)  # pega o objeto da função OS
        for type in morrings:
            if morrings[type][
                'ci'] != 'none':  # verifica so um dos elementos pois se chegou no back-end é por que veio os 2 preenchidos
                obj_isol, obj_ci = get_obj_isol_ci(int(morrings[type]['isol']), int(
                    morrings[type]['ci']))  # pega obj de isolação e de classe de isolação
                verify_if_exists = TbClasseIsolIsol.objects.filter(tb_ci_iso_id_fos=obj_func,
                                                                   tb_ci_iso_id_ci__tb_ci_type=type)  # verifica se o tipo de tensão ja é existente naquela função
                if verify_if_exists:  # se existe atualiza para novas colocações
                    obj_exists = verify_if_exists[0]  # pega o garotão para atualizar seus atributos
                    if obj_exists.tb_ci_iso_id_ci != obj_ci:  # verifica se está diferente doq esta salvo no banco
                        obj_exists.tb_ci_iso_id_ci = obj_ci
                        if not type in list_msg_return_update:  # se o tipo de tensao ainda n tiver na lista adiciona
                            list_msg_return_update.append(type)
                    if obj_exists.tb_ci_iso_id_iso != obj_isol:  # verifica se está diferente doq esta salvo no banco
                        obj_exists.tb_ci_iso_id_iso = obj_isol
                        if not type in list_msg_return_update:  # se o tipo de tensao ainda n tiver na lista adiciona
                            list_msg_return_update.append(type)
                    obj_exists.save()  # salvezadaaaaaaa

                else:
                    register_morring(obj_isol, obj_ci, obj_func)
                    list_msg_return_create.append(type)
        if list_msg_return_create or list_msg_return_update:  # verifica se tem algo em alguma das 2 listas
            msg_return_create = []  # lista onde vai salvar as strings separadas de criação e atualização
            if list_msg_return_create:
                msg_return_create.append('Criada Classe de Isolação para ' + ', '.join(list_msg_return_create))
            if list_msg_return_update:
                msg_return_create.append('Atualizado Classe de Isolação para ' + ', '.join(list_msg_return_update))
            msg_return = ' e '.join(msg_return_create)
        else:
            msg_return = 'Nada Selecionado'

    else:  # cai aqui quando a pessoa seleciona todas as funções
        all_funcs = TbFuncaoOs.objects.filter(tb_fos_id_os__tb_os_p_num=os)  # pega todas as funções daquela OS
        for func in all_funcs:
            search_obj_in_morrings = TbClasseIsolIsol.objects.filter(
                tb_ci_iso_id_fos=func)  # pesquisa se tem amarrações nessa função
            if search_obj_in_morrings:  # se tiver deleta todas
                for obj_morring in search_obj_in_morrings:
                    obj_morring.delete()
            for type in morrings:
                if morrings[type][
                    'ci'] != 'none':  # verifica so um dos elementos pois se chegou no back-end é por que veio os 2 preenchidos
                    obj_isol, obj_ci = get_obj_isol_ci(int(morrings[type]['isol']), int(
                        morrings[type]['ci']))  # pega obj de isolação e de classe de isolação
                    register_morring(obj_isol, obj_ci,
                                     func)  # da pra cadastrar sem pau nenhum pois todas as amarrações foram excluidas
        msg_return = 'Atribuida as amarrações em todas as Funções!'
    return msg_return


def get_obj_isol_ci(isol, ci):
    """
    Funçãozinha que pega os objetos de isolação e classe de isolação
    param isol: id da isolação
    param ci: id da classe de isolação
    return: Objeto de isolação, Objeto da classe de isolação
    """
    obj_isol = TbIsol.objects.get(pk=isol)  # pega objeto de isolação
    obj_ci = TbClasseIsol.objects.get(pk=ci)  # pega objeto de classe de isolação
    return obj_isol, obj_ci


def register_morring(Isol: TbIsol, CI: TbClasseIsol, FuncaoOs: TbFuncaoOs):
    """
    Funçãozada que que registra as amarrações no Banco
    param Isol: Objeto da TbIsol
    param CI: Objeto da TbClasseIsol
    param FuncaoOs: Objeto da TbFuncaoOs
    return: None
    """
    register_morring = TbClasseIsolIsol(tb_ci_iso_id_ci=CI, tb_ci_iso_id_iso=Isol,
                                        tb_ci_iso_id_fos=FuncaoOs)  # amarra os 3 benditos
    register_morring.save()  # sarva


def create_form_cabo(id_func_os, NT, datas_bt, datas_mt, multipol, os):
    """
    Funçãozinha que cria a Formação do Cabo no Banco ou atualiza a mesma se ja existe.
    param id_func_os: Id da função por os
    param NT: Botãozin radio marcado no front end
    param datas_bt: Dicionario que os dados de bt valor e o selecionado da vez
    param datas_mt: Dicionario que os dados de mt valor e o selecionado da vez
    param multipol: Dicionario contem as infos do par e do impar
    return msg_return: Uma string que é mandada para o front end com o status da Formação do cabo, criada ou atualizada.
    """
    secao_bt, potencia_bt, selected_bt = verify_selected_option(datas_bt)
    secao_mt, potencia_mt, selected_mt = verify_selected_option(datas_mt)
    if id_func_os != 'ALL':
        obj_func_os = TbFuncaoOs.objects.get(tb_fos_id=int(id_func_os))
        verify_exists_form_cabo = TbFormacaoCabo.objects.filter(tb_formacao_id_fos=obj_func_os)
        if verify_exists_form_cabo:
            obj_fcabo_exist = verify_exists_form_cabo[0]
            obj_fcabo_exist.tb_formacao_n_or_t = NT
            obj_fcabo_exist.tb_formacao_selected_bt = selected_bt
            if selected_bt == 'potencia':
                obj_fcabo_exist.tb_formacao_pot_bt = potencia_bt
            else:
                obj_fcabo_exist.tb_formacao_sec_bt = secao_bt
            obj_fcabo_exist.tb_formacao_selected_mt = selected_mt
            if selected_mt == 'potencia':
                obj_fcabo_exist.tb_formacao_pot_mt = potencia_mt
            else:
                obj_fcabo_exist.tb_formacao_sec_mt = secao_mt
            obj_fcabo_exist.tb_formacao_cab_impares = multipol['impar']
            obj_fcabo_exist.tb_formacao_cab_pares = multipol['par']
            obj_fcabo_exist.save()
            msg_return = f'Formação de Cabo atualizada na Função {obj_fcabo_exist.tb_formacao_id_fos.tb_fos_id_fg.tb_fg_nome}'
        else:
            register_formacao_cabo(obj_func_os, NT, selected_bt, potencia_bt, secao_bt, selected_mt, potencia_mt,
                                   secao_mt, multipol['impar'], multipol['par'])
            msg_return = f'Formação de Cabo criada na Função {obj_func_os.tb_fos_id_fg.tb_fg_nome}'
    else:
        for obj_form in TbFormacaoCabo.objects.all():
            obj_form.delete()
        for obj_func in TbFuncaoOs.objects.filter(tb_fos_id_os__tb_os_p_num=os):
            register_formacao_cabo(obj_func, NT, selected_bt, potencia_bt, secao_bt, selected_mt, potencia_mt,
                                   secao_mt, multipol['impar'], multipol['par'])
        msg_return = 'Formação de Cabo criada em todas as Funções'
    return msg_return


def register_formacao_cabo(obj_func_os, NT, selected_bt, potencia_bt, secao_bt, selected_mt, potencia_mt, secao_mt, par,
                           impar):
    register_form_cabo = TbFormacaoCabo(tb_formacao_id_fos=obj_func_os, tb_formacao_n_or_t=NT,
                                        tb_formacao_selected_bt=selected_bt, tb_formacao_pot_bt=potencia_bt,
                                        tb_formacao_sec_bt=secao_bt, tb_formacao_selected_mt=selected_mt,
                                        tb_formacao_pot_mt=potencia_mt, tb_formacao_sec_mt=secao_mt,
                                        tb_formacao_cab_impares=impar,
                                        tb_formacao_cab_pares=par)
    register_form_cabo.save()


def verify_selected_option(data):
    """
    Verificador de elemento que foi selecionado em cima do dicionario que veio do front end e converte o número pra float
    param data: Dict que apresenta o selecionado e o valor dele
    return: secao - o valor da secao se foi ele que foi o selecionado
            potencia - o valor da potencia se foi ela que foi a selecionada
            selected - qual o selecionado, potencia ou secao.
    """
    secao = None
    potencia = None
    if data['selecionado'] == 'pot':
        potencia = float(data['value'])
        selected = 'potencia'
    else:
        secao = float(data['value'])
        selected = 'secao'
    return secao, potencia, selected


def verify_tool_in_hierarchy(obj_hierarchy, name_tool):
    verify = TbToolsHierarchy.objects.filter(tb_th_id_hierarchy=obj_hierarchy,
                                             tb_th_id_tool__tb_list_tools_name=name_tool)
    if verify:
        return True
    else:
        return False


def verify_acess_tool_a1pro(toll):
    """
    Função decoradora usada para verificar se o user tem acesso a tal funcionalidade passada como parametro no A1pro
    param tool: Nome da tool como string
    return: se o user tiver acesso a tool, vai liberar ela normalmente, se não tiver vai retornar a tela dizendo que o usuario não tem esse acesso
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            request = args[1]
            id_person = request.session.get('user_info')['id_user']
            os = request.COOKIES['OS']
            pick_obj_os = TbOsProjeto.objects.get(tb_os_p_num=os)
            ObjGerent = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
            verify_if_person_is_gerent = TbControlUsers.objects.filter(tb_control_id_person=id_person,
                                                                       tb_control_id_hierarchy=ObjGerent)
            if verify_if_person_is_gerent:
                return func(*args, **kwargs)
            else:
                verify_hierarchy_person = TbControlUsers.objects.filter(tb_control_id_person=id_person,
                                                                        tb_control_id_os=pick_obj_os)
                if verify_hierarchy_person:
                    obj_hierarchy = verify_hierarchy_person[0].tb_control_id_hierarchy
                    verify_tool = verify_tool_in_hierarchy(obj_hierarchy, toll)
                    if verify_tool:
                        return func(*args, **kwargs)
                    else:
                        return render(request, 'erros/error.html')
                else:
                    pick_obj_hierarchy = TbLevelHierarchy.objects.get(tb_lh_type_user='USUÁRIO DA DISCIPLINA')
                    verification_tool = verify_tool_in_hierarchy(pick_obj_hierarchy, toll)
                    if verification_tool:
                        return func(*args, **kwargs)
                    else:
                        return render(request, 'erros/error.html')

        return wrapper

    return decorator


def filter_paineis_os(tipopn, all_paineis):
    """
    Funçãozinha que filtra os paineis de acordo com seu tipo utilizando-se as regras do banco, paineis principais
    não se encontram na tabela de alimentação auxiliar, enquanto de comunicação e auxiliar se encontra.
    param: tipopn -> Tipo do painel que veio do front end
    param: all_paineis -> Queryset filtrado pela OS e área
    return: lista com dicionarios com ids e tags, sendo filtrado pelo tipo que foi passado no parametro tipopn.
    """
    paineis = []
    for obj_paineis in all_paineis:
        if tipopn == 'PRIN':
            paineis.append({'tag': obj_paineis.tb_eq_ele_tag, 'id': obj_paineis.pk})
        else:
            search_pn_not_prin = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=obj_paineis,
                                                                 tb_ali_aux_tipo=tipopn)
            if search_pn_not_prin:
                paineis.append({'tag': obj_paineis.tb_eq_ele_tag,
                                'id': obj_paineis.pk})  # paineis auxiliares ou de comunicação se encontram nessa tabela de auxiliar
            else:
                ...
    return paineis


def make_a_call_eqps(Destino, Origem, Func, SinalAcess, Osnum, IdLig, gera_cabo_lig):
    """
    Cria ou atualiza ligação entre equipamentos.
    param Destino: Dicionario com os dados do equipamento de destino
    param Origem: Dicionario com os dados do equipamento de Origem
    param Func: id Função da ligação
    param SinalAcess: Id do Sinal ou Acessorio, se a função for de sinal é do sinal, se é de acessorio ja é obvio
    param Osnum: Número da OS
    gera_cabo_lig -> booleano para gerar ou não cabos
    return msg_return: Mensagem avisando o que ocorreu na função
    """
    ObjOs = TbOsProjeto.objects.get(tb_os_p_num=Osnum)
    EqpDest = TbEquipEletric.objects.get(pk=Destino['Eqp'])
    EqpOrig = TbEquipEletric.objects.get(pk=Origem['Eqp'])
    ObjStatus = TbStatus.objects.get(tb_stt_nome=Destino['Status'])
    EqpDest.tb_eq_ele_id_stt = ObjStatus
    EqpDest.save()
    Funcao = TbFuncaoOs.objects.get(pk=Func)
    TypeFuncLig = Funcao.tb_fos_id_fg.tb_fg_tipo
    TypesFunc = {'SINAL': None, 'ACESSORIO': None}
    if TypeFuncLig == 'SINAL':
        TypesFunc[TypeFuncLig] = TbSinaisOs.objects.get(pk=SinalAcess)
    elif TypeFuncLig == 'ACESSORIO':
        TypesFunc[TypeFuncLig] = TbAcessoriosOs.objects.get(pk=SinalAcess)
    gerar_cabo = True if not gera_cabo_lig else False
    # Vericando se vai ter que cadastrar cubiculos e gavetas
    CubDest = None
    GavDest = None
    if 'PN' in EqpDest.tb_eq_ele_tipo:
        if len(Destino['Gav']) == 0 or len(Destino['Cub']) == 0:
            # se nao tiver cubiculo ou gaveta não cadastra, so cadastra se tiver os 2 digitados
            ...
        else:
            CubDest = return_tb_cub(EqpDest, Destino['Cub'])
            GavDest = return_tb_gav(CubDest, Destino['Gav'])

    CubOrigem = None
    GavOrigem = None
    if 'PN' in EqpOrig.tb_eq_ele_tipo:
        if len(Origem['Gav']) == 0 or len(Origem['Cub']) == 0:
            # se nao tiver cubiculo ou gaveta não cadastra, so cadastra se tiver os 2 digitados
            ...
        else:
            CubOrigem = return_tb_cub(EqpOrig, Origem['Cub'])
            GavOrigem = return_tb_gav(CubOrigem, Origem['Gav'])

    # Lidando com area e sub area do equipamento de destino
    AreaDest = return_tb_area(ObjOs, Destino['Area'])
    SubAreaDest = return_tb_sub_area(AreaDest, Destino['SubArea'])
    return_tb_tag_sub_area(SubAreaDest, EqpDest.tb_eq_ele_tag)

    # Lidando com area e sub area do equipamento de origem
    AreaOrig = return_tb_area(ObjOs, Origem['Area'])
    SubAreaOrig = return_tb_sub_area(AreaOrig, Origem['SubArea'])
    return_tb_tag_sub_area(SubAreaOrig, EqpOrig.tb_eq_ele_tag)
    TipoAlim = TbTipoAlimentacao.objects.get(tb_tali_nome=Destino['Lig'])
    try:
        if IdLig:
            Lig = TbLigacao.objects.get(pk=IdLig)
            Lig.tb_lig_id_fos = Funcao
            Lig.tb_lig_id_dest_eq_ele = EqpOrig
            Lig.tb_lig_id_orig_eq_ele = EqpDest
            Lig.tb_lig_id_orig_gav = GavDest
            Lig.tb_lig_id_dest_gav = GavOrigem
            Lig.tb_lig_id_acess_os = TypesFunc['ACESSORIO']
            Lig.tb_lig_id_sos = TypesFunc['SINAL']
            Lig.tb_lig_id_tali = TipoAlim
            Lig.tb_lig_gera_cabos = gerar_cabo
            Lig.save()
            complement_str = 'atualizada'
            msg_return = 'Ligação entre ' + EqpDest.tb_eq_ele_tag + ' e ' + EqpOrig.tb_eq_ele_tag + ' ' + complement_str + ' com sucesso!!'
            res = {'success': True, 'return': msg_return}
            return res

    except IntegrityError:
        msg_return = 'Não podemos fazer essa ligação, pois já existe uma com esses equipamentos e essa função!'
        res = {'success': False, 'return': msg_return}
        return res


def create_lig(Destino, Origem, Func, SinalAcess, Osnum, IdLig, gera_cabo_lig):
    """
        Cria ou atualiza ligação entre equipamentos.
        param Destino: Dicionario com os dados do equipamento de destino
        param Origem: Dicionario com os dados do equipamento de Origem
        param Func: id Função da ligação
        param SinalAcess: Id do Sinal ou Acessorio, se a função for de sinal é do sinal, se é de acessorio ja é obvio
        param Osnum: Número da OS
        param gera_cabo_lig -> booleano para gerar ou não cabos
        return msg_return: Mensagem avisando o que ocorreu na função
        """
    ObjOs = TbOsProjeto.objects.get(tb_os_p_num=Osnum)
    EqpDest = TbEquipEletric.objects.get(pk=Destino['Eqp'])
    EqpOrig = TbEquipEletric.objects.get(pk=Origem['Eqp'])
    ObjStatus = TbStatus.objects.get(tb_stt_nome=Destino['Status'])
    EqpDest.tb_eq_ele_id_stt = ObjStatus
    EqpDest.save()
    gerar_cabo = True if not gera_cabo_lig else False
    Funcao = TbFuncaoOs.objects.get(pk=Func)
    TypeFuncLig = Funcao.tb_fos_id_fg.tb_fg_tipo
    TypesFunc = {'SINAL': None, 'ACESSORIO': None}
    if TypeFuncLig == 'SINAL':
        TypesFunc[TypeFuncLig] = TbSinaisOs.objects.get(pk=SinalAcess)
    elif TypeFuncLig == 'ACESSORIO':
        TypesFunc[TypeFuncLig] = TbAcessoriosOs.objects.get(pk=SinalAcess)

    # Vericando se vai ter que cadastrar cubiculos e gavetas
    CubDest = None
    GavDest = None
    if 'PN' in EqpDest.tb_eq_ele_tipo:
        if len(Destino['Gav']) == 0 or len(Destino['Cub']) == 0:
            # se nao tiver cubiculo ou gaveta não cadastra, so cadastra se tiver os 2 digitados
            ...
        else:
            CubDest = return_tb_cub(EqpDest, Destino['Cub'])
            GavDest = return_tb_gav(CubDest, Destino['Gav'])

    CubOrigem = None
    GavOrigem = None
    if 'PN' in EqpOrig.tb_eq_ele_tipo:
        if len(Origem['Gav']) == 0 or len(Origem['Cub']) == 0:
            # se nao tiver cubiculo ou gaveta não cadastra, so cadastra se tiver os 2 digitados
            ...
        else:
            CubOrigem = return_tb_cub(EqpOrig, Origem['Cub'])
            GavOrigem = return_tb_gav(CubOrigem, Origem['Gav'])

    # Lidando com area e sub area do equipamento de destino
    AreaDest = return_tb_area(ObjOs, Destino['Area'])
    SubAreaDest = return_tb_sub_area(AreaDest, Destino['SubArea'])
    return_tb_tag_sub_area(SubAreaDest, EqpDest.tb_eq_ele_tag)

    # Lidando com area e sub area do equipamento de origem
    AreaOrig = return_tb_area(ObjOs, Origem['Area'])
    SubAreaOrig = return_tb_sub_area(AreaOrig, Origem['SubArea'])
    return_tb_tag_sub_area(SubAreaOrig, EqpOrig.tb_eq_ele_tag)
    TipoAlim = TbTipoAlimentacao.objects.get(tb_tali_nome=Destino['Lig'])
    try:
        if IdLig == '':
            RegisterLig = TbLigacao(tb_lig_id_dest_eq_ele=EqpOrig, tb_lig_id_orig_eq_ele=EqpDest,
                                    tb_lig_id_orig_gav=GavDest,
                                    tb_lig_id_dest_gav=GavOrigem, tb_lig_id_acess_os=TypesFunc['ACESSORIO'],
                                    tb_lig_id_sos=TypesFunc['SINAL'], tb_lig_id_fos=Funcao, tb_lig_id_tali=TipoAlim,
                                    tb_lig_gera_cabos=gerar_cabo)
            RegisterLig.save()
            complement_str = 'criada'
            msg_return = 'Ligação entre ' + EqpDest.tb_eq_ele_tag + ' e ' + EqpOrig.tb_eq_ele_tag + ' ' + complement_str + ' com sucesso!!'
            res = {'success': True, 'return': msg_return}
            return res
        else:
            Lig = TbLigacao.objects.get(pk=IdLig)
            if Lig.tb_lig_id_fos != Funcao or Lig.tb_lig_id_dest_eq_ele != EqpOrig or Lig.tb_lig_id_orig_eq_ele != EqpDest:
                RegisterLig = TbLigacao(tb_lig_id_dest_eq_ele=EqpOrig, tb_lig_id_orig_eq_ele=EqpDest,
                                        tb_lig_id_orig_gav=GavDest,
                                        tb_lig_id_dest_gav=GavOrigem, tb_lig_id_acess_os=TypesFunc['ACESSORIO'],
                                        tb_lig_id_sos=TypesFunc['SINAL'], tb_lig_id_fos=Funcao, tb_lig_id_tali=TipoAlim,
                                        tb_lig_gera_cabos=gerar_cabo)
                RegisterLig.save()
                complement_str = 'criada'
                msg_return = 'Ligação entre ' + EqpDest.tb_eq_ele_tag + ' e ' + EqpOrig.tb_eq_ele_tag + ' ' + complement_str + ' com sucesso!!'
                res = {'success': True, 'return': msg_return}
                return res

    except IntegrityError:
        msg_return = 'Não podemos fazer essa ligação, pois já existe uma com esses equipamentos e essa função!'
        res = {'success': False, 'return': msg_return}
        return res


def return_eqp_orig_and_lig_info(id_lig):
    """
    Retorna os dados do equipamento de origem e também os dados da ligação, cubiculos e gavetas de destino e origem
    e também função com seus sinal e acessorios
    param: id_lig -> Id da ligação na TbLigacao
    return: Dicionario organizado com os dados de destino e origem
    """
    Lig = TbLigacao.objects.get(pk=id_lig)
    TypesFunc = {'SINAL': None, 'ACESSORIO': None}
    if Lig.tb_lig_id_sos:
        TypesFunc['SINAL'] = Lig.tb_lig_id_sos.pk
    elif Lig.tb_lig_id_acess_os:
        TypesFunc['ACESSORIO'] = Lig.tb_lig_id_acess_os.pk
    GavDest, CubDest = None, None
    if Lig.tb_lig_id_orig_gav:
        GavDest = Lig.tb_lig_id_orig_gav.tb_gav_nome
        CubDest = Lig.tb_lig_id_orig_gav.tb_gav_id_cub.tb_cub_nome
    GavOrig, CubOrig = None, None
    if Lig.tb_lig_id_dest_gav:
        GavOrig = Lig.tb_lig_id_dest_gav.tb_gav_nome
        CubOrig = Lig.tb_lig_id_dest_gav.tb_gav_id_cub.tb_cub_nome
    # Dados Somente da Origem
    TypeEqpOrig = Lig.tb_lig_id_dest_eq_ele.tb_eq_ele_tipo
    EqpOrig = Lig.tb_lig_id_dest_eq_ele.pk
    DatasReturn = {'Dest': {'Func': Lig.tb_lig_id_fos.pk,
                            'Cub': CubDest,
                            'Gav': GavDest,
                            'TypesFunc': TypesFunc,
                            'TypeLig': Lig.tb_lig_id_tali.tb_tali_nome},
                   'Orig': {'Cub': CubOrig,
                            'Gav': GavOrig,
                            'Eqp': EqpOrig,
                            'TypeEqp': TypeEqpOrig},
                   'gerar_cabos': not Lig.tb_lig_gera_cabos}
    return DatasReturn


def detect_color_bg_eqp(Equip: TbEquipEletric, only_colors=True):
    """
    Função utilizada para descobrir a cor de fundo do equipamento de acordo com as regras do sistema
    param: Equip -> Objeto de TbEquipEletric = Equipamento da vez
    return: color -> Cor que vai ser de fundo do equipamento
    """
    VerifyLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip)
    if VerifyLig:
        # verificar com tudo as regras la
        if 'PN' in Equip.tb_eq_ele_tipo or Equip.tb_eq_ele_tipo == 'CA' or Equip.tb_eq_ele_tipo == 'TR':
            # verificar se todos os auxiliares estão atrelados em uma ligação
            PrinInLig = False
            for obj_lig in VerifyLig:
                if obj_lig.tb_lig_id_tali.tb_tali_nome == 'PRIN':
                    PrinInLig = True
                    break
            if PrinInLig:
                VerifyExistsAux = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=Equip)
                if VerifyExistsAux:
                    Error = False
                    for ObjAux in VerifyExistsAux:
                        VerifyAuxInLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip,
                                                                  tb_lig_id_tali=ObjAux.tb_ali_aux_id_tali)
                        if not VerifyAuxInLig:
                            Error = True
                            break
                    if Error:
                        if not only_colors:
                            answer = f'Tipo de alimentação não utilizado em ligação'
                        else:
                            answer = 'red'
                    else:
                        answer = return_color_block_verify_acess(Equip, only_colors)
                else:
                    answer = return_color_block_verify_acess(Equip, only_colors)
            else:
                if not only_colors:
                    answer = 'Sem uma ligação com Tipo de Alimentação principal ness equipamento!'
                else:
                    answer = 'red'
        else:
            # verificar se esse equipamento tem acessórios
            answer = return_color_block_verify_acess(Equip, only_colors)
    else:
        if not only_colors:
            answer = 'Sem ligação'
        else:
            answer = 'red'
    return answer


def return_color_block_verify_acess(Equip: TbEquipEletric, only_colors=True):
    """
    Utiliza-se para descobrir a cor quando se trata da verificação da parte dos acessórios
    param: Equip -> Objeto de TbEquipEletric = Equipamento da vez
    return: color -> Cor que vai ser de fundo do equipamento
    """
    SearchAcessEquip = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=Equip)
    if SearchAcessEquip:
        # Verificar se esse acessorio está sendo utilizado em uma ligação
        for ObjAcessEqp in SearchAcessEquip:
            VerifyAcessInLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip,
                                                        tb_lig_id_acess_os=ObjAcessEqp.tb_ace_eqp_id_acess_os)
            if VerifyAcessInLig:
                VerifyIfAliment = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip,
                                                           tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo='ALIMENTACAO')
                if VerifyIfAliment:
                    if not only_colors:
                        answer = True
                    else:
                        answer = 'green'
                else:
                    if not only_colors:
                        answer = 'Tem acessório que não está sendo utilizado em uma ligação'
                    else:
                        answer = 'red'
                    break
            else:
                if not only_colors:
                    answer = 'Tem acessório que não está sendo utilizado em uma ligação'
                else:
                    answer = 'red'
                break
    else:
        if not only_colors:
            answer = True
        else:
            answer = 'green'
    return answer


@shared_task(bind=True, name='weba1.eletrica.debug_a1pro')
def debug_a1pro_v2(self, osnum, area, debug=False):
    """
    Nova forma de debug agora retornando os status em um excel
    Parameters
    ----------
    osnum: os selecionada
    area: area seleciona
    debug: bool para ligar ou desligar o celery

    Returns
    -------
    dict com status e diretorio do arquivo excel caso tenha gerado
    """
    if not debug:
        progress = ProgressRecorder(debug_a1pro_v2)
        progress.set_progress(1, 5, f'Iniciando Debug da Os: {osnum}, Area: {area}')
    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    tags_area = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                 TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    all_eqps = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=tags_area)
    search_method_calc = TbMethodCalc.objects.filter(tb_mc_id_os=ObjOs)
    method_calc = search_method_calc[first_element_queryset].tb_mc_method if search_method_calc else 'CALCCABOS'
    if not debug:
        progress.set_progress(2, 5, 'Varrendo equipamentos')
    eqps_warnings = debug_equips(all_eqps, method_calc)
    all_funcs = TbFuncaoOs.objects.filter(tb_fos_id_os=ObjOs)
    if not debug:
        progress.set_progress(3, 5, 'Varrendo Funções')
    func_warnings = debug_funcao(all_funcs, method_calc)
    all_sinais = TbSinaisOs.objects.filter(tb_sos_id_os_p=ObjOs)
    all_acess = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=ObjOs)
    if not debug:
        progress.set_progress(4, 5, 'Varrendo Sinais e Acessorios')
    sinal_acess_warnings = debug_sinais_acess(all_sinais, all_acess)
    if len(eqps_warnings.keys()) == 0 and len(func_warnings.keys()) == 0 and len(sinal_acess_warnings) == 0:
        status = True
        data_return = 'Tudo correto por aqui!!'
    else:
        status = False
        if not debug:
            progress.set_progress(5, 5, 'Preenchendo Excel')
        data_return = create_excel_file_debug(eqps_warnings, func_warnings, sinal_acess_warnings, osnum, area)
    return {'status': status, 'return': data_return}


def create_excel_file_debug(epqs_warnings, func_warnings, sinal_acess_warnings, os_num, area):
    """
    Preenche o excel com os dados do debug
    Parameters
    ----------
    epqs_warnings: Dados da aba de EQUIPAMENTOS
    func_warnings: Dados da aba de FUNÇÕES
    sinal_acess_warnings: Dados da aba de SINAL ACESSORIOS
    os_num: Os selecionada
    area: Area selecionada

    Returns
    -------
    Diretorio do arquivo gerado
    """
    wb_template = load_workbook(dir_template_debug_a1pro)
    map_datas_sheets = {name_sheet_eqps_debug: epqs_warnings,
                        name_sheet_func_debug: func_warnings,
                        name_sheet_sinal_acess_debug: sinal_acess_warnings}
    for sheet_name in wb_template.sheetnames:
        if len(map_datas_sheets[sheet_name]) > 0:
            ws = wb_template[sheet_name]
            if sheet_name == name_sheet_eqps_debug or sheet_name == name_sheet_func_debug:
                fill_sheet_eqps_debug(map_datas_sheets[sheet_name], ws)
            else:
                fill_sheet_sinal_acess_debug(map_datas_sheets[sheet_name], ws)
            insert_os_area_excel_debug(ws, os_num, area)
        else:
            wb_template[sheet_name].sheet_state = 'hidden'
    tmp = create_path()
    dir_file_export_debug = os.path.join(tmp, f'debug_{os_num}_{area}.xlsx')
    wb_template.save(dir_file_export_debug)
    return dir_file_export_debug


def insert_os_area_excel_debug(ws, osnum, area):
    """
    Preenche os dados de area e os dentro da folha utilizada
    Parameters
    ----------
    ws: Worksheet atual
    osnum: Os selecionada
    area: Area selecionada

    Returns
    -------
    None
    """
    ws.cell(row=line_insert_os_export_debug, column=index_col_insert_datas_header_export_debug).value = osnum
    ws.cell(row=line_insert_area_export_debug, column=index_col_insert_datas_header_export_debug).value = area


def fill_sheet_sinal_acess_debug(datas_sinal_acess, ws):
    """
    Preenche a folha de SINAL ACESSORIO do arquivo excel de debug
    Parameters
    ----------
    datas_sinal_acess: Dados dos sinais e dos acessorios
    ws: Worksheet de SINAL ACESSORIOS

    Returns
    -------
    None
    """
    index_row_insert = line_start_export_debug
    format_border = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='000000'),
                                           right=openpyxl.styles.Side(style='thin', color='000000'),
                                           top=openpyxl.styles.Side(style='thin', color='000000'),
                                           bottom=openpyxl.styles.Side(style='thin', color='000000'))
    align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
    format_str_content = openpyxl.styles.Font(name="Arial", sz=10, bold=False)
    for dict in datas_sinal_acess:
        for key in dict:
            cell = ws.cell(row=index_row_insert, column=map_cols_sheet_s_a_export_debug[key])
            cell.border = format_border
            cell.font = format_str_content
            cell.alignment = align_cells
            cell.value = dict[key]
        index_row_insert += 1


def fill_sheet_eqps_debug(datas_eqp, ws):
    """
    Serve para preencher tanto a folha de equipamentos quanto a de funções
    Parameters
    ----------
    datas_eqp: Dados de equipamento ou de funções
    ws: Worksheet

    Returns
    -------
    None
    """
    index_row_insert = line_start_export_debug
    format_border = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='000000'),
                                           right=openpyxl.styles.Side(style='thin', color='000000'),
                                           top=openpyxl.styles.Side(style='thin', color='000000'),
                                           bottom=openpyxl.styles.Side(style='thin', color='000000'))
    align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center", wrap_text=True)
    format_str_content = openpyxl.styles.Font(name="Arial", sz=10, bold=False)
    for tag_eqp in datas_eqp:
        dict_values_with_cols = {index_col_eqp_export_debug: tag_eqp,
                                 index_col_status_eqp_export_debug: datas_eqp[tag_eqp]}
        for index_col in dict_values_with_cols:
            cell = ws.cell(row=index_row_insert, column=index_col)
            cell.border = format_border
            cell.font = format_str_content
            cell.alignment = align_cells
            cell.value = dict_values_with_cols[index_col]
        ws.row_dimensions[index_row_insert].height = 15
        ws.merge_cells(f'A{index_row_insert}:B{index_row_insert}')
        index_row_insert += 1


def debug_sinais_acess(queryset_all_sinais, queryset_all_acess):
    """
    Verifica se ta tudo correto com sinais e acessorios, caso não esteja guarda o que está de errado para ir pro
    arquivo excel de debug
    Parameters
    ----------
    queryset_all_sinais: Todos sinais da OS
    queryset_all_acess: Todos os acessorios da OS

    Returns
    -------
    lista contendo dicionarios que guarda o nome, sinal ou acessorio e a mensagem de status
    """
    sinais_acess_status = []
    for ObjSinalOs in queryset_all_sinais:
        dict_struc = {key_nome_sinal_acess_export_debug: None, key_option_sinal_acess_export_debug: 'SINAL',
                      key_status_sinal_acess_export_debug: []}
        search_setup_sinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=ObjSinalOs)
        if not search_setup_sinal:
            dict_struc[key_status_sinal_acess_export_debug].append('Setup não setado')
        search_ftag = TbFormacaoTagCaractereSinal.objects.filter(tb_c_ft_sin_id_sinal_os=ObjSinalOs)
        if not search_ftag:
            dict_struc[key_status_sinal_acess_export_debug].append('Não setado formação de tag')
        if len(dict_struc[key_status_sinal_acess_export_debug]) > 0:
            dict_struc[key_nome_sinal_acess_export_debug] = ObjSinalOs.tb_sos_id_sinais.tb_sinais_nome
            dict_struc[key_status_sinal_acess_export_debug] = ', '.join(dict_struc[key_status_sinal_acess_export_debug])
            sinais_acess_status.append(dict_struc)
    for ObjAcessOs in queryset_all_acess:
        dict_struc = {key_nome_sinal_acess_export_debug: None, key_option_sinal_acess_export_debug: 'ACESSORIO',
                      key_status_sinal_acess_export_debug: []}
        search_setup_acess = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=ObjAcessOs)
        if not search_setup_acess:
            dict_struc[key_status_sinal_acess_export_debug].append('Setup não setado')
        search_ftag = TbFormacaoTagCaractereAcess.objects.filter(tb_c_ft_acess_id_acess_os=ObjAcessOs)
        if not search_ftag:
            dict_struc[key_status_sinal_acess_export_debug].append('Não setado formação de tag')
        if len(dict_struc[key_status_sinal_acess_export_debug]) > 0:
            dict_struc[key_nome_sinal_acess_export_debug] = ObjAcessOs.tb_acess_os_id_acess.tb_acess_nome
            dict_struc[key_status_sinal_acess_export_debug] = ', '.join(dict_struc[key_status_sinal_acess_export_debug])
            sinais_acess_status.append(dict_struc)
    return sinais_acess_status


def debug_funcao(queryset_all_funcs, method_calc):
    """
    Percorre todas funções da OS e verifica se está faltando algo para proceder com a geração dos cabos
    Parameters
    ----------
    queryset_all_funcs: Todas as funções da OS
    method_calc: Metodo de calculo setado na OS

    Returns
    -------
    Nome da função e seu status
    """
    funcs_with_status = {}
    for ObjFuncOs in queryset_all_funcs:
        list_status = []
        if method_calc == 'TBR':
            search_formacao = TbFormacaoCabo.objects.filter(tb_formacao_id_fos=ObjFuncOs)
            if not search_formacao:
                list_status.append(f'Sem formação de cabo definida')
            search_class_isol = TbClasseIsolIsol.objects.filter(tb_ci_iso_id_fos=ObjFuncOs)
            if not search_class_isol:
                list_status.append('Não definida classe de isolação')
        else:
            tensao_func = ObjFuncOs.tb_fos_id_fg.tb_fg_tensao
            search_config = TbConfigCalcCabosMt.objects.filter(
                tb_config_cc_mt_id_func=ObjFuncOs) if tensao_func > 1000 else TbConfigCalcCabosBt.objects.filter(
                tb_c_cc_bt_id_func_os=ObjFuncOs)
            if not search_config:
                list_status.append('Sem configuração de calculo de cabos')
        if len(list_status) > 0:
            funcs_with_status[ObjFuncOs.tb_fos_id_fg.tb_fg_nome] = ', '.join(list_status)
    return funcs_with_status


def debug_equips(queryset_eqps, method_calc):
    """
    Percorre todas os equipamentos da Area e verifica se está faltando algo para proceder com a geração dos cabos
    Parameters
    ----------
    queryset_eqps: Todos equipamentos da Area
    method_calc: Metodo de calculo setado na OS

    Returns
    -------
    Tag do equipamento com o status dizendo oq está de errado com ele
    """
    eqps_with_status = {}
    for ObjEqp in queryset_eqps:
        list_status = []
        if not ObjEqp.tb_eq_ele_tensao:
            list_status.append('Sem tensão na alimentação principal')
        if not ObjEqp.tb_eq_ele_corrente:
            list_status.append('Sem corrente na alimentação principal')
        if not ObjEqp.tb_eq_ele_potencia_cv and not ObjEqp.tb_eq_ele_potencia_kva and not ObjEqp.tb_eq_ele_potencia_kw:
            list_status.append('Sem uma das 3 potencias na alimentação principal')
        if ObjEqp.tb_eq_ele_tipo == type_equip_motor:
            search_info_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=ObjEqp)
            if search_info_motor:
                ObjInfoMotor = search_info_motor[first_element_queryset]
                if not ObjInfoMotor.tb_info_motor_id_tp:
                    list_status.append('Motor sem tipo de partida')
                if not ObjInfoMotor.tb_info_motor_ip_in:
                    list_status.append('Motor sem Ip/In')
                if not ObjInfoMotor.tb_info_motor_fp_partida:
                    list_status.append('Motor sem fator de potencia na partida')
            else:
                list_status.append('Info motor não cadastrada')
        search_lig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=ObjEqp)
        if not search_lig:
            list_status.append('Sem Ligação na alimentação principal')
        search_ali_aux = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=ObjEqp)
        if search_ali_aux:
            for ObjAliAux in search_ali_aux:
                if not ObjAliAux.tb_ali_aux_tensao:
                    list_status.append(f'Sem tensão no tipo de alimentação {ObjAliAux.tb_ali_aux_id_tali.tb_tali_nome}')
                if not ObjAliAux.tb_ali_aux_corrente:
                    list_status.append(
                        f'Sem corrente no tipo de alimentação {ObjAliAux.tb_ali_aux_id_tali.tb_tali_nome}')
                if not ObjAliAux.tb_ali_aux_potencia_cv and not ObjAliAux.tb_ali_aux_potencia_kw and not ObjAliAux.tb_ali_aux_potencia_kva:
                    list_status.append(
                        f'Sem uma das 3 potencias no tipo de alimentação {ObjAliAux.tb_ali_aux_id_tali.tb_tali_nome}')
                search_lig_aux = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=ObjEqp,
                                                          tb_lig_id_tali=ObjAliAux.tb_ali_aux_id_tali)
                if not search_lig_aux:
                    list_status.append(f'Tipo de alimentação {ObjAliAux.tb_ali_aux_id_tali.tb_tali_nome} sem ligação')
        search_acess_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=ObjEqp)
        if search_acess_eqp:
            for ObjAcessEqp in search_acess_eqp:
                search_lig_acess = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=ObjEqp,
                                                            tb_lig_id_acess_os=ObjAcessEqp.tb_ace_eqp_id_acess_os)
                if not search_lig_acess:
                    list_status.append(
                        f'Acessorio {ObjAcessEqp.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome} sem ligação')
        if method_calc == 'TBR':
            if ObjEqp.tb_eq_ele_tensao:
                tipo_eqp = return_type_eqp_in_format_tbr(ObjEqp)
                search_tbr_info = TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjEqp.tb_eq_ele_id_os_p,
                                                           tb_tbr_info_tipo_equipamento=tipo_eqp,
                                                           tb_tbr_info_tensao=ObjEqp.tb_eq_ele_tensao)
                if not search_tbr_info:
                    list_status.append('Sem TBR para o tipo de equipamento e tensão')
        if len(list_status) > 0:
            eqps_with_status[ObjEqp.tb_eq_ele_tag] = ', '.join(list_status)
    return eqps_with_status


def verify_tensao_in_lig(Equip: TbEquipEletric):
    """
    Funçãozinha que verifica se as ligações do equipamento estão com a mesma tensão tanto a
    função dessa ligação quanto o destino dela.
    param Equip: Objeto de equipamento da TbEquipEletric
    return: uma string preenchida se tiver ligações com tensão diferente, string vazia caso esteja tudo correto
    """
    WarningsLig = []
    SearchLig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=Equip)
    if SearchLig:
        for ObjLig in SearchLig:
            TensaoOrig = Equip.tb_eq_ele_tensao
            TensaoDest = ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tensao
            TensaoFunc = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao
            if TensaoOrig == TensaoFunc and TensaoOrig == TensaoDest:
                ...
            else:
                WarningsLig.append(
                    f'Ligação entre {ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag} com a função {ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome} com tensões diferentes')
    return ', '.join(WarningsLig)


def get_sinal_or_acess_lig(Lig: TbLigacao):
    """
    Função que retorna o nome do sinal ou do acessório da ligação se tiverem
    param Lig: Objeto de TbLigacao para verificar se tem acessorio ou sinal
    return: Nome do Sinal ou Acessório
    """
    SinalAcess = ''
    if Lig.tb_lig_id_acess_os:
        SinalAcess = Lig.tb_lig_id_acess_os.tb_acess_os_id_acess.tb_acess_nome
    elif Lig.tb_lig_id_sos:
        SinalAcess = Lig.tb_lig_id_sos.tb_sos_id_sinais.tb_sinais_nome
    return SinalAcess


@shared_task(bind=True, name='weba1.eletrica.import_tbr')
def import_tbr(self, tensao, fagrup, tipoequip, cc, file_dir, os, debug=False):
    """
    Funçãozona marota que faz a magia da importação da Tbr.
    param tensao: valor da tensão enviado do front
    param fagrup: valor de fator de agrupamento enviado do front
    param tipoequip: Tipo do equipamento com seu nome ja convertido para o formato do banco
    param cc: valor de corrente circuito enviado do front
    param os: Número da OS enviado do front
    return: Mensagem de finalização da função
    """
    if not debug:
        progress = ProgressRecorder(import_tbr)
        progress.set_progress(1, 2, 'Pegando informações da TBR')
    ObjTbrInfo = return_tb_tbr_info(float(tensao), float(fagrup), tipoequip, float(cc), file_dir, os)
    if not debug:
        progress.set_progress(2, 2, 'Debulhando o excel')
    msg_return = create_tbr_load(ObjTbrInfo, file_dir)
    return msg_return


def return_tb_tbr_info(tensao, fagrup, tipoequip, cc, file_dir, os):
    """
    Funçãozinha utilizada para criar um Objeto de TbTbrInfo ou retornalo caso ja exista
    return: O objeto independente se ele foi criado dentro da função ou ja era existente
    """
    ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os)
    SearchTbrInfo = TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjOs, tb_tbr_info_tipo_equipamento=tipoequip,
                                             tb_tbr_info_tensao=tensao)
    if SearchTbrInfo:
        ObjTbInfo = SearchTbrInfo[first_element_queryset]
    else:
        ObjTbInfo = TbTbrInfo(tb_tbr_info_tensao=tensao, tb_tbr_info_fator_agrupa=fagrup,
                              tb_tbr_info_tipo_equipamento=tipoequip, tb_tbr_info_corrente_circuito=cc,
                              tb_tbr_info_path_arquivo=file_dir, tb_tbr_info_id_os=ObjOs)
        ObjTbInfo.save()
    return ObjTbInfo


def create_tbr_load(TbrInfo: TbTbrInfo, file_xlsx):
    """
    Abre a TBR em excel a trata os dados para cadastrarmos no banco.
    param TbrInfo: Objeto de TbTbrInfo
    param file_xlsx: String de diretório do arquivo da tbr
    return: Mensagem com o status obtetido na importação, ou mensagem de erro ou de sucesso
    """
    SearchTbrLoad = TbTbrLoad.objects.filter(tb_tbr_load_id_tbr_info=TbrInfo)
    if SearchTbrLoad:
        for obj_tbr_load in SearchTbrLoad:
            obj_tbr_load.delete()
    TbrInfo.tb_tbr_info_path_arquivo = file_xlsx
    TbrInfo.save()
    df_tbr = pd.read_excel(file_xlsx, sheet_name=sheet_name_import_tbr, header=7).dropna(axis=1, how='all')
    df_tbr_format_perfect = df_tbr.dropna(thresh=5).replace(np.nan, '-')
    df_tbr_format_perfect = df_tbr_format_perfect.drop(column_aux_default_0, axis=1) if column_aux_default_0 in list(
        df_tbr_format_perfect.columns) else df_tbr_format_perfect
    if not (column_pot_in_df_tbr and column_corrente_in_df_tbr in list(df_tbr_format_perfect)):
        return f'Colunas do arquivo excel fora de padrão, padrão correto para colunas de potencia e corrente é {column_pot_in_df_tbr}, {column_corrente_in_df_tbr}!'
    ObjOs = TbrInfo.tb_tbr_info_id_os
    for col_name in list(df_tbr_format_perfect.columns):
        if 'Unnamed' in str(col_name):
            df_tbr_format_perfect.drop(col_name, axis=1, inplace=True)
    register_pot_os(ObjOs, list(df_tbr_format_perfect[column_pot_in_df_tbr]))
    if list(df_tbr_format_perfect.columns).index(column_corrente_in_df_tbr) == 2:  # se o número da indexação da coluna
        # de corrente for = a 2 significa que temos a coluna de CV
        if not column_cv_in_df_tbr in list(df_tbr_format_perfect.columns):  # verifica se a coluna de CV está no padrão
            return f'Coluna de CV fora de padrão, o correto é {column_cv_in_df_tbr}!'
    for index, row in df_tbr_format_perfect.iterrows():
        if row[column_pot_in_df_tbr] != '-':
            potencia = return_potencias_os(ObjOs, row[column_pot_in_df_tbr])
            corrente = float(row[column_corrente_in_df_tbr])
            if column_cv_in_df_tbr in list(row.index):
                cv = float(row[column_cv_in_df_tbr])
            else:
                cv = None
            for col in row.index:
                if not str(col) in fixed_columns_in_df_tbr:
                    try:
                        quant, sec = str(col).split('x')
                    except ValueError:
                        quant = 1
                        sec = col
                    if row[col] != '-':
                        ObjSec = TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2=sec)
                        distancia = float(row[col])
                        RegisterTbrLoad = TbTbrLoad(tb_tbr_load_id_pot=potencia,
                                                    tb_tbr_load_id_sec=ObjSec,
                                                    tb_tbr_load_id_tbr_info=TbrInfo,
                                                    tb_tbr_load_quant_sec=quant,
                                                    tb_tbr_load_corrente=corrente,
                                                    tb_tbr_load_distancia=distancia,
                                                    tb_tbr_load_cavalos=cv)
                        try:
                            RegisterTbrLoad.save()
                        except IntegrityError:
                            ...
    return 'Importação da TBR concluida com sucesso!!'


def register_pot_os(ObjOs, list_all_potencias):
    """
    Registra todas as potencias da TBR para garantir q nenhuma vai passar batido
    param ObjOs: Objeto de TbOsProjeto
    param list_all_potencias: Todas as potencias que deseja cadastrar na Os enviada
    return: None
    """
    for potencia in list_all_potencias:
        if potencia != '-':
            try:
                ObjPot = TbPotenciasOs(tb_pot_value=float(potencia), tb_pot_id_os=ObjOs)
                ObjPot.save()
            except IntegrityError:
                ...


def return_potencias_os(ObjOs, value):
    """
    Funçãozinha utilizada só para retornar o Objeto de potencia
    return: Objeto de TbPotenciasOs
    """
    ObjPot = TbPotenciasOs.objects.filter(tb_pot_id_os=ObjOs, tb_pot_value__range=(value - 0.0001, value + 0.0001))
    return ObjPot[first_element_queryset]


def tensions_tbr_per_type_eqp(OsNum):
    """
    Função para distinguir as cores dos botões de tensão na TBR, com cada cor se referindo a um status,
    Verde -> tem a tensão no tipo de eqp e também está presente na TBR
    Vermelho -> tem a tensão no equipamento mas não tem uma tbr relacionada
    Amarelo -> tem uma tbr com uma determinada tensão porem não há o tipo de equipamento com aquela tensão
    return: Dicionario separado pelos tipos de equipamento com todas suas tensões e status(cores).
    """
    ObjOs = TbOsProjeto.objects.get(tb_os_p_num=OsNum)
    AllEquipsOs = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=ObjOs).exclude(tb_eq_ele_tipo=type_equip_barramento)
    TypesEqpWithAllTensions = {type_equip_carga_auxiliar: {}, type_equip_trafo: {}, type_equip_painel: {},
                               type_equip_motor_direct: {}, type_equip_motor_invert: {},
                               type_equip_motor_softstarter: {}}
    for Eqp in AllEquipsOs:
        TypeEqp = Eqp.tb_eq_ele_tipo
        if TypeEqp == type_equip_motor:
            try:
                ObjInfoMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=Eqp)
                TypeStart = ObjInfoMotor.tb_info_motor_id_tp.tb_tp_tipo
                if TypeStart == tipo_partida_direta:
                    TypeEqp = type_equip_motor_direct
                elif TypeStart == tipo_partida_inversor:
                    TypeEqp = type_equip_motor_invert
                else:
                    TypeEqp = type_equip_motor_softstarter
            except:
                continue
        if Eqp.tb_eq_ele_tensao:
            tension = float(Eqp.tb_eq_ele_tensao)
            if not tension in list(TypesEqpWithAllTensions[TypeEqp].keys()):
                color = 'danger'
                SeachTbrWithTension = TbTbrInfo.objects.filter(
                    tb_tbr_info_tensao__range=(tension - 0.0001, tension + 0.0001),
                    tb_tbr_info_tipo_equipamento=TypeEqp, tb_tbr_info_id_os=ObjOs)
                if SeachTbrWithTension:
                    color = 'success'
                TypesEqpWithAllTensions[TypeEqp][tension] = color
    for TypesEqp in TypesEqpWithAllTensions.keys():
        SearchTensionInTypeEquip = TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjOs,
                                                            tb_tbr_info_tipo_equipamento=TypesEqp)
        if SearchTensionInTypeEquip:
            for ObjTbrInfo in SearchTensionInTypeEquip:
                tension_tbr_info = float(ObjTbrInfo.tb_tbr_info_tensao)
                if not tension_tbr_info in list(TypesEqpWithAllTensions[TypesEqp].keys()):
                    TypesEqpWithAllTensions[TypesEqp][tension_tbr_info] = 'warning'
    return TypesEqpWithAllTensions


def return_formacao_tag(ObjOs, TipoCabo, **kwargs):
    SearchFTag = TbFormacaoTag.objects.filter(tb_ft_id_os=ObjOs, tb_ft_tipo_cabo=TipoCabo)
    if SearchFTag:
        ObjFTag = SearchFTag[first_element_queryset]
    else:
        ObjFTag = TbFormacaoTag(tb_ft_tipo_cabo=TipoCabo, tb_ft_id_os=ObjOs)
    ObjFTag.save()
    if not kwargs:
        return ObjFTag
    else:
        ObjFTag.tb_ft_tag_selected = kwargs.get(key_tag_selected_ftag)
        ObjFTag.tb_ft_first_caractere = kwargs.get(key_first_carac_ftag)
        ObjFTag.save()
    return ObjFTag


def return_formacao_tag_caractere(ObjFTag, carac, multi_uni, **kwargs):
    SearchFTagCarac = TbFormacaoTagCaractere.objects.filter(tb_c_ft_id_ft=ObjFTag, tb_c_ft_caractere_num=carac,
                                                            tb_c_ft_multi_or_uni=multi_uni)
    if SearchFTagCarac:
        ObjFTagCaractere = SearchFTagCarac[first_element_queryset]
    else:
        ObjFTagCaractere = TbFormacaoTagCaractere(tb_c_ft_id_ft=ObjFTag, tb_c_ft_caractere_num=carac,
                                                  tb_c_ft_multi_or_uni=multi_uni)
    ObjFTagCaractere.save()
    if not kwargs:
        return ObjFTagCaractere
    else:
        ObjFTagCaractere.tb_c_ft_selected_option = kwargs.get(key_selected_option_ftag_carac)
        ObjFTagCaractere.tb_c_ft_apply = kwargs.get(key_apply_ftag_carac)
        ObjFTagCaractere.tb_c_ft_l_or_n = kwargs.get(key_letter_or_number_ftag_carac)
        ObjFTagCaractere.save()
        return ObjFTagCaractere


def return_formacao_tag_caractere_sinal(ObjFTag, carac, Sinal, **kwargs):
    SearchFTagCaractereSinal = TbFormacaoTagCaractereSinal.objects.filter(tb_c_ft_sin_id_ft=ObjFTag,
                                                                          tb_c_ft_sin_caractere_num=carac,
                                                                          tb_c_ft_sin_id_sinal_os=Sinal)
    if SearchFTagCaractereSinal:
        ObjFTagCaractereSinal = SearchFTagCaractereSinal[first_element_queryset]
    else:
        ObjFTagCaractereSinal = TbFormacaoTagCaractereSinal(tb_c_ft_sin_id_ft=ObjFTag, tb_c_ft_sin_caractere_num=carac,
                                                            tb_c_ft_sin_id_sinal_os=Sinal)
    ObjFTagCaractereSinal.save()
    if not kwargs:
        return ObjFTagCaractereSinal
    else:
        ObjFTagCaractereSinal.tb_c_ft_sin_selected_option = kwargs.get(key_selected_option_ftag_carac)
        ObjFTagCaractereSinal.tb_c_ft_sin_apply = kwargs.get(key_apply_ftag_carac)
        ObjFTagCaractereSinal.tb_c_ft_sin_l_or_n = kwargs.get(key_letter_or_number_ftag_carac)
        ObjFTagCaractereSinal.save()
        return ObjFTagCaractereSinal


def return_formacao_tag_caractere_acessorio(ObjFTag, carac, Acessorio, **kwargs):
    SearchFTagCaractereAcess = TbFormacaoTagCaractereAcess.objects.filter(tb_c_ft_acess_id_ft=ObjFTag,
                                                                          tb_c_ft_acess_caractere_num=carac,
                                                                          tb_c_ft_acess_id_acess_os=Acessorio)
    if SearchFTagCaractereAcess:
        ObjFTagCaractereAcess = SearchFTagCaractereAcess[first_element_queryset]
    else:
        ObjFTagCaractereAcess = TbFormacaoTagCaractereAcess(tb_c_ft_acess_id_ft=ObjFTag,
                                                            tb_c_ft_acess_caractere_num=carac,
                                                            tb_c_ft_acess_id_acess_os=Acessorio)
    ObjFTagCaractereAcess.save()
    if not kwargs:
        return ObjFTagCaractereAcess
    else:
        ObjFTagCaractereAcess.tb_c_ft_acess_selected_option = kwargs.get(key_selected_option_ftag_carac)
        ObjFTagCaractereAcess.tb_c_ft_acess_apply = kwargs.get(key_apply_ftag_carac)
        ObjFTagCaractereAcess.tb_c_ft_acess_l_or_n = kwargs.get(key_letter_or_number_ftag_carac)
        ObjFTagCaractereAcess.save()
        return ObjFTagCaractereAcess


def return_formacao_tag_tipo_alim(ObjFTC, ObjFTCAcess, ObjFTCSinal, alimentacao, ObjFTagTipoALim=None, **kwargs):
    if not ObjFTagTipoALim:
        SearchFTagTipoALim = TbFormacaoTagTipoAlim.objects.filter(tb_t_ft_id_c_ft=ObjFTC,
                                                                  tb_t_ft_id_c_ft_sin=ObjFTCSinal,
                                                                  tb_t_ft_id_c_ft_acess=ObjFTCAcess,
                                                                  tb_t_ft_tipo_alim=alimentacao)
        if SearchFTagTipoALim:
            ObjFTagTipoALim = SearchFTagTipoALim[first_element_queryset]
        else:
            ObjFTagTipoALim = TbFormacaoTagTipoAlim(tb_t_ft_id_c_ft=ObjFTC, tb_t_ft_id_c_ft_sin=ObjFTCSinal,
                                                    tb_t_ft_id_c_ft_acess=ObjFTCAcess, tb_t_ft_tipo_alim=alimentacao)
    ObjFTagTipoALim.save()
    if not kwargs:
        return ObjFTagTipoALim
    else:
        ObjFTagTipoALim.tb_t_ft_caractere = kwargs.get(key_carac_ftag_alim)
        ObjFTagTipoALim.tb_t_ft_tipo_alim = kwargs.get(key_alim_ftag_alim)
        ObjFTagTipoALim.save()
        return ObjFTagTipoALim


def return_formacao_tag_tensao(ObjFTC, ObjFTCAcess, ObjFTCSinal, tensao, ObjFTagTensao=None, **kwargs):
    if not ObjFTagTensao:
        SearchFTagTensao = TbFormacaoTagTensao.objects.filter(tb_t_ft_id_c_ft=ObjFTC, tb_t_ft_id_c_ft_sin=ObjFTCSinal,
                                                              tb_t_ft_id_c_ft_acess=ObjFTCAcess,
                                                              tb_t_ft_tensao__range=(tensao - 0.0001, tensao + 0.0001))
        if SearchFTagTensao:
            ObjFTagTensao = SearchFTagTensao[first_element_queryset]
        else:
            ObjFTagTensao = TbFormacaoTagTensao(tb_t_ft_id_c_ft=ObjFTC, tb_t_ft_id_c_ft_sin=ObjFTCSinal,
                                                tb_t_ft_id_c_ft_acess=ObjFTCAcess, tb_t_ft_tensao=tensao)
    ObjFTagTensao.save()
    if not kwargs:
        return ObjFTagTensao
    else:
        ObjFTagTensao.tb_t_ft_caractere = kwargs.get(key_carac_ftag_tensao)
        ObjFTagTensao.tb_t_ft_tensao = kwargs.get(key_tensao_ftag_tensao)
        ObjFTagTensao.save()
        return ObjFTagTensao


def return_formacao_tag_fases(ObjFTC, ObjFTCAcess, ObjFTCSinal, fase, **kwargs):
    SearchFTagFase = TbFormacaoTagFases.objects.filter(tb_f_ft_id_c_ft=ObjFTC, tb_f_ft_id_c_ft_sin=ObjFTCSinal,
                                                       tb_f_ft_id_c_ft_acess=ObjFTCAcess, tb_f_ft_fase=fase)
    if SearchFTagFase:
        ObjFTagFase = SearchFTagFase[first_element_queryset]
    else:
        ObjFTagFase = TbFormacaoTagFases(tb_f_ft_id_c_ft=ObjFTC, tb_f_ft_id_c_ft_sin=ObjFTCSinal,
                                         tb_f_ft_id_c_ft_acess=ObjFTCAcess, tb_f_ft_fase=fase)
    ObjFTagFase.save()
    if not kwargs:
        return ObjFTagFase
    else:
        ObjFTagFase.tb_f_ft_caractere = kwargs.get(key_carac_ftag_fase)
        ObjFTagFase.save()
        return ObjFTagFase


def return_type_eqp_in_format_tbr(ObjEqp: TbEquipEletric):
    tipo_eqp = ObjEqp.tb_eq_ele_tipo
    if type_equip_painel in tipo_eqp or tipo_eqp == type_equip_trafo or tipo_eqp == type_equip_carga_auxiliar or tipo_eqp == type_equip_barramento:
        tipo_eqp_return = tipo_eqp
    else:
        SearchMotorInfo = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=ObjEqp)
        if SearchMotorInfo:
            type_tipo_partida = SearchMotorInfo[first_element_queryset].tb_info_motor_id_tp.tb_tp_tipo
            if type_tipo_partida == tipo_partida_direta:
                tipo_eqp_return = type_equip_motor_direct
            elif type_tipo_partida == tipo_partida_inversor:
                tipo_eqp_return = type_equip_motor_invert
            else:
                tipo_eqp_return = type_equip_motor_softstarter
        else:
            tipo_eqp_return = type_equip_motor_direct
    return tipo_eqp_return


def register_all_ftags_and_caractere(Osnum):
    """
    Funçãozinha bacana que vai registrar todas as formações de tag na OS e os caracteres do tipo neutro, terra e alimentação.
    Acessorios e sinais não teram seus caracteres registrados pois eles precisam de um sinal ou acessorio selecionado para fazer a amarração
    param Osnum: Número da OS
    return: None
    """
    ObjOs = return_tb_os(Osnum)
    for tipo_cabo in list_tipos_cabos_ftag:
        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo)
        for carac_num in range(2, 5 + 1):
            if tipo_cabo == tipo_cabo_ali_ftag or tipo_cabo == tipo_cabo_terra_ftag or tipo_cabo == tipo_cabo_neutro_ftag:
                multi_uni = [unipolar_ftag]
                if tipo_cabo == tipo_cabo_ali_ftag:
                    multi_uni.append(multipolar_ftag)
                for mu in multi_uni:
                    return_formacao_tag_caractere(ObjFTag, carac_num, mu)


def discover_sec_and_quant_in_str(sec_desc):
    if len(sec_desc.split('x')) == 1:
        quant = 1
        secao = sec_desc
    else:
        quant, secao = sec_desc.split('x')
    return quant, secao


def return_sec_quant_polaridade_in_lig(ObjLig: TbLigacao):
    """
    Funçãozinha que descobre a seção e quantidade de seção da ligação, caso algo esteja faltando para descobrir esses
    dados retorna uma descrição do que está faltando.
    param ObjLig -> Objeto de TbLigacao
    return quant -> quantidade de seção
           sec -> Número da seção do cabo(bitola)
           desc_error -> Descrição do que tem de errado na ligação caso exista, se ocorrer tudo certo vai ser None
    """
    desc_error = None
    tipo_func_lig = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo
    quant = None
    sec = None
    if tipo_func_lig == tipo_funcao_sinal:
        SinalOsLig = ObjLig.tb_lig_id_sos
        SearchSetupSinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=SinalOsLig)
        if SearchSetupSinal:
            secao_desc = SearchSetupSinal[first_element_queryset].tb_setup_sin_id_sec.tb_sec_desc
            quant, sec = discover_sec_and_quant_in_str(secao_desc)
        else:
            desc_error = 'Sinal não setado um setup'

    elif tipo_func_lig == tipo_funcao_acessorio:
        AcessOsLig = ObjLig.tb_lig_id_acess_os
        SearchSetupAcess = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=AcessOsLig)
        if SearchSetupAcess:
            secao_desc = SearchSetupAcess[first_element_queryset].tb_setup_acess_id_sec.tb_sec_desc
            quant, sec = discover_sec_and_quant_in_str(secao_desc)
        else:
            desc_error = 'Acessório não setado um setup'
    else:
        tipo_eqp_in_tbr = return_type_eqp_in_format_tbr(ObjLig.tb_lig_id_orig_eq_ele)
        tensao_carga = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao
        if tensao_carga:
            ObjOs = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p
            SearchTbrInfo = TbTbrInfo.objects.filter(tb_tbr_info_id_os=ObjOs,
                                                     tb_tbr_info_tipo_equipamento=tipo_eqp_in_tbr,
                                                     tb_tbr_info_tensao__range=(
                                                         tensao_carga - 0.0001, tensao_carga + 0.0001))
            if SearchTbrInfo:
                ObjTbrInfo = SearchTbrInfo[first_element_queryset]
                ObjCarga = ObjLig.tb_lig_id_orig_eq_ele
                if ObjCarga.tb_eq_ele_potencia_kw:
                    potencia_carga = ObjCarga.tb_eq_ele_potencia_kw
                elif ObjCarga.tb_eq_ele_potencia_cv:
                    potencia_carga = ObjCarga.tb_eq_ele_potencia_cv * 0.7355
                else:
                    if ObjCarga.tb_eq_ele_fp:
                        fp = ObjCarga.tb_eq_ele_fp
                    else:
                        fp = 1
                    potencia_carga = ObjCarga.tb_eq_ele_potencia_kva or 0
                    potencia_carga = fp * potencia_carga
                kwargs_update_eqp = {column_pot_kw: potencia_carga,
                                     column_status: ObjCarga.tb_eq_ele_id_stt.tb_stt_nome}
                return_tb_equip_eletric(ObjOs, ObjCarga.tb_eq_ele_tag, ObjCarga.tb_eq_ele_tipo, TbEquip=ObjCarga,
                                        **kwargs_update_eqp)
                SearchTbrLoad = TbTbrLoad.objects.filter(tb_tbr_load_id_tbr_info=ObjTbrInfo,
                                                         tb_tbr_load_id_pot__tb_pot_value__range=(
                                                             potencia_carga - 0.0001,
                                                             potencia_carga + 0.0001)).order_by(
                    'tb_tbr_load_distancia')
                if SearchTbrLoad:
                    distancia_parametro = get_distance_for_use_parameter(ObjLig)
                    if distancia_parametro:
                        ObjTbrLoadDistProx = None
                        for ObjTbrLoad in SearchTbrLoad:
                            if ObjTbrLoad.tb_tbr_load_distancia > distancia_parametro:
                                ObjTbrLoadDistProx = ObjTbrLoad
                                break
                        if ObjTbrLoadDistProx:
                            quant = ObjTbrLoadDistProx.tb_tbr_load_quant_sec
                            sec = ObjTbrLoadDistProx.tb_tbr_load_id_sec.tb_sec_nc_mm2
                        else:
                            desc_error = 'Distancias da TBR referente ao equipamento não bate com a distancia média'
                    else:
                        desc_error = 'OS não setada metodo de calculo'
                else:
                    desc_error = 'TBR não contem a potencia'
            else:
                desc_error = 'Sem TBR referente a ligação'
        else:
            desc_error = 'Carga sem tensão'
    return quant, str(sec), desc_error


def get_distance_for_use_parameter(ObjLig: TbLigacao):
    """
    Retorna a distancia que vai ser usada para puxar a seção e a quantidade da tbr
    param ObjLig: Objeto de TbLigacao
    return distancia_return -> Distancia que foi descoberta dentro da função
    """
    ObjOs = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p
    ObjEquipSA = TbEquipSubArea.objects.filter(tb_eq_sub_area_tag=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                               tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=ObjOs)
    if ObjEquipSA.exists():
        ObjEquipSA = ObjEquipSA[first_element_queryset]
    else:
        raise "Ouve um problema para se achar A TAG do equipamento na Area"
    ObjArea = ObjEquipSA.tb_eq_sub_area_id_sub_area.tb_sub_area_id_area
    distancia_media = 100 if not TbDistMedia.objects.filter(tb_dm_id_os=ObjOs,
                                                            tb_dm_id_area=ObjArea) else TbDistMedia.objects.get(
        tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea).tb_mc_dist
    ObjRotas = get_obj_rota_maior_distancia(ObjLig)
    if ObjRotas:
        ObjRotaPdms = ObjRotas
        if ObjRotaPdms.tb_rota_dist_manual_checked == 1:
            if ObjRotaPdms.tb_rota_dist_manual:
                distancia_return = ObjRotaPdms.tb_rota_dist_manual
                if distancia_return:
                    distancia_return = ceil(distancia_return)
                else:
                    distancia_return = 0
            else:
                distancia_return = distancia_media
        else:
            if ObjRotaPdms.tb_rota_dist_rota:
                distancia_return = ObjRotaPdms.tb_rota_dist_rota
                if distancia_return:
                    distancia_return = ceil(distancia_return)
                else:
                    distancia_return = 0
            else:
                distancia_return = distancia_media
    else:
        distancia_return = distancia_media
    return distancia_return


def get_obj_rota_maior_distancia(obj_ligacao: TbLigacao):
    """
    Função para se obter o objeto para rota com a maior distância, essa função compara 4 possiveis casos verificando
    as possibilidades onde se tem setagens manuais para
    :param obj_ligacao:
    :return:obj() TbRota
    """

    list_tags_ligacao = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__tb_lista_cabos_id_lig=obj_ligacao)
    list_tags_mod = [replace_all_special_caracteres_for_underscor(tag_cabo.tb_lc_tags_tag_cabo) for tag_cabo in
                     list_tags_ligacao]
    search_rota_pdms = TbRota.objects.filter(tb_rota_id_lig=obj_ligacao, tb_rota_circuito__in=list_tags_mod)
    obj_rota_maior_distancia_valida = None
    for objrota in search_rota_pdms:
        if not obj_rota_maior_distancia_valida:
            obj_rota_maior_distancia_valida = objrota
        else:
            #  caso onde ambos os objetos de rota tem a setagem para distância manual
            if objrota.tb_rota_dist_manual_checked == 1 and obj_rota_maior_distancia_valida.tb_rota_dist_manual_checked == 1:
                if convert_to_float(obj_rota_maior_distancia_valida.tb_rota_dist_manual) < convert_to_float(
                        objrota.tb_rota_dist_manual):
                    obj_rota_maior_distancia_valida = objrota
                    continue
            # caso onde a rota manual esteja setada para o objeto que já está guardado
            elif objrota.tb_rota_dist_manual_checked == 0 and obj_rota_maior_distancia_valida.tb_rota_dist_manual_checked == 1:
                if convert_to_float(obj_rota_maior_distancia_valida.tb_rota_dist_rota) < convert_to_float(
                        objrota.tb_rota_dist_manual):
                    obj_rota_maior_distancia_valida = objrota
                    continue
            # caso onde a rota manual esteja setada para o objeto objrota que está sendo verificado
            elif objrota.tb_rota_dist_manual_checked == 1 and obj_rota_maior_distancia_valida.tb_rota_dist_manual_checked == 0:
                if convert_to_float(obj_rota_maior_distancia_valida.tb_rota_dist_manual) < convert_to_float(
                        objrota.tb_rota_dist_rota):
                    obj_rota_maior_distancia_valida = objrota
                    continue
            #  caso onde ambos os objetos não estejam setado para rota manual
            else:
                if convert_to_float(obj_rota_maior_distancia_valida.tb_rota_dist_rota) < convert_to_float(
                        objrota.tb_rota_dist_rota):
                    obj_rota_maior_distancia_valida = objrota
                    continue

    return obj_rota_maior_distancia_valida


def create_dict_for_ftag_carac(apply, l_or_n):
    """
    Cria o dicionario no formato que precisa ser enviado como parametro na função get_caractere_the_time
    """
    return {key_apply_ftag_carac: apply, key_letter_or_number_ftag_carac: l_or_n}


def get_caractere_the_time(ObjLig, selected_option, datas_caractere, seq_num, ObjFTag: TbFormacaoTag, fase=None,
                           ObjFTagC=None,
                           ObjFTagCSinal=None,
                           ObjFTagCAcess=None):
    """
    Retorna o caractere que vai ser usado de acordo com os criterios de formacao de tag
    param ObjLig -> Objeto de TbLigacao
    param datas_caractere -> dicionario com dados do caractere da formacao de tag
    param selected_option -> Checkbox selecionado no caractere da formacao de tag
    param seq_num -> Numero respectivo ao cabo
    param fase -> Fase que o cabo se encontra
    param ObjFTagC -> Objeto de TbFormacaoTagCaractere
    param ObjFTagCSinal -> Objeto de TbFormacaoTagCaractereSinal
    param ObjFTagCAcess -> Objeto de TbFormacaoTagCaractereAcessorio
    return caractere_return -> O caractere da vez que vai ser utilizado
    """
    caractere_return = ''
    if selected_option == 'TENSAO':
        SearchTensoes = TbFormacaoTagTensao.objects.filter(tb_t_ft_id_c_ft=ObjFTagC, tb_t_ft_id_c_ft_sin=ObjFTagCSinal,
                                                           tb_t_ft_id_c_ft_acess=ObjFTagCAcess)

        if SearchTensoes:
            tipo_alim = ObjLig.tb_lig_id_tali.tb_tali_nome
            tensao_eqp = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao
            if not tipo_alim == type_ligacao_prin:

                alim_aux = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali,
                                                           tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele)
                if alim_aux.exists():
                    alim_aux = alim_aux[first_element_queryset]
                    tensao_eqp = alim_aux.tb_ali_aux_tensao

            if tensao_eqp:
                for ObjFTagTensao in SearchTensoes:
                    if ObjFTagTensao.tb_t_ft_tensao >= tensao_eqp - 0.0001 and ObjFTagTensao.tb_t_ft_tensao <= tensao_eqp + 0.0001:
                        caractere_return = ObjFTagTensao.tb_t_ft_caractere
                        break

    elif selected_option == 'ALIMENTACAO':
        SearchTensoes = TbFormacaoTagTipoAlim.objects.filter(tb_t_ft_id_c_ft=ObjFTagC,
                                                             tb_t_ft_id_c_ft_sin=ObjFTagCSinal,
                                                             tb_t_ft_id_c_ft_acess=ObjFTagCAcess)

        tipo_alim = ObjLig.tb_lig_id_tali.tb_tali_nome
        for ObjFTagTensao in SearchTensoes:
            if tipo_alim == ObjFTagTensao.tb_t_ft_tipo_alim:
                caractere_return = ObjFTagTensao.tb_t_ft_caractere
                break

    elif selected_option == 'FASE':
        if fase:
            SearchFases = TbFormacaoTagFases.objects.filter(tb_f_ft_id_c_ft=ObjFTagC, tb_f_ft_id_c_ft_sin=ObjFTagCSinal,
                                                            tb_f_ft_id_c_ft_acess=ObjFTagCAcess)
            if SearchFases:
                for ObjFTagFase in SearchFases:
                    if ObjFTagFase.tb_f_ft_fase == fase:
                        caractere_return = ObjFTagFase.tb_f_ft_caractere
                        break
    elif selected_option == 'SEQ':
        caractere_return = seq_num
    elif selected_option == 'CUB':
        if ObjFTag.tb_ft_tag_selected == 'ALIMENTADOR':
            caractere_return = ObjLig.tb_lig_id_dest_gav.tb_gav_id_cub.tb_cub_nome if ObjLig.tb_lig_id_dest_gav else ''
        else:
            caractere_return = ObjLig.tb_lig_id_orig_gav.tb_gav_id_cub.tb_cub_nome if ObjLig.tb_lig_id_orig_gav else ''
    elif selected_option == 'GAV':
        if ObjFTag.tb_ft_tag_selected == 'ALIMENTADOR':
            caractere_return = ObjLig.tb_lig_id_dest_gav.tb_gav_nome if ObjLig.tb_lig_id_dest_gav else ''
        else:
            caractere_return = ObjLig.tb_lig_id_orig_gav.tb_gav_nome if ObjLig.tb_lig_id_orig_gav else ''
    else:
        if datas_caractere[key_letter_or_number_ftag_carac]:
            caractere_return = datas_caractere[key_letter_or_number_ftag_carac]
    caractere_return = str(caractere_return).strip()
    return caractere_return


def transform_str_formacao_in_list(str_formacao):
    """
    Entrega o sistema dos cabos de forma facil do script interpretar
    param str_formacao -> String do sistema do cabo tudo bagunçada
    return list_return -> String bagunçada transformada em lista de facil interpretação
    """
    list_return = []
    str_quebrada = str_formacao.split('+')
    cont_fases = 0
    for i in str_quebrada:
        if '3F' in i:
            list_return.append(3)
        elif '2F' in i:
            list_return.append(2)
        elif 'N' in i:
            list_return.append(tipo_cabo_neutro_ftag)
        elif 'T' in i:
            list_return.append(tipo_cabo_terra_ftag)
        elif 'F' in i:
            cont_fases += 1
    if cont_fases > 0:
        list_return.append(cont_fases)
    return list_return


def create_tags_cabos_lig(ObjLig: TbLigacao, quant, formacao, sistema=None, dict_sequencial_equips={}):
    """
    Cria todas as tags relacionadas a ligação.
    param ObjLig -> Objeto de TbLigacao
    param quant -> Quantidade de secao(quantidade de cabos por fase)
    param formacao -> Formacao do cabo(unipolar|multipolar)
    return AllCabos -> Dicionario com todas as tags da ligação e seu respectivo nivel de tensão.
    """
    ObjOs = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p
    ObjFunc0s = ObjLig.tb_lig_id_fos
    tipo_func = ObjFunc0s.tb_fos_id_fg.tb_fg_tipo
    ObjFTag = return_formacao_tag(ObjOs, tipo_func)
    tag_selected_name = verify_and_return_tag_selected(ObjLig, ObjFTag.tb_ft_tag_selected)
    first_caractere = ObjFTag.tb_ft_first_caractere if ObjFTag.tb_ft_first_caractere else ''
    AllCabos = {}
    if tipo_func != tipo_funcao_alimentacao:
        for quant_cabos in range(1, int(quant) + 1):
            tag_cabo = ''
            for carac_num in range(2, 9 + 1):
                ObjFTagCSinal = None
                ObjFTagCAcess = None
                if tipo_func == tipo_funcao_sinal:
                    ObjFTagCSinal = return_formacao_tag_caractere_sinal(ObjFTag, carac_num, ObjLig.tb_lig_id_sos)
                    apply = bool(ObjFTagCSinal.tb_c_ft_sin_apply)
                    selected_option = ObjFTagCSinal.tb_c_ft_sin_selected_option
                    datas_carac = create_dict_for_ftag_carac(ObjFTagCSinal.tb_c_ft_sin_apply,
                                                             ObjFTagCSinal.tb_c_ft_sin_l_or_n)
                else:
                    ObjFTagCAcess = return_formacao_tag_caractere_acessorio(ObjFTag, carac_num,
                                                                            ObjLig.tb_lig_id_acess_os)
                    apply = bool(ObjFTagCAcess.tb_c_ft_acess_apply)
                    selected_option = ObjFTagCAcess.tb_c_ft_acess_selected_option
                    datas_carac = create_dict_for_ftag_carac(ObjFTagCAcess.tb_c_ft_acess_apply,
                                                             ObjFTagCAcess.tb_c_ft_acess_l_or_n)
                if apply:
                    tag_cabo += str(get_caractere_the_time(ObjLig, selected_option, datas_carac, quant_cabos, ObjFTag,
                                                           ObjFTagCSinal=ObjFTagCSinal, ObjFTagCAcess=ObjFTagCAcess))
            AllCabos[quant_cabos] = {key_tag_cabo: tag_selected_name + first_caractere + tag_cabo, key_nivel_cabo: None}
    else:

        if not sistema:
            ObjFCabo = TbFormacaoCabo.objects.get(tb_formacao_id_fos=ObjFunc0s)
            str_sistema = ObjFCabo.tb_formacao_n_or_t
        else:
            str_sistema = sistema
        tag_carga = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        ali_aux = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                  tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
        if ali_aux.exists():
            ali_aux = ali_aux[first_element_queryset]
            tensao_carga = ali_aux.tb_ali_aux_tensao
        else:
            tensao_carga = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao
        tag_carga_tensao = f"{tag_carga}_{tensao_carga}"
        if formacao == unipolar_ftag:
            system_list = transform_str_formacao_in_list(str_sistema)
            for quant_cabos in range(1, int(quant) + 1):
                if tag_carga_tensao in dict_sequencial_equips:
                    dict_sequencial_equips[tag_carga_tensao] += 1
                else:
                    dict_sequencial_equips[tag_carga_tensao] = 1
                for fase in system_list:
                    if type(fase) == int:
                        ObjFTag = return_formacao_tag(ObjOs, tipo_cabo_ali_ftag)
                        tag_selected_name = verify_and_return_tag_selected(ObjLig, ObjFTag.tb_ft_tag_selected)
                        first_caractere = ObjFTag.tb_ft_first_caractere if ObjFTag.tb_ft_first_caractere else ''
                        nivel_cabo = get_nivel_tensao_carga(ObjLig)

                        for quant_fase in range(1, fase + 1):
                            tag_cabo = ''
                            for carac_num in range(2, 9 + 1):
                                ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, unipolar_ftag)
                                datas_carac = create_dict_for_ftag_carac(ObjFTagC.tb_c_ft_apply,
                                                                         ObjFTagC.tb_c_ft_l_or_n)
                                if bool(ObjFTagC.tb_c_ft_apply):
                                    tag_cabo += str(get_caractere_the_time(ObjLig, ObjFTagC.tb_c_ft_selected_option,
                                                                           datas_carac,
                                                                           dict_sequencial_equips[tag_carga_tensao],
                                                                           ObjFTag,
                                                                           fase=transform_fase_in_int_for_letter[
                                                                               quant_fase],
                                                                           ObjFTagC=ObjFTagC))
                            AllCabos[f'{quant_cabos}-{transform_fase_in_int_for_letter[quant_fase]}'] = \
                                {key_tag_cabo: tag_selected_name + first_caractere + tag_cabo,
                                 key_nivel_cabo: nivel_cabo}
                    else:
                        tag_cabo = ''
                        ObjFTag = return_formacao_tag(ObjOs, fase)
                        tag_selected_name = verify_and_return_tag_selected(ObjLig, ObjFTag.tb_ft_tag_selected)
                        first_caractere = ObjFTag.tb_ft_first_caractere if ObjFTag.tb_ft_first_caractere else ''
                        for carac_num in range(2, 9 + 1):
                            ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, unipolar_ftag)
                            datas_carac = create_dict_for_ftag_carac(ObjFTagC.tb_c_ft_apply, ObjFTagC.tb_c_ft_l_or_n)
                            if bool(ObjFTagC.tb_c_ft_apply):
                                tag_cabo += str(get_caractere_the_time(ObjLig, ObjFTagC.tb_c_ft_selected_option,
                                                                       datas_carac,
                                                                       dict_sequencial_equips[tag_carga_tensao],
                                                                       ObjFTag, ObjFTagC=ObjFTagC))
                        AllCabos[f'{quant_cabos}-{fase}'] = {key_tag_cabo: tag_selected_name + first_caractere +
                                                                           tag_cabo, key_nivel_cabo: fase}
        else:
            for quant_cabos in range(1, int(quant) + 1):
                if tag_carga_tensao in dict_sequencial_equips:
                    dict_sequencial_equips[tag_carga_tensao] += 1
                else:
                    dict_sequencial_equips[tag_carga_tensao] = 1
                tag_cabo = ''
                nivel_cabo = get_nivel_tensao_carga(ObjLig)
                for carac_num in range(2, 9 + 1):
                    ObjFTagC = return_formacao_tag_caractere(ObjFTag, carac_num, multipolar_ftag)
                    selected_option = ObjFTagC.tb_c_ft_selected_option
                    datas_carac = create_dict_for_ftag_carac(ObjFTagC.tb_c_ft_apply, ObjFTagC.tb_c_ft_l_or_n)
                    if bool(ObjFTagC.tb_c_ft_apply):
                        tag_cabo += str(get_caractere_the_time(ObjLig, selected_option, datas_carac,
                                                               dict_sequencial_equips[tag_carga_tensao],
                                                               ObjFTag, ObjFTagC=ObjFTagC))
                AllCabos[quant_cabos] = {key_tag_cabo: tag_selected_name + first_caractere + tag_cabo,
                                         key_nivel_cabo: nivel_cabo}
    return AllCabos


def verify_and_return_tag_selected(ObjLig, tag_selected):
    """
    Mini funçãozinha que só retorna a tag (carga|alimentador) que vai ser utilizada para criar a tag do cabo
    param ObjLig -> Objeto de TbLigacao
    param tag_selected -> String dizendo qual das tags da ligação vai ser utilizado (alimentador|carga)
    return tag_selected_name -> A Tag verificada
    """
    tag_selected_name = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag
    if tag_selected != 'CARGA':
        tag_selected_name = ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag
    return tag_selected_name


def find_polaridade_funcao(ObjLig: TbLigacao, secao):
    """
    Descobre a formacao da ligação, se ela é multipolar ou unipolar.
    param ObjLig -> Objeto de TbLigacao
    param secao -> Valor da secao(bitela) que só vai ser utilizado para verificar se a formacao vai ser unipolar ou
                 multiplar dependendo a formacao do cabo
    return polaridade -> Formacao
    """
    ObjFuncOs = ObjLig.tb_lig_id_fos
    polaridade = multipolar_ftag
    tipo_funcao = ObjFuncOs.tb_fos_id_fg.tb_fg_tipo
    if tipo_funcao == tipo_funcao_alimentacao:
        SearchFormacaoCabo = TbFormacaoCabo.objects.filter(tb_formacao_id_fos=ObjFuncOs)
        if SearchFormacaoCabo:
            ObjFormacaoCabo = SearchFormacaoCabo[first_element_queryset]
            selected = ObjFormacaoCabo.tb_formacao_selected_bt
            use = 'bt'
            if ObjFuncOs.tb_fos_id_fg.tb_fg_tensao > 1000:
                use = 'mt'
                selected = ObjFormacaoCabo.tb_formacao_selected_mt
            if selected == 'potencia':
                potencia_carga = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kw
                if use == 'bt':
                    field_verify = ObjFormacaoCabo.tb_formacao_pot_bt
                else:
                    field_verify = ObjFormacaoCabo.tb_formacao_pot_mt
                if potencia_carga > field_verify:
                    polaridade = unipolar_ftag
            else:
                if use == 'bt':
                    field_verify = ObjFormacaoCabo.tb_formacao_sec_bt
                else:
                    field_verify = ObjFormacaoCabo.tb_formacao_sec_mt
                if secao > field_verify:
                    polaridade = unipolar_ftag
        else:
            polaridade = None
    return polaridade


def return_all_ligs_in_area(ObjArea: TbArea, ObjOs: TbOsProjeto):
    TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                  TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    AllLigs = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                       tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)
    return AllLigs


@shared_task(bind=True, name='weba1.eletrica.create_cabos_in_os')
def create_cabos_in_os(self, osnum, area, debug=False):
    """
    Funçãozona monster high que cria todas as tags da os e guarda o status de criação de cada ligação.
    param ObjOs -> Numero da OS
    return -> None
    """
    if not debug:
        progress = ProgressRecorder(create_cabos_in_os)
        progress.set_progress(1, 2, 'Coletando informações')
    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    AllLigs = return_all_ligs_in_area(ObjArea, ObjOs)

    if not debug:
        progress.set_progress(2, 3, 'Limpando registros antigos')

    TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                  TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    search_cabos_exists = TbListaCabos.objects.filter(
        tb_lista_cabos_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
        tb_lista_cabos_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea).order_by('-tb_lista_cabos_id')

    # if search_cabos_exists:
    #    for ObjListaCabos in search_cabos_exists:
    #        ObjListaCabos.delete()

    search_status_cabos_exists = TbStatusGeracaoCabo.objects.filter(
        tb_st_gc_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
        tb_st_gc_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)
    if search_status_cabos_exists:
        for ObjStatusGCabos in search_status_cabos_exists:
            ObjStatusGCabos.delete()
    if not debug:
        progress.set_progress(3, 3, 'Vamos iniciar a varredura em todas as ligações')
    cont_progress = 1
    method_calc = 'CALCCABOS'
    dict_aux_lig = {}
    try:
        for ObjLig in AllLigs:
            if not debug:
                progress.set_progress(cont_progress, len(AllLigs),
                                      f'Criando Tags na ligação {cont_progress}/{len(AllLigs)}')
            if method_calc == 'TBR':
                desc_status, status_gtag = create_tags_with_method_calc_tbr(ObjLig, dict_aux_lig)
            else:
                desc_status, status_gtag = create_tags_with_method_calc_cc(ObjLig, search_cabos_exists, dict_aux_lig)
            cont_progress += 1

            return_status_geracao_cabo(ObjLig,
                                       {key_status_status_gcabos: status_gtag, key_desc_status_gcabos: desc_status})
        fill_formacao_in_lc_tags(AllLigs)


    except Exception as e:
        print(e)
    create_file_status_gecacao_cabos(AllLigs, ObjOs, ObjArea)
    return f'Tags Criadas na OS: {osnum}!'


def fill_formacao_in_lc_tags(AllLigs):
    for ObjLig in AllLigs:
        if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao:
            if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao < 1000:
                search_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=ObjLig)
                if search_lista_cabos:
                    ObjLc = search_lista_cabos[first_element_queryset]
                    if ObjLc.tb_lista_cabos_polaridade != 'UNIPOLAR':
                        ObjConfigCC = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=ObjLig.tb_lig_id_fos)
                        if ObjConfigCC.exists():
                            ObjConfigCC = ObjConfigCC.first()
                            if ObjConfigCC.tb_c_cc_bt_uni_impares:
                                tags_in_lc = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=ObjLc)
                                if len(tags_in_lc) > 1:
                                    for index, ObjLcTag in enumerate(tags_in_lc):
                                        index = index + 1
                                        mod_2 = index % 2
                                        if ObjLcTag.tb_lc_tags_form_cabo == '1 x 4' or ObjLcTag.tb_lc_tags_form_cabo == '1 x 5':
                                            field_value_to_form = 'tb_c_cc_bt_uni_impares' if mod_2 != 0 else 'tb_c_cc_bt_uni_pares'
                                            ObjLcTag.tb_lc_tags_form_cabo = convert_upper_to_lower_formacao(
                                                ObjConfigCC.__dict__[field_value_to_form])
                                        ObjLcTag.save()


def convert_upper_to_lower_formacao(formacao):
    if formacao == '1X4':
        form_return = '1 x 4'
    else:
        form_return = '1 x 3'
    return form_return


def create_tags_with_method_calc_tbr(ObjLig: TbLigacao, dict_aux_lig={}):
    """
    Função utilizada para fazer os calculos pelo metodo de calculo da TBR
    @param ObjLig: Ligação que vai ser feita o calculo
    @type ObjLig: object
    @return: Status do calculo, Descrição do calculo
    @rtype: tuple
    """
    if bool(ObjLig.tb_lig_gera_cabos):
        quant, sec, desc_error = return_sec_quant_polaridade_in_lig(ObjLig)
        if quant and sec:
            sec = float(str(sec.replace(',', '.')))
            ObjSec = TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2__range=(sec - 0.0001, sec + 0.0001))
            polaridade_cabo = find_polaridade_funcao(ObjLig, sec)
            if polaridade_cabo:
                tags_lig = create_tags_cabos_lig(ObjLig, int(quant), polaridade_cabo, None, dict_aux_lig)
                nivel_tensao_not_exists = False
                not_isol_class_isol = False
                for cabo in tags_lig:
                    isol, class_isol = get_isol_and_class_isol(ObjLig, tags_lig[cabo][key_nivel_cabo])
                    if not isol and not class_isol:
                        nivel_tensao_not_exists = tags_lig[cabo][key_nivel_cabo]
                        not_isol_class_isol = True
                        break
                    else:
                        tags_lig[cabo][key_class_isol_cabo] = class_isol
                        tags_lig[cabo][key_isol_cabo] = isol
                if not not_isol_class_isol:
                    DatasListaCabos = {key_quant_sec_lista_cabos: int(quant),
                                       key_formacao_lista_cabos: polaridade_cabo, key_mc_lista_cabos: 'TBR'}
                    ObjListaCabos = return_lista_cabos(ObjLig, DatasListaCabos)
                    for cabo in tags_lig:
                        DatasListaCabosTags = {key_nivel_cabo: tags_lig[cabo][key_nivel_cabo], key_class_isol_cabo:
                            tags_lig[cabo][key_class_isol_cabo],
                                               key_isol_cabo: tags_lig[cabo][key_isol_cabo], key_rev_cabo: 0}
                        tag_cabo = tags_lig[cabo][key_tag_cabo]
                        return_lista_cabos_tags(ObjListaCabos, tag_cabo, DatasListaCabosTags)
                    status_gtag = status_sucess_gcabos
                    desc_status = 'OK'
                else:
                    status_gtag = status_error_gcabos
                    desc_status = f'Classe de isolação não definida em {nivel_tensao_not_exists}'
            else:
                desc_status = 'Função sem Formação de cabo'
                status_gtag = status_error_gcabos
        else:
            desc_status = desc_error
            status_gtag = status_error_gcabos
    else:
        desc_status = 'Ligação setada para não ser feito o cálculo do cabo'
        status_gtag = status_error_gcabos
    return desc_status, status_gtag


def return_status_geracao_cabo(ObjLig, DatasStatusGCabos):
    """
    Registra o status da ligação na hora de gerar o cabo
    @param ObjLig: Ligação para registrar o status
    @type ObjLig: object
    @param DatasStatusGCabos: Dados que respectivos aos campos da tabela
    @type DatasStatusGCabos: dict
    @return: Objeto de TbStatusGeracaoCabo
    @rtype: object
    """
    SearchStatus = TbStatusGeracaoCabo.objects.filter(tb_st_gc_id_lig=ObjLig)
    if SearchStatus:
        ObjStatusGCabos = SearchStatus[first_element_queryset]
        ObjStatusGCabos.tb_st_gc_status = DatasStatusGCabos[key_status_status_gcabos]
        ObjStatusGCabos.tb_st_gc_desc = DatasStatusGCabos[key_desc_status_gcabos]
    else:
        ObjStatusGCabos = TbStatusGeracaoCabo(tb_st_gc_id_lig=ObjLig,
                                              tb_st_gc_status=DatasStatusGCabos[key_status_status_gcabos],
                                              tb_st_gc_desc=DatasStatusGCabos[key_desc_status_gcabos])
    ObjStatusGCabos.save()
    return ObjStatusGCabos


def create_file_status_gecacao_cabos(all_ligs: [TbLigacao], os_p: TbOsProjeto, area: TbArea):
    """
    Função para criar o arquivo de status para a geração de cabos
    :param all_ligs: list() -> lista com TbLigacoes
    :param os_p: obj() -> TbOsProjeto
    :param area: obj() -> TbArea
    :return: None
    """
    obj_sgcf = TbStatusGeracaoCaboFile.objects.filter(tb_sgcf_id_os_p=os_p, tb_sgcf_id_area=area)
    if obj_sgcf.exists():
        obj_sgcf = obj_sgcf.first()
    else:
        obj_sgcf = TbStatusGeracaoCaboFile(tb_sgcf_id_os_p=os_p, tb_sgcf_id_area=area)
        obj_sgcf.save()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    # Define fill colors
    green_fill = PatternFill(start_color="00FF00", end_color="00FF00", fill_type="solid")
    orange_fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")

    # Optionally, create a header row
    header = ["Id_equipamento", "Tag_destino", "Tipo_Carga", "Tag_Origem", "Tipo_Origem", "Status_geracao"]

    ws.append(header)  # Writes header to the first row
    for lig in all_ligs:
        status_geracao = TbStatusGeracaoCabo.objects.filter(tb_st_gc_id_lig=lig)
        if status_geracao.exists():
            status_geracao = status_geracao.first()
            status_geracao = status_geracao.tb_st_gc_desc
        else:
            status_geracao = "Cabo não foi criado!"
        list_lig = [lig.tb_lig_id_orig_eq_ele.tb_eq_ele_id,
                    lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                    lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo,
                    lig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag,
                    lig.tb_lig_id_dest_eq_ele.tb_eq_ele_tipo,
                    status_geracao
                    ]
        ws.append(list_lig)  # This writes the row to the sheet

        # Identify the row index we just wrote
        current_row_index = ws.max_row

        # Check the last column's value (row_data[-1])
        last_value = str(list_lig[-1]).strip()

        # Decide which fill to use
        if last_value.lower() == "ok":
            fill_to_use = green_fill
        else:
            fill_to_use = orange_fill

        # Fill the entire row with the chosen color
        # We assume the row length is the same as the number of columns in row_data
        for col_index in range(1, len(list_lig) + 1):
            cell = ws.cell(row=current_row_index, column=col_index)
            cell.fill = fill_to_use
    path_for_file = path_status_geracao_cabos % (os_p.tb_os_p_num, area.tb_area_nome)
    os.makedirs(path_for_file, exist_ok=True)

    # Save the workbook to the specified file
    save_file_path = path_for_file + fr'\{arq_status_geracao % datetime.now().strftime("%d-%m-%Y_%H-%M")}'
    wb.save(save_file_path)
    obj_sgcf.tb_sgcf_path_file = save_file_path
    obj_sgcf.save()


def get_file_status_geracao(os_p: TbOsProjeto, area: TbArea):
    """
    Função para retornar arquivo gerado com status da lista de cabos
    :param os_p: obj() -> TbOsProjeto
    :param area: obj() -> TbArea
    :return: str() path do arquivo
    """
    file_path = r'C:\A1Fer\htdocs\a1ferramentas\templates\eletrica\geracao_cabos_template.xlsx'
    obj_sgcf = TbStatusGeracaoCaboFile.objects.filter(tb_sgcf_id_os_p=os_p, tb_sgcf_id_area=area)
    if obj_sgcf.exists():
        obj_sgcf = obj_sgcf.first()
        file_path = obj_sgcf.tb_sgcf_path_file
    return file_path


def get_isol_and_class_isol(ObjLig: TbLigacao, nivel_tensao):
    """
    Descobre a classe de isolação e isolação do cabo
    param ObjLig -> Objeto de TbLigacao
    param nivel_tensao -> BT|MT|NEUTRO|TERRA
    return isol -> Isolação em String
           class_isol -> Classe de isolação em String
    """
    tipo_lig = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo
    if tipo_lig == tipo_funcao_sinal:
        ObjSinalOs = ObjLig.tb_lig_id_sos
        ObjSetupSinal = TbSetupSinais.objects.get(tb_setup_sin_id_sinais_os=ObjSinalOs)
        isol = ObjSetupSinal.tb_setup_sin_id_isol.tb_isol_material
        class_isol = ObjSetupSinal.tb_setup_sin_ci_id_iso.tb_list_ci_desc
    elif tipo_lig == tipo_funcao_acessorio:
        ObjAcessOs = ObjLig.tb_lig_id_acess_os
        ObjSetupAcess = TbSetupAcessorios.objects.get(tb_setup_acess_id_acess_os=ObjAcessOs)
        isol = ObjSetupAcess.tb_setup_acess_id_isol.tb_isol_material
        class_isol = ObjSetupAcess.tb_setup_acess_ci_id_iso.tb_list_ci_desc
    else:
        SearchCIFunc = TbClasseIsolIsol.objects.filter(tb_ci_iso_id_fos=ObjLig.tb_lig_id_fos,
                                                       tb_ci_iso_id_ci__tb_ci_type=nivel_tensao)
        if SearchCIFunc:
            ObjClassIsol = SearchCIFunc[first_element_queryset]
            isol = ObjClassIsol.tb_ci_iso_id_iso.tb_isol_material
            class_isol = ObjClassIsol.tb_ci_iso_id_ci.tb_ci_id_list.tb_list_ci_desc
        else:
            isol = None
            class_isol = None
    return isol, class_isol


def get_nivel_tensao_carga(ObjLig: TbLigacao):
    """
    Verifica se a tensão vai ser BT|MT
    param ObjLig -> Objeto de TbLigacao
    return nivel_tensao -> nivel da tensão BT|MT
    """
    nivel_tensao = 'BT'
    tensao = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao
    if ObjLig.tb_lig_id_tali.tb_tali_nome != 'PRIN':
        ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                 tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
        tensao = ObjAliAux.tb_ali_aux_tensao
    if tensao > 1000:
        nivel_tensao = 'MT'
    return nivel_tensao


def return_lista_cabos(ObjLig: TbLigacao, DatasListaCabos, search_cabos_exists):
    """
    Registra Lista de cabos
    @param ObjLig: Ligação que vai amarrar com a lista de cabos
    @type ObjLig: object
    @param DatasListaCabos: Dicionario com os dados que vai pra dentro de lista de cabos
    @type DatasListaCabos: dict
    @return: Objeto de lista de cabos
    @rtype: object
    """
    for obj_lista_cabo in search_cabos_exists:
        if obj_lista_cabo.tb_lista_cabos_id_lig.pk == ObjLig.pk:
            obj_lista_cabo.delete()

    SearchListaCabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=ObjLig)
    if SearchListaCabos:
        ObjListaCabos = SearchListaCabos[first_element_queryset]
        ObjListaCabos.tb_lista_cabos_quant_sec = DatasListaCabos[key_quant_sec_lista_cabos]
        ObjListaCabos.tb_lista_cabos_polaridade = DatasListaCabos[key_formacao_lista_cabos]
        ObjListaCabos.tb_lista_cabos_method_calc = DatasListaCabos[key_mc_lista_cabos]
    else:
        ObjListaCabos = TbListaCabos(tb_lista_cabos_id_lig=ObjLig,
                                     tb_lista_cabos_quant_sec=DatasListaCabos[key_quant_sec_lista_cabos],
                                     tb_lista_cabos_polaridade=DatasListaCabos[key_formacao_lista_cabos],
                                     tb_lista_cabos_method_calc=DatasListaCabos[key_mc_lista_cabos])
    ObjListaCabos.save()
    return ObjListaCabos


def return_lista_cabos_tags(ObjListaCabos: TbListaCabos, TagCabo, DatasListaCabosTags):
    """
    Registra as tags dos cabos referente a lista de cabos
    @param ObjListaCabos: Objeto de TbListaCabos
    @type ObjListaCabos: object
    @param TagCabo: Tag do cabo que quer registrar
    @type TagCabo: str
    @param DatasListaCabosTags: Dados referentes aos campos da tabela
    @type DatasListaCabosTags: dict
    @return: Objeto registrado de TbListaCabosTags
    @rtype: object
    """
    if ObjListaCabos.tb_lista_cabos_quant_sec > 1:
        tipo_instalacao = 'LEITO'
    else:
        tipo_instalacao = 'ELETRODUTO'
    ObjListaCabosTag = TbListaCabosTags(tb_lc_tags_id_lc=ObjListaCabos, tb_lc_tags_tag_cabo=TagCabo,
                                        tb_lc_tags_class_isol=DatasListaCabosTags[key_class_isol_cabo],
                                        tb_lc_tags_isol=DatasListaCabosTags[key_isol_cabo],
                                        tb_lc_tags_nivel_tensao=DatasListaCabosTags[key_nivel_cabo],
                                        tb_lc_tags_form_cabo=DatasListaCabosTags[key_formacao_cabo],
                                        tb_lc_tags_sec_calc=DatasListaCabosTags[key_sec_lst_cabos_tags],
                                        tb_lc_tags_tipo_instalacao=tipo_instalacao
                                        )
    ObjListaCabosTag.save()
    return ObjListaCabosTag


def create_or_update_config_cc_bt(datas_c_cc):
    """
    Cria ou atualiza Configuração de calculo de cabos com base na função.
    param datas_c_cc: Dicionario com os dados da configuração de calculo de cabos que veio do front.
    return: String dizendo se foi criado ou atualizado a configuração de calculo de cabos da função.
    """
    ObjFuncOs = TbFuncaoOs.objects.get(pk=datas_c_cc['funcao'])
    conformacao_cabo = datas_c_cc['conformacao_cabos']['id']
    search_config_cc_bt = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=ObjFuncOs)
    if search_config_cc_bt:
        ObjConfigCCBT = search_config_cc_bt[first_element_queryset]
        ObjConfigCCBT.tb_c_cc_bt_id_modo_instal = datas_c_cc['maneira_instalar']
        ObjConfigCCBT.tb_c_cc_bt_id_sistema = datas_c_cc['sistema']
        ObjConfigCCBT.tb_c_cc_bt_id_cabo = datas_c_cc['cabo']
        ObjConfigCCBT.tb_c_cc_bt_id_temp_ambiente = datas_c_cc['temperatura_ambiente']
        ObjConfigCCBT.tb_c_cc_bt_id_conform = conformacao_cabo
        ObjConfigCCBT.tb_c_cc_bt_id_dist_uni = datas_c_cc['dist_unipolar']
        ObjConfigCCBT.tb_c_cc_bt_material_cond = datas_c_cc['material_cond']
        ObjConfigCCBT.tb_c_cc_bt_f_agrup = datas_c_cc['fator_agrup']
        ObjConfigCCBT.tb_c_cc_bt_corrent_curto = datas_c_cc['corrente_curto']
        ObjConfigCCBT.tb_c_cc_bt_harmonicos = datas_c_cc['harmonicos']
        ObjConfigCCBT.tb_c_cc_bt_id_sec_min = datas_c_cc['sec_min']
        ObjConfigCCBT.tb_c_cc_bt_id_sec_max = datas_c_cc['sec_max']
        ObjConfigCCBT.tb_c_cc_bt_cond_por_fase = datas_c_cc['condutores_fase']
        ObjConfigCCBT.tb_c_cc_bt_dp = datas_c_cc['disp_prot']
        ObjConfigCCBT.tb_c_cc_bt_dp_tempo_atuacao = datas_c_cc['tempo_atuacao_disp_prot']
        ObjConfigCCBT.tb_c_cc_bt_corrente_nom_disj = datas_c_cc['corrente_nominal_disj']
        ObjConfigCCBT.tb_c_cc_bt_corrente_curto_limitada = datas_c_cc['corrente_curto_limitada']
        ObjConfigCCBT.tb_c_cc_bt_queda_tensao_circuito = datas_c_cc['queda_tensao_circuito']
        ObjConfigCCBT.tb_c_cc_bt_queda_tensao_circuito_partida = datas_c_cc['queda_tensao_circuito_partida']
        ObjConfigCCBT.tb_c_cc_bt_circuito_desiquilibrado = int(datas_c_cc['e_desequilibrado'])
        ObjConfigCCBT.tb_c_cc_bt_corrente_regulada = datas_c_cc['corrente_regulada']
        ObjConfigCCBT.tb_c_cc_bt_tempo_livre = datas_c_cc['checkbox_tempo_livre']
        ObjConfigCCBT.tb_c_cc_bt_sobrecarga = datas_c_cc['checkbox_sobrecarga']
        ObjConfigCCBT.tb_c_cc_bt_curto_circuito = datas_c_cc['checkbox_cc']
        ObjConfigCCBT.tb_c_cc_bt_check_corrente_regulada = datas_c_cc['check_corrente_regulada']
        ObjConfigCCBT.tb_c_cc_bt_unipolar_checked = datas_c_cc['unipolar_checked']
        ObjConfigCCBT.tb_c_cc_bt_uni_pot_value = datas_c_cc['uni_value_pot']
        ObjConfigCCBT.tb_c_cc_bt_uni_sec_value = datas_c_cc['uni_value_sec']
        ObjConfigCCBT.tb_c_cc_bt_uni_impares = datas_c_cc['impares']
        ObjConfigCCBT.tb_c_cc_bt_uni_pares = datas_c_cc['pares']
        update_or_create = 'atualiza'
    else:
        ObjConfigCCBT = TbConfigCalcCabosBt(tb_c_cc_bt_id_func_os=ObjFuncOs,
                                            tb_c_cc_bt_id_modo_instal=datas_c_cc['maneira_instalar'],
                                            tb_c_cc_bt_id_sistema=datas_c_cc['sistema'],
                                            tb_c_cc_bt_id_cabo=datas_c_cc['cabo'],
                                            tb_c_cc_bt_id_temp_ambiente=datas_c_cc['temperatura_ambiente'],
                                            tb_c_cc_bt_id_conform=conformacao_cabo,
                                            tb_c_cc_bt_id_dist_uni=datas_c_cc['dist_unipolar'],
                                            tb_c_cc_bt_material_cond=datas_c_cc['material_cond'],
                                            tb_c_cc_bt_f_agrup=datas_c_cc['fator_agrup'],
                                            tb_c_cc_bt_corrent_curto=datas_c_cc['corrente_curto'],
                                            tb_c_cc_bt_harmonicos=datas_c_cc['harmonicos'],
                                            tb_c_cc_bt_id_sec_min=datas_c_cc['sec_min'],
                                            tb_c_cc_bt_id_sec_max=datas_c_cc['sec_max'],
                                            tb_c_cc_bt_cond_por_fase=datas_c_cc['condutores_fase'],
                                            tb_c_cc_bt_dp=datas_c_cc['disp_prot'],
                                            tb_c_cc_bt_dp_tempo_atuacao=datas_c_cc['tempo_atuacao_disp_prot'],
                                            tb_c_cc_bt_corrente_nom_disj=datas_c_cc['corrente_nominal_disj'],
                                            tb_c_cc_bt_corrente_curto_limitada=datas_c_cc['corrente_curto_limitada'],
                                            tb_c_cc_bt_queda_tensao_circuito=datas_c_cc['queda_tensao_circuito'],
                                            tb_c_cc_bt_queda_tensao_circuito_partida=
                                            datas_c_cc['queda_tensao_circuito_partida'],
                                            tb_c_cc_bt_circuito_desiquilibrado=int(datas_c_cc['e_desequilibrado']),
                                            tb_c_cc_bt_corrente_regulada=datas_c_cc['corrente_regulada'],
                                            tb_c_cc_bt_tempo_livre=datas_c_cc['checkbox_tempo_livre'],
                                            tb_c_cc_bt_sobrecarga=datas_c_cc['checkbox_sobrecarga'],
                                            tb_c_cc_bt_curto_circuito=datas_c_cc['checkbox_cc'],
                                            tb_c_cc_bt_check_corrente_regulada=datas_c_cc['check_corrente_regulada'],
                                            tb_c_cc_bt_unipolar_checked=datas_c_cc['unipolar_checked'],
                                            tb_c_cc_bt_uni_pot_value=datas_c_cc['uni_value_pot'],
                                            tb_c_cc_bt_uni_sec_value=datas_c_cc['uni_value_sec'],
                                            tb_c_cc_bt_uni_impares=datas_c_cc['impares'],
                                            tb_c_cc_bt_uni_pares=datas_c_cc['pares']
                                            )
        update_or_create = 'criada'
    ObjConfigCCBT.save()
    if datas_c_cc['all_funcs']:
        all_funcs_os_bt = TbFuncaoOs.objects.filter(Q(tb_fos_id_os=ObjFuncOs.tb_fos_id_os),
                                                    ~Q(tb_fos_id_fg__tb_fg_tensao__gt=1000))
        for ObjFuncOsBt in all_funcs_os_bt:
            if ObjFuncOsBt.pk != ObjFuncOs.pk:
                searchObjCCBt = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=ObjFuncOsBt)
                if searchObjCCBt:
                    ObjCCBt = searchObjCCBt[first_element_queryset]
                    ObjCCBt.delete()

        for ObjFuncOsBt in all_funcs_os_bt:
            if ObjFuncOsBt.pk != ObjFuncOs.pk:
                NewObjCCBt = ObjConfigCCBT
                NewObjCCBt.pk = None
                NewObjCCBt.tb_c_cc_bt_id_func_os = ObjFuncOsBt
                NewObjCCBt.save()
        return f'Configuração aplicada em todas as funções BT!'

    return f'Configuração Calc Cabos BT {update_or_create} na função: {ObjFuncOs.tb_fos_id_fg.tb_fg_nome}'


def discover_check_button_front_c_cc_mt(id_temperatura):
    """
    Diz se o botao do front vai estar checkado ou nao
    @param id_temperatura: id da temperatura que vai verificar
    @type id_temperatura: int
    @return: se o botao está checkado ou não
    @rtype: bool
    """
    ObjTemperaturaMt = cc_md.TbFatorCorrecaoTemperaturaMt.objects.get(pk=id_temperatura)
    check_button = True if ObjTemperaturaMt.tb_fat_cort_mt_ambiente == 'EXPOSTO' else False
    return check_button


def create_forms_data_front_c_cc_mt(ObjConfigCCMt: TbConfigCalcCabosMt):
    """
    Cria um dicionario que o front end consegue interpretar para preencher os formularios com seus respectivos valores
    @param ObjConfigCCMt: Configuração relacionada a funcao
    @type ObjConfigCCMt: object
    @return: Dicionario montado
    @rtype: dict
    """
    return {
        'maneira_install': ObjConfigCCMt.tb_config_cc_mt_id_maneira_intall,
        'classe_tensao': ObjConfigCCMt.tb_config_cc_mt_id_class_tensao,
        'cabo': ObjConfigCCMt.tb_config_cc_mt_id_cabo,
        'blindagem': ObjConfigCCMt.tb_config_cc_mt_id_blindagem,
        'tipo_cabo': ObjConfigCCMt.tb_config_cc_mt_tipo_cabo,
        'temperatura': ObjConfigCCMt.tb_config_cc_mt_id_temperatura,
        'check_button': discover_check_button_front_c_cc_mt(ObjConfigCCMt.tb_config_cc_mt_id_temperatura),
        'material': ObjConfigCCMt.tb_config_cc_mt_material,
        'queda_tensao': ObjConfigCCMt.tb_config_cc_queda_tensao_max,
        'queda_tensao_pt': ObjConfigCCMt.tb_config_cc_queda_tensao_max_partida,
        'f_agrup': ObjConfigCCMt.tb_config_cc_mt_fator_agrupamento,
        'icc': ObjConfigCCMt.tb_config_cc_mt_icc,
        'tempo_icc': ObjConfigCCMt.tb_config_cc_mt_tempo_icc,
        'sec_min': ObjConfigCCMt.tb_config_cc_mt_id_sec_min,
        'sec_max': ObjConfigCCMt.tb_config_cc_mt_id_sec_max,
        'f_profund': ObjConfigCCMt.tb_config_cc_mt_fator_profund,
        'f_resist_termica': ObjConfigCCMt.tb_config_cc_mt_fator_resist,
        'num_cond_fase': ObjConfigCCMt.tb_config_cc_mt_numero_condutores,
        'check_blind': bool(ObjConfigCCMt.tb_config_cc_mt_check_blind),
        'icc_terra': ObjConfigCCMt.tb_config_cc_mt_icc_terra,
        'tempo_icc_terra': ObjConfigCCMt.tb_config_cc_mt_tempo_icc_terra
    }


def create_forms_data_front_c_cc_bt(ObjConfigCCBt: TbConfigCalcCabosBt):
    """
    Prepara os dados do objeto de TbConfigCalcCabosBt para enviar para o front
    param ObjConfigCCBt: Objeto de TbConfigCalcCabosBt
    return: O dicionario pronto pra ser interpretado pelo front
    """
    return {
        'maneira_install': ObjConfigCCBt.tb_c_cc_bt_id_modo_instal,
        'sistema': ObjConfigCCBt.tb_c_cc_bt_id_sistema,
        'cabo': ObjConfigCCBt.tb_c_cc_bt_id_cabo,
        'temperatura_ambiente': ObjConfigCCBt.tb_c_cc_bt_id_temp_ambiente,
        'conformacao_cabos': ObjConfigCCBt.tb_c_cc_bt_id_conform,
        'dist_unipolar': ObjConfigCCBt.tb_c_cc_bt_id_dist_uni,
        'material_cond': ObjConfigCCBt.tb_c_cc_bt_material_cond,
        'fator_agrup': ObjConfigCCBt.tb_c_cc_bt_f_agrup,
        'corrente_curto': ObjConfigCCBt.tb_c_cc_bt_corrent_curto,
        'harmonicos': ObjConfigCCBt.tb_c_cc_bt_harmonicos,
        'sec_min': ObjConfigCCBt.tb_c_cc_bt_id_sec_min,
        'sec_max': ObjConfigCCBt.tb_c_cc_bt_id_sec_max,
        'cond_fase': ObjConfigCCBt.tb_c_cc_bt_cond_por_fase,
        'dp': ObjConfigCCBt.tb_c_cc_bt_dp,
        'dp_tempo_atuacao': ObjConfigCCBt.tb_c_cc_bt_dp_tempo_atuacao,
        'corrente_nom': ObjConfigCCBt.tb_c_cc_bt_corrente_nom_disj,
        'corrente_curto_lim': ObjConfigCCBt.tb_c_cc_bt_corrente_curto_limitada,
        'queda_tensao_circuito': ObjConfigCCBt.tb_c_cc_bt_queda_tensao_circuito,
        'queda_tensao_partida': ObjConfigCCBt.tb_c_cc_bt_queda_tensao_circuito_partida,
        'desequilibrado': ObjConfigCCBt.tb_c_cc_bt_circuito_desiquilibrado,
        'corrente_regulada': ObjConfigCCBt.tb_c_cc_bt_corrente_regulada,
        'checkbox_tempo_livre': ObjConfigCCBt.tb_c_cc_bt_tempo_livre,
        'checkbox_cc': ObjConfigCCBt.tb_c_cc_bt_curto_circuito,
        'checkbox_sobrecarga': ObjConfigCCBt.tb_c_cc_bt_sobrecarga,
        'checkbox_corrente_regulada': ObjConfigCCBt.tb_c_cc_bt_check_corrente_regulada,
        'unipolar_checked': ObjConfigCCBt.tb_c_cc_bt_unipolar_checked,
        'uni_value_pot': ObjConfigCCBt.tb_c_cc_bt_uni_pot_value,
        'uni_value_sec': ObjConfigCCBt.tb_c_cc_bt_uni_sec_value,
        'impares': ObjConfigCCBt.tb_c_cc_bt_uni_impares if ObjConfigCCBt.tb_c_cc_bt_uni_impares else '0',
        'pares': ObjConfigCCBt.tb_c_cc_bt_uni_pares if ObjConfigCCBt.tb_c_cc_bt_uni_pares else '0'
    }


def datas_setup_sinal_or_acess_cc(ObjLig: TbLigacao):
    """
    Retorna os dados do setup de sinais ou acessorios de acordo com o tipo da função
    @param ObjLig: Ligação que vai ser tirar o sinal ou o acessorio
    @type ObjLig: object
    @return: Dicionario com os dados ou None caso não tenha nada referente ao sinal ou acessorio
    @rtype: dict|None
    """
    tipo_func = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo
    if tipo_func == tipo_funcao_sinal:
        SearchSetupSinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=ObjLig.tb_lig_id_sos)
        if SearchSetupSinal:
            ObjSetupSinal = SearchSetupSinal[first_element_queryset]
            quant, sec = discover_sec_and_quant_in_str(ObjSetupSinal.tb_setup_sin_id_sec.tb_sec_desc)
            isol = ObjSetupSinal.tb_setup_sin_id_isol.tb_isol_material
            class_isol = ObjSetupSinal.tb_setup_sin_ci_id_iso.tb_list_ci_desc
            form = ObjSetupSinal.tb_setup_sin_id_form.tb_form_desc
            datas_return = {'class_isol': class_isol, 'isol': isol, 'quant': quant, 'sec': sec, 'form': form}
        else:
            datas_return = None
    elif tipo_func == tipo_funcao_acessorio:
        SearchSetupAcess = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=ObjLig.tb_lig_id_acess_os)
        if SearchSetupAcess:
            ObjSetupAcess = SearchSetupAcess[first_element_queryset]
            quant, sec = discover_sec_and_quant_in_str(ObjSetupAcess.tb_setup_acess_id_sec.tb_sec_desc)
            isol = ObjSetupAcess.tb_setup_acess_id_isol.tb_isol_material
            class_isol = ObjSetupAcess.tb_setup_acess_ci_id_iso.tb_list_ci_desc
            form = ObjSetupAcess.tb_setup_acess_id_form.tb_form_desc
            datas_return = {'class_isol': class_isol, 'isol': isol, 'quant': quant, 'sec': sec, 'form': form}
        else:
            datas_return = None
    else:
        datas_return = None
    return datas_return


def update_or_create_pot_in_wats_carga(ObjLig: TbLigacao, return_pot=False):
    """
    Garante que está tudo certo com a carga para poder prosseguir com a geração dos cabos, caso n existindo potencia
    presente no equipamento faz o calculo e atualiza
    @param ObjLig: Ligação qye a carga está presente
    @type ObjLig: object
    @return: variavel avisando se vai dar boa de prosseguir com a geração dos cabos para a ligação da vez
    @rtype: bool
    """
    error_in_update = False
    ObjTali = ObjLig.tb_lig_id_tali
    potencia = None
    if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo != 'ALIMENTACAO':
        if ObjTali.tb_tali_nome == 'PRIN':
            ObjCarga = ObjLig.tb_lig_id_orig_eq_ele
            if (
                    not ObjCarga.tb_eq_ele_potencia_kw and not ObjCarga.tb_eq_ele_potencia_cv and not ObjCarga.tb_eq_ele_potencia_kva) or (
            not ObjCarga.tb_eq_ele_tensao):
                error_in_update = True
            else:
                fp = ObjCarga.tb_eq_ele_fp if ObjCarga.tb_eq_ele_fp else 1
                if ObjCarga.tb_eq_ele_potencia_kw:
                    potencia = ObjCarga.tb_eq_ele_potencia_kw
                elif ObjCarga.tb_eq_ele_potencia_cv:
                    potencia = ObjCarga.tb_eq_ele_potencia_cv * 0.7355
                else:
                    potencia = ObjCarga.tb_eq_ele_potencia_kva or 0
                    potencia = fp * potencia
                kwargs_update_eqp = {column_pot_kw: potencia, column_status: ObjCarga.tb_eq_ele_id_stt.tb_stt_nome,
                                     key_fator_potencia: fp}
                return_tb_equip_eletric(ObjCarga.tb_eq_ele_id_os_p, ObjCarga.tb_eq_ele_tag, ObjCarga.tb_eq_ele_tipo,
                                        TbEquip=ObjCarga,
                                        **kwargs_update_eqp)
        else:
            ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                     tb_ali_aux_id_tali=ObjTali)
            if (
                    not ObjAliAux.tb_ali_aux_potencia_kw and not ObjAliAux.tb_ali_aux_potencia_kva and not ObjAliAux.tb_ali_aux_potencia_cv) or (
            not ObjAliAux.tb_ali_aux_tensao):
                error_in_update = True
            else:
                fp = ObjAliAux.tb_ali_aux_fp if ObjAliAux.tb_ali_aux_fp else 1
                if ObjAliAux.tb_ali_aux_potencia_kw:
                    potencia = ObjAliAux.tb_ali_aux_potencia_kw
                elif ObjAliAux.tb_ali_aux_potencia_cv:
                    potencia = ObjAliAux.tb_ali_aux_potencia_cv * 0.7355
                else:
                    potencia = fp * ObjAliAux.tb_ali_aux_potencia_kva
                kwargs_update_ali_aux = {column_status: ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_nome,
                                         column_pot_kw: potencia, key_fator_potencia: fp}
                return_tb_equip_eletric(Os=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p,
                                        TagEquip=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                        TipoEquip=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo,
                                        TipoLigacao=ObjTali, TbEquip=ObjLig.tb_lig_id_orig_eq_ele,
                                        **kwargs_update_ali_aux)
    if return_pot:
        return potencia
    else:
        return error_in_update


def get_corrente_in_eqp(ObjLig: TbLigacao):
    """
    Pega a corrente do equipamento, caso nao tenha faz os calculos descobre ela e atualiza ela no equipamento
    @param ObjEqp: Equipamento
    @type ObjEqp: object
    @return: A corrente que foi descoberta na função
    @rtype: float
    """
    if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN':
        ObjEqp = ObjLig.tb_lig_id_orig_eq_ele
        if ObjEqp.tb_eq_ele_corrente:
            corrente = ObjEqp.tb_eq_ele_corrente
        else:
            fp = ObjEqp.tb_eq_ele_fp if ObjEqp.tb_eq_ele_fp else 1
            pot_kw = ObjEqp.tb_eq_ele_potencia_kw
            if pot_kw:
                corrente = pot_kw / ObjEqp.tb_eq_ele_tensao * fp
            elif ObjEqp.tb_eq_ele_potencia_kva:
                corrente = ObjEqp.tb_eq_ele_potencia_kva / ObjEqp.tb_eq_ele_tensao
            elif ObjEqp.tb_eq_ele_potencia_cv:
                pot_kw = ObjEqp.tb_eq_ele_potencia_cv * 0.7355
                corrente = pot_kw / ObjEqp.tb_eq_ele_tensao * fp
            else:
                corrente = 0.01
            kwargs_update_eqp = {column_pot_kw: pot_kw, column_fator_potencia: fp, column_corrente: corrente,
                                 column_status: ObjEqp.tb_eq_ele_id_stt.tb_stt_nome}
            return_tb_equip_eletric(ObjEqp.tb_eq_ele_id_os_p, ObjEqp.tb_eq_ele_tag, ObjEqp.tb_eq_ele_tipo,
                                    TbEquip=ObjEqp,
                                    **kwargs_update_eqp)
    else:
        ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                 tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
        if ObjAliAux.tb_ali_aux_corrente:
            corrente = ObjAliAux.tb_ali_aux_corrente
        else:
            fp = ObjAliAux.tb_ali_aux_fp if ObjAliAux.tb_ali_aux_fp else 1
            pot_kw = ObjAliAux.tb_ali_aux_potencia_kw
            if pot_kw:
                corrente = pot_kw / ObjAliAux.tb_ali_aux_tensao * fp
            elif ObjAliAux.tb_ali_aux_potencia_kva:
                corrente = ObjAliAux.tb_ali_aux_potencia_kva / ObjAliAux.tb_ali_aux_tensao
            else:
                pot_kw = ObjAliAux.tb_ali_aux_potencia_cv * 0.7355
                corrente = pot_kw / ObjAliAux.tb_ali_aux_tensao * fp
            kwargs_update_ali_aux = {column_pot_kw: pot_kw, column_fator_potencia: fp, column_corrente: corrente,
                                     column_status: ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_nome}
            return_tb_equip_eletric(Os=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p,
                                    TagEquip=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                    TipoEquip=ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo,
                                    TipoLigacao=ObjLig.tb_lig_id_tali, TbEquip=ObjLig.tb_lig_id_orig_eq_ele,
                                    **kwargs_update_ali_aux)

    return corrente


def verify_tensao_and_queda_tensao_partida(ObjLig: TbLigacao, ObjConfigCCMt: TbConfigCalcCabosMt):
    """
    Verifica se a tensão da carga bate com a classe de tensão e verifica também se a carga é motor,
    sendo motor verifica se queda de tensão maxima está setada
    @param ObjLig: Objeto de TbLigacao
    @type ObjLig: object
    @param ObjConfigCCMt: Objeto da TbConfigCalcCabosMt setada pela função
    @type ObjConfigCCMt: object
    @return: Lista com todos os possiveis erros
    @rtype: list
    """
    list_msgs_error = []
    ObjClassTensao = cc_md.TbTensaoIsolMt.objects.get(pk=ObjConfigCCMt.tb_config_cc_mt_id_class_tensao)
    value_min = 1000 if ObjClassTensao.tb_ten_imt_tensao_min == 3600 else ObjClassTensao.tb_ten_imt_tensao_min
    value_max = ObjClassTensao.tb_ten_imt_tensao_max
    tensao_carga = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao
    if not (tensao_carga >= value_min and tensao_carga <= value_max):
        list_msgs_error.append('Classe de tensão não está batendo com a tensão do equipamento')
    if ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo == type_equip_motor:
        if not ObjConfigCCMt.tb_config_cc_queda_tensao_max_partida:
            list_msgs_error.append('A carga é um motor e não tem uma queda de tensão maxima na partida definida')
    return list_msgs_error


def create_dict_calc_cabos_mt(ObjLig: TbLigacao, ObjConfigCCMt: TbConfigCalcCabosMt):
    """
    Cria o dicionario que vai para a função de calculos mt de acordo com os dados na ligação e os setados na
    configuração do calculo de cabos
    @param ObjLig: Objeto de TbLigacao
    @type ObjLig: object
    @param ObjConfigCCMt: Configuração de cabo feita na Função da ligação respectiva, Objeto de TbConfigCalcCabosMt
    @type ObjConfigCCMt: object
    @return: Dicionario do mesmo formato que a função de calculo de mt esta preparada para receber ou mensagem de status
     caso algo esteja fora das regras
    @rtype: dict
    """
    error = False
    if ObjLig.tb_lig_id_tali.tb_tali_nome != 'PRIN':
        ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                 tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
        if not ObjAliAux.tb_ali_aux_tensao:
            error = True
    corrente = get_corrente_in_eqp(ObjLig)
    if not error:
        ObjCarga = ObjLig.tb_lig_id_orig_eq_ele
        corrente_partida = None
        motor = False
        fator_potencia_pt = None
        tipo_partida = None
        if ObjCarga.tb_eq_ele_tipo == type_equip_motor:
            datas_partida = return_datas_partida_motor(ObjCarga, corrente)
            motor = True
            corrente_partida = datas_partida['corrente_partida']
            fator_potencia_pt = datas_partida['fp_partida']
            tipo_partida = datas_partida['tp']
        list_with_errors = verify_tensao_and_queda_tensao_partida(ObjLig, ObjConfigCCMt)
        if len(list_with_errors) == 0:
            kwargs_func = {
                'Circuito': f'{ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag} - {ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag}',
                'ManeiraInstalar': ObjConfigCCMt.tb_config_cc_mt_id_maneira_intall,
                'TensaoServico': ObjCarga.tb_eq_ele_tensao if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN' else return_ali_aux_lig(
                    ObjLig, 'tb_ali_aux_tensao'),
                'CheckBoxSol': discover_check_button_front_c_cc_mt(ObjConfigCCMt.tb_config_cc_mt_id_temperatura),
                'ClassVoltage': ObjConfigCCMt.tb_config_cc_mt_id_class_tensao,
                'Cabo': ObjConfigCCMt.tb_config_cc_mt_id_cabo,
                'TemperaturaAmbiente': ObjConfigCCMt.tb_config_cc_mt_id_temperatura,
                'TipoCabo': ObjConfigCCMt.tb_config_cc_mt_tipo_cabo,
                'Comprimento': get_distance_for_use_parameter(ObjLig),
                'QuedaTensao': ObjConfigCCMt.tb_config_cc_queda_tensao_max,
                'CorrenteProjeto': corrente,
                'PotenciaAparente': ObjCarga.tb_eq_ele_potencia_kw if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN' else return_ali_aux_lig(
                    ObjLig, 'tb_ali_aux_potencia_kw'),
                'CorrenteCC': ObjConfigCCMt.tb_config_cc_mt_icc,
                'TempoCorrenteCC': ObjConfigCCMt.tb_config_cc_mt_tempo_icc,
                'SecaoMin': ObjConfigCCMt.tb_config_cc_mt_id_sec_min,
                'SecaoMax': ObjConfigCCMt.tb_config_cc_mt_id_sec_max,
                'FatorAgrupamento': ObjConfigCCMt.tb_config_cc_mt_fator_agrupamento,
                'Material': ObjConfigCCMt.tb_config_cc_mt_material,
                'QuedaTensaoPartida': ObjConfigCCMt.tb_config_cc_queda_tensao_max_partida,
                'CorrentePartida': corrente_partida,
                'FPPartida': fator_potencia_pt,
                'FPNominal': ObjCarga.tb_eq_ele_fp if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN' else return_ali_aux_lig(
                    ObjLig, 'tb_ali_aux_fp'),
                'TipoCarga': 'MOTOR' if motor else 'ALIMENTADOR',
                'Blindagem': ObjConfigCCMt.tb_config_cc_mt_id_blindagem,
                'Area': find_area_sub_area_by_os_tag(ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p,
                                                     ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[first_element_list],
                'OS': ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p.tb_os_p_num,
                'fator_resist_term': ObjConfigCCMt.tb_config_cc_mt_fator_resist,
                'fator_dist_terra': ObjConfigCCMt.tb_config_cc_mt_fator_profund,
                'tipo_partida': tipo_partida,
                'check_blind': bool(ObjConfigCCMt.tb_config_cc_mt_check_blind),
                'icc_fase': ObjConfigCCMt.tb_config_cc_mt_icc_terra,
                'tempo_icc': ObjConfigCCMt.tb_config_cc_mt_tempo_icc_terra,
                'numero_condutores': ObjConfigCCMt.tb_config_cc_mt_numero_condutores,
                'id_lig': ObjLig.pk
            }
            return kwargs_func
        else:
            return ', '.join(list_with_errors)
    else:
        return 'Sem tensão na alimentação auxiliar'


def return_datas_partida_motor(ObjCarga, corrente):
    """
    Retorna Tipo de partida, corrente na partida e fator de potencia de partida dos motores
    @param ObjCarga: Objeto de TbEquipEletric
    @type ObjCarga: object
    @return: Dicionario com as informações
    @rtype: dict
    """
    ObjInfoMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=ObjCarga)
    fator_potencia_pt = None
    try:
        ip_in = float(ObjInfoMotor.tb_info_motor_ip_in or 1)
        if not ip_in:
            ip_in = 1
    except ValueError:
        ip_in = 1
    corrente_partida = round(corrente * float(ip_in), 2)
    if ObjInfoMotor.tb_info_motor_fp_partida:
        fator_potencia_pt = ObjInfoMotor.tb_info_motor_fp_partida
    tipo_partida = ObjInfoMotor.tb_info_motor_id_tp.tb_tp_tipo if ObjInfoMotor.tb_info_motor_id_tp else 'DIRETA'
    return {'tp': tipo_partida, 'corrente_partida': corrente_partida, 'fp_partida': fator_potencia_pt}


def create_dict_calc_cabos_bt(ObjLig: TbLigacao, ObjConfigCC: TbConfigCalcCabosBt, id_tipo_cabo):
    """
    Transforma a configuração de calculo de cabos no formato que é aceito dentro da função de calc_cabos_bt
    @param ObjLig: Ligação
    @type ObjLig: object
    @param ObjConfigCC: Configuração de calculo de cabos linkada com a função
    @type ObjConfigCC: object
    @return: Dicionario no formato desejado
    @rtype: dict
    """
    corrente_partida = None
    fator_potencia_pt = None
    motor = False
    tipo_partida = None
    corrente = get_corrente_in_eqp(ObjLig)
    ObjCarga = ObjLig.tb_lig_id_orig_eq_ele
    if ObjCarga.tb_eq_ele_tipo == type_equip_motor:
        datas_partida = return_datas_partida_motor(ObjCarga, corrente)
        corrente_partida = datas_partida['corrente_partida']
        fator_potencia_pt = datas_partida['fp_partida']
        tipo_partida = datas_partida['tp']
        motor = True
    error = False
    if ObjLig.tb_lig_id_tali.tb_tali_nome != 'PRIN':
        ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                                 tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
        if not ObjAliAux.tb_ali_aux_tensao:
            error = True
    else:
        if not ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao:
            error = True
    if not error:
        try:
            # Possivel outra solução para os problemas do futuro.
            os_str = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p.tb_os_p_num
            area_str = find_area_sub_area_by_os_tag(ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p,
                                                    ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[first_element_list]
            os_id, area_id = search_id_area_os(os_str, area_str)
            maior_rev = TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_id).order_by(
                '-tb_rev_lc_rev_consolidado').first().tb_rev_lc_rev_consolidado
            circuito_dest_tag = TbRevListaCabos.objects.filter(tb_rev_lc_id_lig=ObjLig.pk,
                                                               tb_rev_lc_rev_consolidado=maior_rev,
                                                               tb_rev_lc_id_area=area_id,
                                                               tb_rev_lc_id_os=os_id).first().tb_rev_lc_circuito_alt
            x = search_route_cabo(os_id, area_id, ObjLig.pk, circuito_dest_tag)
        except Exception as e:
            print(e)
        kwargs_func_calc = {
            'circuito': f'{ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag} - {ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag}',
            'os': ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p.tb_os_p_num,
            'area': find_area_sub_area_by_os_tag(ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p,
                                                 ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[first_element_list],
            'project': ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p.tb_os_p_projeto,
            'id_maneira_instalacao': ObjConfigCC.tb_c_cc_bt_id_modo_instal,
            'id_sistema': ObjConfigCC.tb_c_cc_bt_id_sistema,
            'material_condutor': ObjConfigCC.tb_c_cc_bt_material_cond,
            'id_cabo': ObjConfigCC.tb_c_cc_bt_id_cabo,
            'comprimento': get_distance_for_use_parameter(ObjLig),
            # 'comprimento': search_route_cabo(os_id, area_id, ObjLig.pk, circuito_dest)[circuito_dest],
            'id_uni_multi': id_tipo_cabo,
            'id_temperatura': ObjConfigCC.tb_c_cc_bt_id_temp_ambiente,
            'id_unipolar_espacameno': ObjConfigCC.tb_c_cc_bt_id_dist_uni,
            'id_conformacao': ObjConfigCC.tb_c_cc_bt_id_conform,
            'tensao': ObjCarga.tb_eq_ele_tensao if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN' else return_ali_aux_lig(
                ObjLig, 'tb_ali_aux_tensao'),
            'corrente': corrente,
            'corrente_partida': corrente_partida,
            'fator_agrupamento': ObjConfigCC.tb_c_cc_bt_f_agrup,
            'corrente_cc': ObjConfigCC.tb_c_cc_bt_corrent_curto,
            'corrente_cc_limitada': ObjConfigCC.tb_c_cc_bt_corrente_curto_limitada,
            'queda_tensao_origem': ObjConfigCC.tb_c_cc_bt_queda_tensao_circuito,
            'queda_tensao_partida': ObjConfigCC.tb_c_cc_bt_queda_tensao_circuito_partida,
            'harmonico': ObjConfigCC.tb_c_cc_bt_harmonicos,
            'secao_minima': ObjConfigCC.tb_c_cc_bt_id_sec_min,
            'secao_maxima': ObjConfigCC.tb_c_cc_bt_id_sec_max,
            'numero_condutor': ObjConfigCC.tb_c_cc_bt_cond_por_fase,
            'e_motor': motor,
            'fator_potencia': ObjCarga.tb_eq_ele_fp if ObjLig.tb_lig_id_tali.tb_tali_nome == 'PRIN' else return_ali_aux_lig(
                ObjLig, 'tb_ali_aux_fp'),
            'fator_potencia_partida': fator_potencia_pt,
            'tempo_disp_protecao': ObjConfigCC.tb_c_cc_bt_dp_tempo_atuacao,
            'disjuntor': ObjConfigCC.tb_c_cc_bt_dp,
            'corrente_disjutor': ObjConfigCC.tb_c_cc_bt_corrente_nom_disj,
            'e_desequilibrado': ObjConfigCC.tb_c_cc_bt_circuito_desiquilibrado,
            'tipo_partida': tipo_partida,
            'corrente_regulada': ObjConfigCC.tb_c_cc_bt_corrente_regulada,
            'checkbox_tempo_livre': ObjConfigCC.tb_c_cc_bt_tempo_livre,
            'checkbox_sobrecarga': ObjConfigCC.tb_c_cc_bt_sobrecarga,
            'checkbox_cc': ObjConfigCC.tb_c_cc_bt_curto_circuito,
            'id_lig': ObjLig.pk
        }
        return kwargs_func_calc
    return False


def return_ali_aux_lig(ObjLig: TbLigacao, field_name_return):
    ObjAliAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                             tb_ali_aux_id_tali=ObjLig.tb_lig_id_tali)
    return ObjAliAux.__dict__[field_name_return]


def register_tb_lig_registros_saida(ObjLig: TbLigacao, id_rs, nivel_tensao):
    """
    Amarra a ligação com o registro de saida do calculo
    @param ObjLig: Ligação que vai ser amarrada
    @type ObjLig: object
    @param id_rs: id do regitro de saida gerado pelo calculo
    @type id_rs: int
    @param nivel_tensao: Nivel da tensao, BT ou MT
    @type nivel_tensao: str
    @return: Objeto com a amarração criada
    @rtype: object
    """
    search_lig = TbLigRegistrosSaida.objects.filter(tb_lig_rs_id_lig=ObjLig)
    if search_lig:
        ObjLigRs = search_lig[first_element_queryset]
        ObjLigRs.tb_lig_rs_id_rs = id_rs
        ObjLigRs.tb_lig_rs_nivel_tensao = nivel_tensao
    else:
        ObjLigRs = TbLigRegistrosSaida(tb_lig_rs_id_lig=ObjLig, tb_lig_rs_id_rs=id_rs,
                                       tb_lig_rs_nivel_tensao=nivel_tensao)
    ObjLigRs.save()
    return ObjLigRs


def return_tb_secao_nominal_cabos(value):
    """
    Retorna o objeto de secao nominal
    @param value: Valor que vai ser procurado para encontrar o objeto
    @type value: float
    @return: Objeto de secao nominal
    @rtype: object
    """
    ObjSec = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__range=(
    float(str(value).replace(',', '.')) - 0.0001, float(str(value).replace(',', '.')) + 0.0001))
    return ObjSec[first_element_queryset]


def create_tags_with_method_calc_cc(ObjLig: TbLigacao, search_cabos_exists, dict_aux_lig={}):
    """
    Faz os calculos com base na configuração de calculo de cabos
    @param ObjLig: Ligação que vai ser feito o calculo
    @type ObjLig: object
    @return: Status do calculo, Descrição do calculo
    @rtype: tuple
    """
    desc_status, status_gtag = '', ''
    error_in_update_pot = update_or_create_pot_in_wats_carga(ObjLig)
    ObjTali = ObjLig.tb_lig_id_tali
    # TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele, tb_ali_aux_id_tali=)
    tensao_carga = float(
        ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao or 0) if ObjTali.tb_tali_nome == 'PRIN' else float(
        TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele,
                                     tb_ali_aux_id_tali=ObjTali).tb_ali_aux_tensao or 0)
    tensao_funcao = float(ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao or 0)
    if (((tensao_carga + delta_float) < tensao_funcao) or ((
                                                                   tensao_carga - delta_float) > tensao_funcao)) and ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao:
        status_gtag = status_error_gcabos
        desc_status = 'Há uma diferença entre as tensões da carga e da função da ligação!'
        return desc_status, status_gtag
    if not ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao or not ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao:
        status_gtag = status_error_gcabos
        desc_status = 'Não há informações de tensão ou corrente na carga!'
        return desc_status, status_gtag
    if ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo == type_equip_motor:
        obj_info_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=ObjLig.tb_lig_id_orig_eq_ele)
        if obj_info_motor.exists():
            obj_info_motor = obj_info_motor.first()
            if not obj_info_motor.tb_info_motor_ip_in or not obj_info_motor.tb_info_motor_fp_partida:
                status_gtag = status_error_gcabos
                desc_status = 'Não há informações de IP/IN ou Fator de potência no motor!'
                return desc_status, status_gtag
        else:
            status_gtag = status_error_gcabos
            desc_status = 'Há um problema na configuração do Motor!'
            return desc_status, status_gtag
    if not ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_fp:
        status_gtag = status_error_gcabos
        desc_status = 'Não há informação do fator de potência no equipamento!'
        return desc_status, status_gtag
    if bool(ObjLig.tb_lig_gera_cabos):
        if not error_in_update_pot:
            FuncaoOs = ObjLig.tb_lig_id_fos
            isol = None
            class_isol = None
            quant_sec = None
            sec_calc = None
            formacao_in_ftag = None
            if FuncaoOs.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao:
                if FuncaoOs.tb_fos_id_fg.tb_fg_tensao < 1000:
                    search_config_cc = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=FuncaoOs)
                    if search_config_cc:
                        ObjConfigCC = search_config_cc[first_element_queryset]
                        ObjSistema = cc_md.TbSistemaLigacao.objects.get(pk=ObjConfigCC.tb_c_cc_bt_id_sistema)
                        formacao_in_ftag = formacao_padrao_lst_cabos_pdms(ObjSistema.tb_sis_lig_tipo)
                        id_tipo_cabo = cc_md.TbTipoCaboLigacao.objects.filter(Q(tb_tcl_id_sis_lig=ObjSistema),
                                                                              ~Q(tb_tcl_tipo='UNIPOLAR'))[
                            first_element_queryset].pk
                        try:
                            id_tipo_cabo_uni = cc_md.TbTipoCaboLigacao.objects.filter(tb_tcl_id_sis_lig=ObjSistema,
                                                                                      tb_tcl_tipo='UNIPOLAR')[
                                first_element_queryset].pk
                        except IndexError:
                            id_tipo_cabo_uni = id_tipo_cabo
                        if ObjConfigCC.tb_c_cc_bt_unipolar_checked == 'POT':
                            if ObjConfigCC.tb_c_cc_bt_uni_pot_value:
                                pot_carga = update_or_create_pot_in_wats_carga(ObjLig, True)
                                if pot_carga:
                                    if pot_carga > ObjConfigCC.tb_c_cc_bt_uni_pot_value:
                                        id_tipo_cabo = id_tipo_cabo_uni
                        elif ObjConfigCC.tb_c_cc_bt_unipolar_checked == 'SEC':
                            if ObjConfigCC.tb_c_cc_bt_uni_sec_value:
                                kwargs_for_calc_cabos_bt = create_dict_calc_cabos_bt(ObjLig, ObjConfigCC, id_tipo_cabo)
                                if kwargs_for_calc_cabos_bt:
                                    result_calc = calc_cabos_bt(rev_control=True, **kwargs_for_calc_cabos_bt)
                                    if result_calc['status']:
                                        sec_calc = cc_md.TbCalcCabosRegistroSaida.objects.get(
                                            pk=result_calc['data']).tb_calc_rs_sec_nom_cond_fase
                                        if sec_calc > ObjConfigCC.tb_c_cc_bt_uni_sec_value:
                                            id_tipo_cabo = id_tipo_cabo_uni
                        kwargs_for_calc_cabos_bt = create_dict_calc_cabos_bt(ObjLig, ObjConfigCC, id_tipo_cabo)

                        if kwargs_for_calc_cabos_bt:
                            result_calc = calc_cabos_bt(rev_control=True, **kwargs_for_calc_cabos_bt)
                            if result_calc['status']:
                                register_tb_lig_registros_saida(ObjLig, result_calc['data'], 'BT')
                                ObjRegistrosSaida = cc_md.TbCalcCabosRegistroSaida.objects.get(pk=result_calc['data'])
                                sec_calc = ObjRegistrosSaida.tb_calc_rs_sec_nom_cond_fase
                                sec_neutro = ObjRegistrosSaida.tb_calc_rs_secao_neutro
                                sec_terra = ObjRegistrosSaida.tb_calc_rs_secao_terra
                                quant_sec = ObjRegistrosSaida.tb_calc_rs_numero_cond_calc
                                formacao = cc_md.TbTipoCaboLigacao.objects.get(
                                    pk=id_tipo_cabo).tb_tcl_tipo
                                sistema = cc_md.TbSistemaLigacao.objects.get(
                                    pk=ObjConfigCC.tb_c_cc_bt_id_sistema).tb_sis_lig_tipo
                                id_cabo = ObjConfigCC.tb_c_cc_bt_id_cabo
                                ObjTipoCaboBt = cc_md.TbTipoCabosBt.objects.get(pk=id_cabo)
                                class_isol = f'{ObjTipoCaboBt.tb_tpc_bt_isol_mim / 1000}/{ObjTipoCaboBt.tb_tpc_bt_isol_max / 1000}'
                                isol = f'{ObjTipoCaboBt.tb_tpc_bt_material_isol}/{ObjTipoCaboBt.tb_tpc_bt_material_externo}'
                            else:
                                desc_status = result_calc['data']
                                status_gtag = status_error_gcabos
                        else:
                            status_gtag = status_error_gcabos
                            desc_status = 'Alimentação auxiliar sem Tensão'
                    else:
                        status_gtag = status_error_gcabos
                        desc_status = 'Função sem configuração definida'
                else:
                    search_config_cc_mt = TbConfigCalcCabosMt.objects.filter(tb_config_cc_mt_id_func=FuncaoOs)
                    formacao_in_ftag = '1 x 3'
                    if search_config_cc_mt:
                        ObjConfigCCMt = search_config_cc_mt[first_element_queryset]
                        kwargs_for_calc_cabos_mt = create_dict_calc_cabos_mt(ObjLig, ObjConfigCCMt)
                        if type(kwargs_for_calc_cabos_mt) == dict:

                            result_calc = calc_cabos_mt(rev_control=True, **kwargs_for_calc_cabos_mt)
                            if result_calc['status']:
                                register_tb_lig_registros_saida(ObjLig, result_calc['data'], 'MT')
                                ObjRegistroSaidaMt = cc_md.TbCalcCabosMtRegistroSaida.objects.get(
                                    pk=result_calc['data'])
                                sec_calc = ObjRegistroSaidaMt.tb_calc_rs_mt_sec_nom.tb_sec_nc_mm2
                                sec_neutro = None
                                sec_terra = None
                                quant_sec = ObjRegistroSaidaMt.tb_calc_rs_mt_num_condutores
                                formacao = discover_formacao_cabo_mt(
                                    ObjRegistroSaidaMt.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi)
                                sistema = '3F'
                                ObjClassIsol = cc_md.TbTensaoIsolMt.objects.get(
                                    pk=ObjConfigCCMt.tb_config_cc_mt_id_class_tensao)
                                class_isol_terra = ObjClassIsol.tb_ten_imt_tensao_min / 1000
                                class_isol_fase = int(ObjClassIsol.tb_ten_imt_tensao_max / 1000)
                                class_isol = f'{class_isol_terra}/{class_isol_fase} kV'
                                isol = cc_md.TbBlindagem.objects.get(
                                    pk=ObjConfigCCMt.tb_config_cc_mt_id_blindagem).tb_blin_material
                            else:
                                status_gtag = status_error_gcabos
                                desc_status = result_calc['data']
                        else:
                            status_gtag = status_error_gcabos
                            desc_status = kwargs_for_calc_cabos_mt
                    else:
                        status_gtag = status_error_gcabos
                        desc_status = 'Função sem configuração definida'
            else:
                datas_setup = datas_setup_sinal_or_acess_cc(ObjLig)
                if datas_setup:
                    isol = datas_setup['isol']
                    class_isol = datas_setup['class_isol']
                    quant_sec = datas_setup['quant']
                    sec_calc = datas_setup['sec']
                    sec_neutro = None
                    sec_terra = None
                    formacao = multipolar_ftag
                    sistema = None
                    formacao_in_ftag = datas_setup['form']
                else:
                    status_gtag = status_error_gcabos
                    desc_status = 'Setup não setado na função'
            if isol:
                if formacao == 'UNIPOLAR':
                    formacao_in_ftag = '1 x 1'
                tags_in_lig = create_tags_cabos_lig(ObjLig, quant_sec, formacao, sistema, dict_aux_lig)
                if formacao == 'UNIPOLAR':
                    tags_in_lig = insert_sec_in_tags_unipolar(tags_in_lig, sec_calc, sec_neutro, sec_terra)
                else:
                    tags_in_lig = insert_sec_in_tags_multipolar(tags_in_lig, sec_calc)
                datas_lista_cabos = {key_quant_sec_lista_cabos: quant_sec,
                                     key_formacao_lista_cabos: formacao, key_mc_lista_cabos: 'CALCCABOS'}
                deleta_cabo_da_ligacao(ObjLig)
                ObjListaCabos = return_lista_cabos(ObjLig, datas_lista_cabos, search_cabos_exists)
                for cabo in tags_in_lig:
                    datas_lista_cabos_tag = {key_nivel_cabo: tags_in_lig[cabo][key_nivel_cabo],
                                             key_class_isol_cabo: class_isol,
                                             key_isol_cabo: isol, key_formacao_cabo: formacao_in_ftag,
                                             key_sec_lst_cabos_tags: float(
                                                 str(tags_in_lig[cabo][key_sec_lst_cabos_tags]).replace(',', '.'))}
                    tag = tags_in_lig[cabo][key_tag_cabo]
                    return_lista_cabos_tags(ObjListaCabos, tag, datas_lista_cabos_tag)
                desc_status = 'OK'
                status_gtag = status_sucess_gcabos
        else:
            status_gtag = status_error_gcabos
            desc_status = 'Está faltando preencher alguns campos da carga!!'
    else:
        status_gtag = status_error_gcabos
        desc_status = 'Ligação está setada para não gerar o cabo'
    return desc_status, status_gtag


def deleta_cabo_da_ligacao(lig_equips: TbLigacao):
    list_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=lig_equips)
    for cabo in list_cabos:
        cabo.delete()


def insert_sec_in_tags_multipolar(tags_in_lig, sec_calc):
    dict_with_sec = tags_in_lig
    for cabo in dict_with_sec:
        dict_with_sec[cabo][key_sec_lst_cabos_tags] = sec_calc
    return dict_with_sec


def insert_sec_in_tags_unipolar(tags_in_lig, sec_calc, sec_neutro, sec_terra):
    quant_neutro = 0
    quant_terra = 0
    for cabo in tags_in_lig:
        if tags_in_lig[cabo][key_nivel_cabo] == 'NEUTRO':
            quant_neutro += 1
        elif tags_in_lig[cabo][key_nivel_cabo] == 'TERRA':
            quant_terra += 1
    if quant_neutro > 0:
        if quant_neutro == 1:
            dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(quant_neutro, 'NEUTRO', tags_in_lig,
                                                                          sec_calc, sec_neutro, sec_terra, [],
                                                                          delete=False)
        else:
            new_quant_neutro = quant_neutro % 2 + 1
            dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(new_quant_neutro, 'NEUTRO', tags_in_lig,
                                                                          sec_calc, sec_neutro, sec_terra, [],
                                                                          delete=True)
    else:
        dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(quant_neutro, 'NEUTRO', tags_in_lig,
                                                                      sec_calc, sec_neutro, sec_terra, [], delete=False)
    tags_in_lig = dict_with_sec
    niveis_ja_verificados = ['BT', 'NEUTRO']
    if quant_terra > 0:
        if quant_terra == 1:
            dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(quant_terra, 'TERRA', tags_in_lig,
                                                                          sec_calc, sec_neutro, sec_terra,
                                                                          niveis_ja_verificados, delete=False)
        else:
            new_quant_terra = quant_terra % 2 + 1
            dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(new_quant_terra, 'TERRA', tags_in_lig,
                                                                          sec_calc, sec_neutro, sec_terra,
                                                                          niveis_ja_verificados, delete=True)
    else:
        dict_with_sec = del_cabos_neutros_terras_not_use_in_cabos_lig(quant_neutro, 'TERRA', tags_in_lig,
                                                                      sec_calc, sec_neutro, sec_terra,
                                                                      niveis_ja_verificados, delete=False)
    return dict_with_sec


def del_cabos_neutros_terras_not_use_in_cabos_lig(new_quant_neutro, neutro_or_terra, tags_in_lig,
                                                  sec_calc, sec_neutro, sec_terra, niveis_ja_verificados, delete=True):
    news_tags_in_lig = tags_in_lig
    sec_in_nivel = sec_neutro if neutro_or_terra == 'NEUTRO' else sec_terra
    if delete:
        keys_del = []
        quant_neutro_terra = 0
        for cabo in tags_in_lig:
            if tags_in_lig[cabo][key_nivel_cabo] == neutro_or_terra:
                quant_neutro_terra += 1
                if quant_neutro_terra > new_quant_neutro:
                    keys_del.append(cabo)
        for key in keys_del:
            news_tags_in_lig.pop(key)
        sec_in_nivel = sec_calc
    for cabo in news_tags_in_lig:
        if not news_tags_in_lig[cabo][key_nivel_cabo] in niveis_ja_verificados:
            news_tags_in_lig[cabo][key_sec_lst_cabos_tags] = sec_in_nivel if news_tags_in_lig[cabo][key_nivel_cabo] == \
                                                                             neutro_or_terra else sec_calc
    return news_tags_in_lig


def salva_codigos_alimentacao_a1mat(num_os, funcao_OS, UNIPOLAR, BIPOLAR, TRIPOLAR, TETRAPOLAR, PENTAPOLAR, SHIELD,
                                    all_func=False):
    """
    Função para cadastrar codigos do a1mat a partir da FunçãoOs, a função pode cadastrar em apenas uma função ou em todas
    a partir da variável all_funcs
    :param num_os: str() -> número da string
    :param funcao_OS: int() -> id
    :param UNIPOLAR:
    :param BIPOLAR:
    :param TRIPOLAR:
    :param TETRAPOLAR:
    :param PENTAPOLAR:
    :param SHIELD:
    :param all_func:
    :return:
    """
    if not all_func:
        objfunc_a1 = TbFuncaoOs.objects.get(tb_fos_id_fg=funcao_OS,
                                            tb_fos_id_os=num_os)
        create_importacao_cabo_codigo(objfunc_a1, UNIPOLAR, BIPOLAR, TRIPOLAR, TETRAPOLAR, PENTAPOLAR, SHIELD)
    else:
        list_funcs_os = TbFuncaoOs.objects.filter(tb_fos_id_os=num_os)
        for func_os in list_funcs_os:
            create_importacao_cabo_codigo(func_os, UNIPOLAR, BIPOLAR, TRIPOLAR, TETRAPOLAR, PENTAPOLAR, SHIELD)


def create_importacao_cabo_codigo(obj_func_os: TbFuncaoOs, UNIPOLAR, BIPOLAR, TRIPOLAR, TETRAPOLAR, PENTAPOLAR, SHIELD):
    """
    Função para cadastrar codigos do a1mat a partir da FunçãoOs
    :param obj_func_os: obj() -> objeto de TbFuncaoOs
    :param UNIPOLAR: str() -> código para cabos unipolares
    :param BIPOLAR: str() -> código para cabos bipolar
    :param TRIPOLAR: str() -> código para cabos tripolar
    :param TETRAPOLAR: str() -> código para cabos tetrapolar
    :param PENTAPOLAR: str() -> código para cabos pentapolar
    :param SHIELD: str() -> código para cabos shield
    :return: None
    """
    obj = TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=obj_func_os.tb_fos_id)

    if obj.exists():
        obj = obj[0]
        obj.tb_imp_cod_unipolar = UNIPOLAR
        obj.tb_imp_cod_bipolar = BIPOLAR
        obj.tb_imp_cod_tripolar = TRIPOLAR
        obj.tb_imp_cod_tetrapolar = TETRAPOLAR
        obj.tb_imp_cod_pentapolar = PENTAPOLAR
        obj.tb_imp_cod_shield = SHIELD
        obj.save()
    else:
        obj = TbImportacaoCaboCodigo(
            tb_imp_cod_id_fos=obj_func_os,
            tb_imp_cod_unipolar=UNIPOLAR,
            tb_imp_cod_bipolar=BIPOLAR,
            tb_imp_cod_tripolar=TRIPOLAR,
            tb_imp_cod_tetrapolar=TETRAPOLAR,
            tb_imp_cod_pentapolar=PENTAPOLAR,
            tb_imp_cod_shield=SHIELD)
        obj.save()


def salva_codigos_sinais_a1mat(ctrl, os_num, id_sinal, cod_sinal):
    sinal = TbSinaisOs.objects.get(tb_sos_id_sinais=id_sinal, tb_sos_id_os_p=os_num)
    obj_sin = TbImportacaoSinais.objects.filter(tb_imp_sin_id_os=sinal.tb_sos_id)

    if obj_sin.exists():
        obj = obj_sin[0]
        obj.tb_imp_cod_sinais = cod_sinal
        obj.save()
        if ctrl == 0:
            return {'success': 'Códigos atualizados'}
    else:
        obj = TbImportacaoSinais(tb_imp_sin_id_os=sinal,
                                 tb_imp_cod_sinais=cod_sinal)

        obj.save()
        if ctrl == 0:
            return {'success': 'Códigos cadastrados'}


def salva_codigos_acessorio_a1mat(ctrl, os_num, id_acesorio, cod_acessorio):
    acessorio = TbAcessoriosOs.objects.get(tb_acess_os_id_acess=id_acesorio, tb_acess_os_id_os_p=os_num)
    obj_acess = TbImportacaoAcessorios.objects.filter(tb_imp_acess_id_os=acessorio.tb_acess_os_id)

    if obj_acess.exists():
        obj = obj_acess[0]
        obj.tb_imp_cod_acess = cod_acessorio
        obj.save()
        if ctrl == 0:
            return {'success': 'Códigos atualizados'}
    else:
        obj = TbImportacaoAcessorios(
            tb_imp_acess_id_os=acessorio,
            tb_imp_cod_acess=cod_acessorio)
        obj.save()
        if ctrl == 0:
            return {'success': 'Códigos cadastrados'}


def salva_codigos_terra_neutro_a1mat(ctrl, num_os, terra, neutro):
    obj_cabo = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=num_os)
    if obj_cabo.exists():

        for i in obj_cabo:
            i.delete()

        mensagem = {'success': 'Códigos atualizados'}
    else:
        mensagem = {'success': 'Códigos cadastrados'}

    obj = TbImportacaoCabos(
        tb_imp_cabos_id_os=num_os,
        tb_imp_cabos_cod_terra=terra,
        tb_imp_cabos_cod_neutro=neutro)
    obj.save()
    return mensagem


def salva_codigos_terminais_tipo_curto_e_longo_a1mat(os_num, dados):
    try:
        # Caso materias não forem preenchidos retorna erro
        if dados['tipo_curto'] == '' and dados['tipo_longo'] == '':
            return {'error': f"Falha no cadastro dos terminais. Códigos não encontrados no banco de materiais!"}

        # Verifica se material tipo_curto existe
        if dados['tipo_curto'] != '':
            if not dados['tipo_curto'].startswith('JTCO'):
                return {
                    'error': f"Falha no cadastro dos terminais. Código({dados['tipo_curto']}) fora do padrão ('JTCO')!"}
            else:
                tipo_curto = TbMaterial.objects.filter(material_code__istartswith=dados['tipo_curto'])
                if tipo_curto.exists():
                    dados['tipo_curto'] = verify_rule_in_code_a1mat(tipo_curto)
                else:
                    return {'error': f"Falha no cadastro dos terminais. Código({dados['tipo_curto']}) não encontrado!"}
        # Verifica se material tipo_longo existe
        if dados['tipo_longo'] != '':
            if not dados['tipo_longo'].startswith('JTCO'):
                return {
                    'error': f"Falha no cadastro dos terminais. Código({dados['tipo_longo']}) fora do padrão ('JTCO')!"}
            else:
                tipo_longo = TbMaterial.objects.filter(material_code__istartswith=dados['tipo_longo'])
                if tipo_longo.exists():
                    dados['tipo_longo'] = verify_rule_in_code_a1mat(tipo_longo)
                else:
                    return {'error': f"Falha no cadastro dos terminais. Código({dados['tipo_longo']}) não encontrado!"}

        # Busca objeto de importação dos terminais
        obj = TbImportacaoTerminais.objects.filter(tb_imp_term_id_os=os_num, tb_imp_term_sec=dados['secao'])
        # Verifica se o objeto existe
        if obj.exists():
            obj = obj[0]
            obj.tb_imp_term_id_os = os_num
            obj.tb_imp_term_sec = dados['secao']
            obj.tb_imp_term_tipo_curto = str(dados['tipo_curto'])[0:9]
            obj.tb_imp_term_tipo_longo = str(dados['tipo_longo'])[0:9]
            obj.save()
            result = {'success': 'Código(s) atualizado(s)'}

        # Caso não existe cria um objeto novo no db
        else:
            obj = TbImportacaoTerminais(
                tb_imp_term_id_os=os_num,
                tb_imp_term_sec=dados['secao'],
                tb_imp_term_tipo_curto=str(dados['tipo_curto'])[0:9],
                tb_imp_term_tipo_longo=str(dados['tipo_longo'])[0:9])
            obj.save()
            result = {'success': 'Código(s) cadastrado(s)'}

        return result

    except Exception as e:
        return {'error': f"Falha na geração do plano de corte. Erro: {str(e)}"}


@shared_task(bind=True, name='eletrica.utils.percorre_excel_e_trata_dados')
def percorre_excel_e_trata_dados(self, os_num, file, debug=False):
    """
    Função para percorrer, verificar e tradar códigos de materiais antes de cadastrar.
    """
    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(percorre_excel_e_trata_dados)
        progress.set_progress(1, 5, 'Verificando requisitos de cadastro...')
        sleep(1)

    try:
        try:
            document_xlsx = pd.read_excel(file, header=3)
        except:
            return {'error': 'Não foi possível abrir o arquivo, pois o tipo é diferente de (.xlsx)!'}
        if document_xlsx.empty:
            return {'error': 'Arquivo vazio, favor preencher antes de importar para ferramenta!'}
        document_xlsx.drop(index=document_xlsx.index[0], axis=0, inplace=True)
        df_codigos = document_xlsx
        define_dict_cod = {'FUNCAO': 100, 'UNIPOLAR': 10, 'BIPOLAR': 10, 'TRIPOLAR': 10,
                           'TETRAPOLAR': 10, 'PENTAPOLAR': 10, 'SHIELD': 10,
                           'NOME SINAIS': 11, 'CODIGO SINAIS': 11, 'NOME ACESSORIOS': 11,
                           'CÓDIGO ACESSORIOS': 11, 'CÓDIGO TERRA': 10, 'CÓDIGO NEUTRO': 10}

        df_alimentacao = df_codigos.iloc[:, 0:7]
        df_sinais = df_codigos.iloc[:, 7:9]
        df_acessorios = df_codigos.iloc[:, 9:11]
        df_terra_neutro = df_codigos.iloc[:, 11:13]

        list_item = []
        success_item = []
        if not df_alimentacao.empty:
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(2, 4, 'Percorendo alimentações...')
                sleep(500 / 1000)

            # Remove todas as linhas que contêm pelo menos um valor NaN
            df_alimentacao = df_alimentacao.dropna()

            # Busca o Id da função conforme a string na coluna FUNCAO
            df_alimentacao['id_funcao'] = [
                TbFuncaoOs.objects.filter(tb_fos_id_fg__tb_fg_nome=i, tb_fos_id_os__tb_os_p_id=os_num)[
                    0].tb_fos_id_fg.pk
                if TbFuncaoOs.objects.filter(tb_fos_id_fg__tb_fg_nome=i, tb_fos_id_os__tb_os_p_id=os_num).exists()
                else np.nan
                for i in df_alimentacao['FUNCAO'].tolist()]

            # Verifica se contém valores nulos no dataframe
            if df_alimentacao['id_funcao'].isnull().any():
                nan_rows = df_alimentacao[df_alimentacao['id_funcao'].isnull()]
                name_unique = [i for i in nan_rows['FUNCAO'].unique()]
                str_list = ', \n'.join(name_unique)
                str_list += ' - não encontrado(s), nome da função diferente do A1pro.'
                return {'error': str_list}
            else:
                # Percorre dataframe de alimentação e verifica se a quantidade de caracteres esta de acordo
                for index, row in df_alimentacao.iterrows():
                    for item in row.index.values:
                        if item != 'FUNCAO':
                            if item in define_dict_cod:
                                if not len(row[item]) == define_dict_cod[item]:
                                    list_item += [row[item] + ' - tamanho do código deve ser de ' + str(
                                        define_dict_cod[item]) + ' caracteres']
                                else:
                                    list_material_not_exists = TbMaterial.objects.filter(
                                        material_code__istartswith=row[item])
                                    if not list_material_not_exists:
                                        list_item += ["'FUNCAO'->" + row[
                                            item] + ' - Código não encontrados no banco de materiais']

                # Caso encontre erros retorna as respectivas linhas
                if list_item:
                    str_list = ', \n'.join(list_item)
                    return {'error': str_list}
                else:
                    # Atualiza o status do celery
                    if not debug:
                        progress.set_progress(3, 4, 'Salvando dados...')
                        sleep(300 / 1000)

                    # Cadastra dados no banco através da função abaixo
                    for index, row in df_alimentacao.iterrows():
                        salva_codigos_alimentacao_a1mat(os_num, row['id_funcao'], row['UNIPOLAR'],
                                                        row['BIPOLAR'],
                                                        row['TRIPOLAR'], row['TETRAPOLAR'], row['PENTAPOLAR'],
                                                        row['SHIELD'])
                    success_item += ['Alimentação cadastradas com sucesso!']

        if not df_sinais.empty:
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(2, 5, 'Percorendo sinais...')
                sleep(500 / 1000)

            # Remove todas as linhas que contêm pelo menos um valor NaN
            df_sinais = df_sinais.dropna()

            # Busca o Id do sinal conforme a string na coluna NOME SINAIS
            df_sinais['id_sinal'] = [TbSinaisOs.objects.get(tb_sos_id_sinais__tb_sinais_nome=i,
                                                            tb_sos_id_os_p=os_num).tb_sos_id_sinais.pk
                                     if TbSinaisOs.objects.filter(tb_sos_id_sinais__tb_sinais_nome=i,
                                                                  tb_sos_id_os_p=os_num) else np.nan for
                                     i in df_sinais['NOME SINAIS'].tolist()]

            # Verifica se contém valores nulos no dataframe
            if df_sinais['id_sinal'].isnull().any():
                nan_rows = df_sinais[df_sinais['id_sinal'].isnull()]
                name_unique = [i for i in nan_rows['NOME SINAIS'].unique()]
                str_list = ', '.join(name_unique)
                str_list += ' não encontrado(s), nome dos sinais diferentes do A1pro.'
                return {'error': str_list}
            else:
                # Percorre dataframe de sinais e verifica se a quantidade de caracteres esta de acordo
                for index, row in df_sinais.iterrows():
                    for item in row.index.values:
                        if item != 'NOME SINAIS':
                            if item in define_dict_cod:
                                if not len(row['CODIGO SINAIS']) == define_dict_cod['CODIGO SINAIS']:
                                    list_item += [
                                        'CODIGO SINAIS->' + row[item] + ' - tamanho do código deve ser de ' + str(
                                            define_dict_cod[item]) + ' caracteres']
                                else:
                                    list_material_not_exists = TbMaterial.objects.filter(
                                        material_code__istartswith=row[item])
                                    if not list_material_not_exists:
                                        list_item += ['CODIGO SINAIS->' + row[
                                            item] + ' - Código não encontrados no banco de materiais']

                # Caso encontre erros retorna as respectivas linhas
                if list_item:
                    str_list = ', \n'.join(list_item)
                    return {'error': str_list}
                else:
                    # Atualiza o status do celery
                    if not debug:
                        progress.set_progress(2.5, 5, 'Salvando dados...')
                        sleep(300 / 1000)

                    # Cadastra dados no banco através da função abaixo
                    for index, row in df_sinais.iterrows():
                        salva_codigos_sinais_a1mat(1, os_num, row['id_sinal'], row['CODIGO SINAIS'])
                    success_item += ['Sinais cadastrados com sucesso!']

        if not df_acessorios.empty:
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(3, 5, 'Percorendo acessórios...')
                sleep(500 / 1000)

            # Remove todas as linhas que contêm pelo menos um valor NaN
            df_acessorios = df_acessorios.dropna()

            # Busca o Id do acessorio conforme a string na coluna NOME ACESSORIOS
            df_acessorios['id_acessorio'] = [TbAcessoriosOs.objects.get(tb_acess_os_id_acess__tb_acess_nome=i,
                                                                        tb_acess_os_id_os_p=os_num).tb_acess_os_id_acess.pk
                                             if TbAcessoriosOs.objects.filter(tb_acess_os_id_acess__tb_acess_nome=i,
                                                                              tb_acess_os_id_os_p=os_num)
                                             else np.nan for i in df_acessorios[' NOME ACESSORIOS'].tolist()]

            # Verifica se contém valores nulos no dataframe
            if df_acessorios['id_acessorio'].isnull().any():
                nan_rows = df_acessorios[df_acessorios['id_acessorio'].isnull()]
                name_unique = [i for i in nan_rows[' NOME ACESSORIOS'].unique()]
                str_list = ', '.join(name_unique)
                str_list += ' não encontrado(s), nome dos acessorio diferentes do A1pro.'
                return {'error': str_list}
            else:
                # Percorre dataframe de acessórios e verifica se a quantidade de caracteres esta de acordo
                for index, row in df_acessorios.iterrows():
                    for item in row.index.values:
                        if item != ' NOME ACESSORIOS':
                            if item in define_dict_cod:
                                if not len(row['CÓDIGO ACESSORIOS']) == define_dict_cod['CÓDIGO ACESSORIOS']:
                                    list_item += [row[item] + ' - tamanho do código deve ser de ' + str(
                                        define_dict_cod[item]) + ' caracteres']
                                else:
                                    list_material_not_exists = TbMaterial.objects.filter(
                                        material_code__istartswith=row[item])
                                    if not list_material_not_exists:
                                        list_item += ['CÓDIGO ACESSORIOS->' + row[
                                            item] + ' - Código não encontrados no banco de materiais']

                # Caso encontre erros retorna as respectivas linhas
                if list_item:
                    str_list = ', \n'.join(list_item)
                    return {'error': str_list}
                else:
                    # Atualiza o status do celery
                    if not debug:
                        progress.set_progress(3.5, 5, 'Salvando dados...')
                        sleep(300 / 1000)

                    # Cadastra dados no banco através da função abaixo
                    for index, row in df_acessorios.iterrows():
                        salva_codigos_acessorio_a1mat(1, os_num, row['id_acessorio'], row['CODIGO ACESSORIOS '])
                    success_item += ['Acessórios cadastrados com sucesso!']

        if not df_terra_neutro.empty:
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(4, 5, 'Percorendo Terra e Neutro...')
                sleep(500 / 1000)

            # Remove todas as linhas que contêm pelo menos um valor NaN
            df_terra_neutro = df_terra_neutro.dropna()

            # Percorre dataframe de Terra e Neutro e verifica se a quantidade de caracteres esta de acordo
            for index, row in df_terra_neutro.iterrows():
                for item in row.index.values:
                    if item in define_dict_cod:
                        if not len(row[item]) == define_dict_cod[item]:
                            list_item += [row[item] + ' - tamanho do código deve ser de ' + str(
                                define_dict_cod[item]) + ' caracteres']
                        else:
                            list_material_not_exists = TbMaterial.objects.filter(material_code__istartswith=row[item])
                            if not list_material_not_exists:
                                list_item += [
                                    'Terra/Neutro->' + row[item] + ' - Código não encontrados no banco de materiais']

            # Caso encontre erros retorna as respectivas linhas
            if list_item:
                str_list = ', \n'.join(list_item)
                return {'error': str_list}
            else:
                # Atualiza o status do celery
                if not debug:
                    progress.set_progress(4.5, 5, 'Salvando dados...')
                    sleep(300 / 1000)

                # Cadastra dados no banco através da função abaixo
                for index, row in df_terra_neutro.iterrows():
                    salva_codigos_terra_neutro_a1mat(1, os_num, row['CODIGO TERRA'], row['CODIGO NEUTRO'])
                success_item += ['Terra e Neutro cadastrados com sucesso!']

        str_list = ', \n'.join(success_item)
        return {'success': str_list}
    except Exception as e:
        return {'error': f"Falha no cadastro de códigos dos materiais. Erro: {str(e)}"}


def create_update_config_cc_mt(datas_config_cc):
    """
    Cria ou atualiza a configuração do calculo de cabos mt de acordo com a função
    @param datas_config_cc: Dados da configuração feita no front
    @type datas_config_cc: dict
    @return: Mensagem de status
    @rtype: str
    """
    ObjFunc = TbFuncaoOs.objects.get(pk=datas_config_cc['func'])
    search_config_cc_mt = TbConfigCalcCabosMt.objects.filter(tb_config_cc_mt_id_func=ObjFunc)
    if search_config_cc_mt:
        ObjConfigCcMt = search_config_cc_mt[first_element_queryset]
        ObjConfigCcMt.tb_config_cc_mt_id_maneira_intall = datas_config_cc['id_maneira_install']
        ObjConfigCcMt.tb_config_cc_mt_id_class_tensao = datas_config_cc['id_class_tensao']
        ObjConfigCcMt.tb_config_cc_mt_id_cabo = datas_config_cc['id_cabo']
        ObjConfigCcMt.tb_config_cc_mt_id_blindagem = datas_config_cc['id_blind']
        ObjConfigCcMt.tb_config_cc_mt_tipo_cabo = datas_config_cc['tipo_cabo']
        ObjConfigCcMt.tb_config_cc_mt_id_temperatura = datas_config_cc['id_temperatura']
        ObjConfigCcMt.tb_config_cc_mt_material = datas_config_cc['material']
        ObjConfigCcMt.tb_config_cc_queda_tensao_max = datas_config_cc['queda_tensao_max']
        ObjConfigCcMt.tb_config_cc_queda_tensao_max_partida = datas_config_cc['queda_tensao_max_partida']
        ObjConfigCcMt.tb_config_cc_mt_fator_agrupamento = datas_config_cc['f_agrup']
        ObjConfigCcMt.tb_config_cc_mt_icc = datas_config_cc['icc']
        ObjConfigCcMt.tb_config_cc_mt_tempo_icc = datas_config_cc['tempo_icc']
        ObjConfigCcMt.tb_config_cc_mt_id_sec_min = datas_config_cc['sec_min']
        ObjConfigCcMt.tb_config_cc_mt_id_sec_max = datas_config_cc['sec_max']
        ObjConfigCcMt.tb_config_cc_mt_fator_profund = datas_config_cc['f_profund']
        ObjConfigCcMt.tb_config_cc_mt_fator_resist = datas_config_cc['f_resist_termica']
        ObjConfigCcMt.tb_config_cc_mt_check_blind = datas_config_cc['check_blind']
        ObjConfigCcMt.tb_config_cc_mt_icc_terra = datas_config_cc['icc_terra']
        ObjConfigCcMt.tb_config_cc_mt_tempo_icc_terra = datas_config_cc['tempo_icc_terra']
        action = 'atualizada'
    else:
        ObjConfigCcMt = TbConfigCalcCabosMt(tb_config_cc_mt_id_func=ObjFunc,
                                            tb_config_cc_mt_id_maneira_intall=datas_config_cc['id_maneira_install'],
                                            tb_config_cc_mt_id_class_tensao=datas_config_cc['id_class_tensao'],
                                            tb_config_cc_mt_id_cabo=datas_config_cc['id_cabo'],
                                            tb_config_cc_mt_id_blindagem=datas_config_cc['id_blind'],
                                            tb_config_cc_mt_tipo_cabo=datas_config_cc['tipo_cabo'],
                                            tb_config_cc_mt_id_temperatura=datas_config_cc['id_temperatura'],
                                            tb_config_cc_mt_material=datas_config_cc['material'],
                                            tb_config_cc_queda_tensao_max=datas_config_cc['queda_tensao_max'],
                                            tb_config_cc_queda_tensao_max_partida=datas_config_cc[
                                                'queda_tensao_max_partida'],
                                            tb_config_cc_mt_fator_agrupamento=datas_config_cc['f_agrup'],
                                            tb_config_cc_mt_numero_condutores=datas_config_cc['num_cond'],
                                            tb_config_cc_mt_icc=datas_config_cc['icc'],
                                            tb_config_cc_mt_tempo_icc=datas_config_cc['tempo_icc'],
                                            tb_config_cc_mt_id_sec_min=datas_config_cc['sec_min'],
                                            tb_config_cc_mt_id_sec_max=datas_config_cc['sec_max'],
                                            tb_config_cc_mt_fator_profund=datas_config_cc['f_profund'],
                                            tb_config_cc_mt_fator_resist=datas_config_cc['f_resist_termica'],
                                            tb_config_cc_mt_check_blind=datas_config_cc['check_blind'],
                                            tb_config_cc_mt_icc_terra=datas_config_cc['icc_terra'],
                                            tb_config_cc_mt_tempo_icc_terra=datas_config_cc['tempo_icc_terra'])
        action = 'criada'
    ObjConfigCcMt.save()
    if datas_config_cc['all_funcs']:
        all_funcs_os_mt = TbFuncaoOs.objects.filter(tb_fos_id_os=ObjFunc.tb_fos_id_os,
                                                    tb_fos_id_fg__tb_fg_tensao__gt=1000)
        for ObjFuncOsMT in all_funcs_os_mt:
            if ObjFuncOsMT.pk != ObjFunc.pk:
                searchObjCCMt = TbConfigCalcCabosMt.objects.filter(tb_config_cc_mt_id_func=ObjFuncOsMT)
                if searchObjCCMt:
                    ObjCCMt = searchObjCCMt[first_element_queryset]
                    ObjCCMt.delete()

        for ObjFuncOsMT in all_funcs_os_mt:
            if ObjFuncOsMT.pk != ObjFunc.pk:
                NewObjCCMt = ObjConfigCcMt
                NewObjCCMt.pk = None
                NewObjCCMt.tb_config_cc_mt_id_func = ObjFuncOsMT
                NewObjCCMt.save()
        return f'Configuração aplicada em todas as funções MT!'
    return f'Configuração de calculo de cabos para MT {action} com sucesso!!'


@shared_task(bind=True, name='weba1.eletrica.exporta_lista_funcoes')
def exporta_lista_funcoes(self, debug=False):
    """
    Função para exportar lista de funções do banco para um arquivo Excel.

    @param file: arquivo Excel aberto que será preenchido
    @return: arquivo Excel preenchido
    """
    file = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                       app_name,
                       arq_import_funcao)
    if not debug:
        progress = ProgressRecorder(exporta_lista_funcoes)
        progress.set_progress(1, 2, 'Coletando informações')
    funcoes_df = copy.deepcopy(map_to_fill_functions)
    for e in TbFuncaoGeral.objects.all():
        funcoes_df['desc'].append(e.tb_fg_desc)
        funcoes_df['nome'].append(e.tb_fg_nome)
        funcoes_df['tipo'].append(e.tb_fg_tipo)
        funcoes_df['tensao'].append(e.tb_fg_tensao)
        funcoes_df['tpc'].append(e.tb_fg_id_tc.tb_tc_f_nome)
    path_to_save = create_path()
    return fill_file_funcao(funcoes_df, file, path_to_save)


def fill_file_funcao(list_functions: dict, path_file, path_to_save):
    pythoncom.CoInitialize()
    app = xw.App(visible=True, add_book=True)
    dir_file = ospath.join(path_to_save, 'export_func.xlsx')
    shutil.copy(path_file, dir_file)
    df = pd.DataFrame(list_functions)
    workbook = xw.books.open(dir_file)

    sheet = workbook.sheets[0]
    sheet['B7'].options(index=False, header=False).value = df
    workbook.save(dir_file)
    workbook.close()
    app.quit()
    return dir_file


@shared_task(bind=True, name='weba1.eletrica.importa_lista_funcoes')
def importa_lista_funcoes(self, file, debug=False):
    """
    Função para importar lista de funções de um arquivo Excel para o banco de dados.

    @param file: arquivo recebido pelo input
    """

    if not debug:
        progress = ProgressRecorder(importa_lista_funcoes)
        progress.set_progress(1, 2, 'Coletando informações')
    df = pd.read_excel(file, sheet_name='Planilha1', usecols='B:F', header=5).replace({pd.np.nan: None})
    if not debug:
        progress.set_progress(2, 2, 'Preenchendo arquivo')
    df['TIPO CABO FUNÇÃO'] = [TbTipoCaboFuncao.objects.get(tb_tc_f_nome=row) if TbTipoCaboFuncao.objects.filter(
        tb_tc_f_nome=row) else TbTipoCaboFuncao.objects.get(tb_tc_f_nome='ALIMENTAÇÃO MOTORES') for row in
                              df['TIPO CABO FUNÇÃO']]
    for index, valor in df.iterrows():
        search = TbFuncaoGeral.objects.filter(tb_fg_nome=valor['NOME'])
        ObjTpcFunc = valor['TIPO CABO FUNÇÃO']
        if search.exists():
            obj_func = search[0]
            obj_func.tb_fg_desc = valor['DESCRIÇÃO']
            obj_func.tb_fg_tipo = valor['TIPO']
            obj_func.tb_fg_tensao = valor['TENSÃO']
            obj_func.tb_fg_id_tc = ObjTpcFunc
            obj_func.save()
        else:
            if valor['NOME']:
                obj_func = TbFuncaoGeral(tb_fg_desc=valor['DESCRIÇÃO'], tb_fg_nome=valor['NOME'],
                                         tb_fg_tipo=valor['TIPO'], tb_fg_tensao=valor['TENSÃO'], tb_fg_id_tc=ObjTpcFunc)
                obj_func.save()


def get_datas_for_export_lc(ObjArea, ObjOs):
    """
    Pega os dados e organiza para mandar pro excel de exportação
    Parameters
    ----------
    ObjArea: Objeto da Area selecionada no front
    ObjOs: Objeto da OS selecionada no front

    Returns
    -------
    dicionario organizado com os dados para exportação
    """
    TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                  TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    queryset_ligs = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                             tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)
    rev_lista_cabos = select_last_rev_lista_cabos(ObjOs, ObjArea)
    all_alis_in_area = {ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_nome: {} for ObjLig in queryset_ligs}

    for ObjLig in queryset_ligs:
        tipo_cabo_func = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_nome
        all_alis_in_area[tipo_cabo_func][ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag] = []
    for ObjLig in queryset_ligs:
        potencia = str(ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_potencia_kw).replace(".",
                                                                                   ",") if ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_potencia_kw else '-'
        tensao = str(round(ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tensao, 0)).replace(".",
                                                                                      ",") if ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tensao else '-'
        origem = ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag
        cub_gav_orig = return_cub_gav_in_lig(ObjLig)
        dest = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        cub_gav_dest = return_cub_gav_in_lig(ObjLig, True)
        tipo_cabo_func = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_nome
        search_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=ObjLig,
                                                   tb_lista_cabos_id_lig__tb_lig_gera_cabos=True)
        desc_func = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_desc if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_desc else '-'
        obs_eqp = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_obs if ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_obs else '-'

        # borne_orig = ObjLig
        # regua_orig = ObjLig
        # borne_dest = ObjLig
        # regua_dest = ObjLig

        dict_regua_borne = aux_generate_dict_regua_borne(ObjLig)

        notas = desc_func if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo != 'ALIMENTACAO' else obs_eqp
        if search_cabos:
            ObjLc = search_cabos[first_element_queryset]

            for ObjLcTags in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=ObjLc):

                tag_cabo = replace_all_special_caracteres_for_underscor(ObjLcTags.tb_lc_tags_tag_cabo)
                obj_rotas = TbRota.objects.filter(tb_rota_id_lig=ObjLig, tb_rota_circuito=tag_cabo)
                if obj_rotas.exists():
                    obj_rotas = obj_rotas.first()
                    rota = obj_rotas.tb_rota_rota
                else:
                    rota = '-'
                tag_circuito_alt = replace_all_special_caracteres_for_underscor(ObjLcTags.tb_lc_tags_tag_cabo)
                dict_append = {}
                dict_append[key_id_ligacao_lc] = ObjLig.pk
                dict_append[key_id_equip_orig_lc] = ObjLig.tb_lig_id_orig_eq_ele.pk
                dict_append[key_id_equip_dest_lc] = ObjLig.tb_lig_id_dest_eq_ele.pk
                dict_append[key_circuito_export_lc] = ObjLcTags.tb_lc_tags_tag_cabo
                dict_append[key_circuito_alt_export_lc] = tag_circuito_alt
                dict_append[key_potencia_export_lc] = potencia
                dict_append[key_tensao_export_lc] = tensao
                dict_append[key_bobina_export_lc] = return_bobiba_in_cabo(ObjArea, ObjLcTags.tb_lc_tags_tag_cabo)
                dict_append[key_tipo_export_lc] = ObjLcTags.tb_lc_tags_isol
                dict_append[key_class_isol_export_lc] = format_classe_isolacao_padrao_eletrica(
                    str(ObjLcTags.tb_lc_tags_class_isol)) if ObjLcTags.tb_lc_tags_nivel_tensao != 'MT' else ObjLcTags.tb_lc_tags_class_isol
                dict_append[
                    key_formacao_export_lc] = ObjLcTags.tb_lc_tags_form_cabo  # discover_formacao_cabo_exists(ObjLc.tb_lista_cabos_method_calc, ObjLig, pdms=True)
                dict_append[key_sec_export_lc] = format_secao_padrao_eletrica(ObjLcTags.tb_lc_tags_sec_calc)
                dict_append[key_veia_export_lc] = return_veia_in_cabo(ObjArea, ObjLcTags.tb_lc_tags_tag_cabo)
                dict_append[key_origem_export_lc] = origem
                dict_append[key_gav_origem_export_lc] = cub_gav_orig
                dict_append[key_destino_export_lc] = dest
                dict_append[key_gav_dest_export_lc] = cub_gav_dest
                dict_append[key_dist_export_lc] = get_distance_for_use_parameter(ObjLig)
                dict_append[key_percurso_export_lc] = rota
                dict_append[key_notas_export_lc] = notas
                dict_append[key_rev_export_lc] = rev_lista_cabos
                dict_append[key_rev_consol_export_lc] = rev_lista_cabos

                # !!!!
                try:
                    info_orig, info_dest = aux_choice_regua_borne(dict_regua_borne, ObjLcTags)
                    dict_append[key_veia_export_lc] = info_orig['COR']
                    dict_append[key_regua_orig] = info_orig[key_regua_orig]
                    dict_append[key_regua_dest] = info_dest[key_regua_dest]
                    dict_append[key_borne_orig] = info_orig['LISTA_BORNES']
                    dict_append[key_borne_dest] = info_dest['LISTA_BORNES']

                except Exception as e:
                    dict_append[key_regua_orig] = '-'
                    dict_append[key_regua_dest] = '-'
                    dict_append[key_borne_orig] = '-'
                    dict_append[key_borne_dest] = '-'
                    print(e)

                # dict_append[key_regua_orig] = '-'
                # dict_append[key_regua_dest] = '-'
                # dict_append[key_borne_orig] = '-'
                # dict_append[key_borne_dest] = '-'

                all_alis_in_area[tipo_cabo_func][ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag].append(dict_append)
        else:
            dict_append = {}
            dict_append[key_id_equip_orig_lc] = ObjLig.tb_lig_id_orig_eq_ele.pk
            dict_append[key_id_equip_dest_lc] = ObjLig.tb_lig_id_dest_eq_ele.pk
            dict_append[key_id_ligacao_lc] = ObjLig.pk
            dict_append[key_tensao_export_lc] = tensao
            dict_append[key_potencia_export_lc] = potencia
            dict_append[key_origem_export_lc] = origem
            dict_append[key_gav_origem_export_lc] = cub_gav_orig
            dict_append[key_destino_export_lc] = dest
            dict_append[key_gav_dest_export_lc] = cub_gav_dest
            dict_append[key_notas_export_lc] = notas
            dict_append[key_borne_orig] = '-'
            dict_append[key_borne_dest] = '-'
            dict_append[key_regua_orig] = '-'
            dict_append[key_regua_dest] = '-'

            for key in keys_not_use_in_cabo_not_generate:
                dict_append[key] = '-'
            all_alis_in_area[tipo_cabo_func][ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag].append(dict_append)

    return all_alis_in_area


def format_secao_padrao_eletrica(sec: str):
    """
    Função para formatar a seção do cabo no padrão Elétrica
    :param sec: str() -> valor da seção
    :return:  str() -> valor formatado
    """
    sec = str(sec)
    result = sec
    sec = sec.replace(',', '.')
    if is_float(sec):
        sec_numb = float(sec)
        # 2.5 é a ultima seção de cabo com casa decimal que tem alguma importância
        if sec_numb > 2.5:
            result = str(int(sec_numb))
        else:
            result = str(sec_numb)
    return result.replace('.', ',')


def is_float(string):
    try:
        float(string)
        return True
    except ValueError:

        return False


def format_classe_isolacao_padrao_eletrica(class_isol: str):
    """
    Função para formatar a classe de isolação dos cabos que foi gerada anteriomente sem um padrão e agora
    precisa padronizar
    :param class_isol: str() ->string da classe de isolação Ex. 0.6/1.0 kV
    :return: str() -> retorna string padronizada
    """
    string_result = f'{class_isol.replace("/1 ", "/1 ").replace(" KV", "").replace(" kV", "").replace(".", ",").replace("1,0", "1").replace("1.0", "1")} kV'
    return string_result


def replace_all_special_caracteres_for_underscor(tag: str):
    """
    Função para substituir todos os especiais caracteres por _, recebe uma tag de um equipamento ou cabo e transforma
    para se padronizar e se conseguir fazer o track das revisões
    :param tag: str() -> TAG do cabo ou equipamento
    :return: str() -> string com os caracteres especiais substituidos.
    """
    return '_'.join(re.split(r'[^\w]+', tag))


def return_bobiba_in_cabo(ObjArea, tag_cabo_gerado):
    # ESTÁ ERRADA ESSA FUNÇÃO.
    plan_cortes_cabo = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_desc=tag_cabo_gerado,
                                                          tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=ObjArea)
    if plan_cortes_cabo.exists():
        plan_cortes_cabo = plan_cortes_cabo[first_element_queryset]
        bobina_plan_cortes = plan_cortes_cabo.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name
        return bobina_plan_cortes
    return '-'


def return_cub_gav_in_lig(ObjLig, orig=False):
    """
    Retorna o nome do cubiculo/gaveta da ligação
    Parameters
    ----------
    ObjLig: Ligação que quer o cubiculo e a gaveta
    orig: Bool para saber se vai pegar a gaveta da origem ou do destino

    Returns
    -------
    string "cubiculo/gaveta"
    """
    field = 'tb_lig_id_orig_gav_id' if orig else 'tb_lig_id_dest_gav_id'
    ObjGav = TbGav.objects.get(pk=ObjLig.__dict__[field]) if ObjLig.__dict__[field] else None
    return f'{ObjGav.tb_gav_id_cub.tb_cub_nome}/{ObjGav.tb_gav_nome}' if ObjGav else '-'


def discover_formacao_cabo_exists(method_calc, ObjLig, pdms=False):
    """
    Pega a formacao do cabo existente
    Parameters
    ----------
    method_calc: Metodo que foi utilizado para fazer o calculo
    ObjLig: Objeto da ligação que quer descobrir a formação

    Returns
    -------
    formação que foi descoberta
    """
    if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao:
        if method_calc == 'CALCCABOS':
            formacao = cc_md.TbSistemaLigacao.objects.get(pk=TbConfigCalcCabosBt.objects.get(
                tb_c_cc_bt_id_func_os=ObjLig.tb_lig_id_fos).tb_c_cc_bt_id_sistema).tb_sis_lig_tipo if ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao < 1000 else '3F'
        else:
            formacao = TbFormacaoCabo.objects.get(tb_formacao_id_fos=ObjLig.tb_lig_id_fos).tb_formacao_n_or_t

        if pdms:
            formacao = formacao_padrao_lst_cabos_pdms(formacao)
    elif ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_sinal:
        formacao = TbSetupSinais.objects.get(
            tb_setup_sin_id_sinais_os=ObjLig.tb_lig_id_sos).tb_setup_sin_id_form.tb_form_desc
    else:
        formacao = TbSetupAcessorios.objects.get(
            tb_setup_acess_id_acess_os=ObjLig.tb_lig_id_acess_os).tb_setup_acess_id_form.tb_form_desc
    return formacao


def formacao_padrao_lst_cabos_pdms(formacao):
    formacao_splited = formacao.split(' + ')
    num_cabos = 0
    sh = False
    for fase in formacao_splited:
        if 'F' in fase:
            if fase[0] == 'F':
                num_cabos += 1
            else:
                num_cabos += int(fase[0])
        elif 'N' in fase or 'T' in fase:
            num_cabos += 1
        elif 'SH' in fase:
            sh = True

    str_return = f"1 x {num_cabos} + sh" if sh else f"1 x {num_cabos}"
    return str_return


@shared_task(bind=True, name='eletrica.utils.file_import_rotas')
def file_import_rotas(self, file, OS, Area, debug=False):
    """
    Percorre arquivo Microsoft Excel
    para cadastrar as rotas no banco
    """
    # Retorna mensagem e status de progresso via Celery
    if not debug:
        progress = ProgressRecorder(file_import_rotas)
        progress.set_progress(1, 4, 'Abrindo arquivo Microsoft Excel')
    sleep(2)

    # Abre o arquivo Excel com o xlrd
    workbook = xlrd.open_workbook(file)

    # Seleciona a primeira folha de trabalho
    worksheet = workbook.sheet_by_index(0)

    # Lê os valores de cada célula em uma lista de listas
    data = []

    # Percorre todas as linhas na folha de trabalho
    for row_num in range(worksheet.nrows):
        row_values = worksheet.row_values(row_num)
        data.append(row_values)

    # Cria um DataFrame a partir da lista de dados
    df = pd.DataFrame(data)

    # Lista que representa o cabeçalho do arquivo
    list_header_e3d = col_rotas_padrao_e3d.copy()
    list_header_a1pro = col_rotas_padrao_a1pro.copy()

    # Cria lista de tags existentes na OS e Area
    list_tag_os_area = [k.tb_eq_sub_area_tag
                        for j in TbSubArea.objects.filter(
            tb_sub_area_id_area__tb_area_id_os_p=TbOsProjeto.objects.filter(tb_os_p_num=int(OS))[0].tb_os_p_id,
            tb_sub_area_id_area__tb_area_nome=Area)
                        for k in TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area=j)]

    # Retorna mensagem e status de progresso via Celery
    if not debug:
        progress.set_progress(2, 4, 'Tratando dados e exceções...')
    sleep(2)

    # Usar a primeira linha como cabeçalho
    df = df.rename(columns=df.iloc[0])

    # Verifica se o cabeçalho do arquivo esta conforme o esperado
    if (not df.columns.tolist() == list_header_e3d) and (not df.columns.tolist() == list_header_a1pro):
        return {'error': 'Não foi possível abrir o arquivo, pois o cabeçalho esta diferente do padrão!'}

    if df.columns.tolist() == list_header_e3d:
        cabecalho_reduzido = [key_rota_id, key_rota_nome, key_rota_comp_total, key_rota_comprimeito_eletroduto,
                              key_rota_rota]
        df = df.iloc[1:, :][cabecalho_reduzido]
        df.rename(columns={key_rota_id: 'ID', key_rota_nome: 'Nome', key_rota_comp_total: 'Comprimento',
                           key_rota_comprimeito_eletroduto: 'ComprimeitoEletroduto'}, inplace=True)
    elif df.columns.tolist() == list_header_a1pro:
        cabecalho_reduzido = [key_rota_id, key_rota_nome_cabo, key_rota_comp_total,
                              key_rota_comprimeito_eletroduto_a1pro, key_rota_rota]
        df = df.iloc[1:, :][cabecalho_reduzido]
        df.rename(columns={key_rota_id: 'ID', key_rota_nome_cabo: 'Nome', key_rota_comp_total: 'Comprimento',
                           key_rota_comprimeito_eletroduto_a1pro: 'ComprimeitoEletroduto'}, inplace=True)

    # Pega as linhas apartir da segunda linha e seleciona as colunas necessárias

    # Renomeia a coluna de comprimento total
    df.rename(columns={key_rota_id: 'ID', key_rota_nome: 'Nome', key_rota_comp_total: 'Comprimento',
                       key_rota_comprimeito_eletroduto: 'ComprimeitoEletroduto'}, inplace=True)

    df['Nome'] = [replace_all_special_caracteres_for_underscor(i) for i in df['Nome']]
    # Verifica se o Dataframe possui conteúdo
    if df.empty:
        return {'error': 'Planilha vazia, preencha corretamente!'}

    # Separa a String por virgula e hiffen em forma de lista, para pegar as bandejas de forma única
    df['Bandejas'] = df['Rota'].apply(lambda x: (',').join(list(set([(i.split('-')[0]) for i in x.split(',')]))))

    # Adiciona coluna verificando se o ID da ligação é nulo
    df['ID_nan'] = [np.nan if i == '' else
                    np.nan if not TbLigacao.objects.filter(tb_lig_id=str(int(i))).exists() else
                    np.nan if not TbLigacao.objects.filter(tb_lig_id=str(int(i)))[0].tb_lig_id_orig_eq_ele.tb_eq_ele_tag
                                  in list_tag_os_area else i for i in df['ID']]

    # Verifica se contém algum valor nulo na coluna ID_nan, e retorna o erro
    if df['ID_nan'].isnull().any():
        nan_rows = df[df['ID_nan'].isnull()]
        name_unique = [str(i) for i in nan_rows['Nome'].unique()]
        str_list = ', \n'.join(name_unique)
        str_list += '\n Não encontrados, \n ID nulo ou não existente na OS/Area!'
        return {'error': str_list}

    # Define o tipo inteiro para as coluna ID e comprimento
    df['Comprimento'] = [convert_to_int(i) for i in df['Comprimento']]
    df['ID'] = [convert_to_int(i) for i in df['ID']]
    for i in df['ID']:
        if i == 0:
            return {'error': 'ID com valor zero!'}

    # Retorna mensagem e status de progresso via Celery
    if not debug:
        progress.set_progress(3, 4, 'Cadastrando dados no banco...')
    sleep(2)
    dict_maior_distancia_rotas_por_ligacao = dict()
    try:
        for index, row in df.iterrows():
            distancia_rota_circuito = convert_to_float(row['Comprimento'])
            if row['ID'] not in dict_maior_distancia_rotas_por_ligacao:
                dict_maior_distancia_rotas_por_ligacao[row['ID']] = distancia_rota_circuito
            else:
                if dict_maior_distancia_rotas_por_ligacao[row['ID']] < distancia_rota_circuito:
                    dict_maior_distancia_rotas_por_ligacao[row['ID']] = distancia_rota_circuito

            obj = TbRota.objects.filter(tb_rota_id_lig__tb_lig_id=row['ID'], tb_rota_circuito=row['Nome'])
            rota_invertida = ','.join(str(row['Rota']).split(',')[::-1])
            if obj.exists():
                obj = obj[0]
                obj.tb_rota_circuito = row['Nome']
                obj.tb_rota_rota = rota_invertida
                obj.tb_rota_bandeja = row['Bandejas']
                obj.tb_rota_comp_elet = row['ComprimeitoEletroduto']
                obj.tb_rota_dist_rota = row['Comprimento']
                obj.tb_rota_dist_manual_checked = False
                obj.save()
            else:
                obj = TbRota(tb_rota_id_lig=TbLigacao.objects.get(tb_lig_id=row['ID']),
                             tb_rota_rota=rota_invertida,
                             tb_rota_circuito=row['Nome'],
                             tb_rota_bandeja=row['Bandejas'],
                             tb_rota_comp_elet=row['ComprimeitoEletroduto'],
                             tb_rota_dist_rota=row['Comprimento'],
                             tb_rota_dist_manual_checked=False)
                obj.save()
        return {'success': 'Dados cadastrados com sucesso!'}
    except:
        return {'error': 'Erro ao cadastrar dados no banco!'}


def log_funcoes(id_person, id_func, data):
    """
    Registra os logs de funções
    param func: Função que foi feita a ação
    param acao: Ação que foi feita na função
    param id_person: id da pessoa que fez a ação na função
    """
    hora = datetime.now()
    timestamp = hora - timedelta(hours=3)
    ObjLogFunc = TbLogFuncoes(tb_log_func_id_func=id_func, tb_log_func_desc=data, tb_log_func_timestamp=timestamp,
                              tb_log_func_id_per=id_person)
    ObjLogFunc.save()


def update_or_create_funcao_geral(datas_func):
    """
    Cria ou atualiza a função geral
    Parameters
    ----------
    datas_func: Dados da Função que veio do front

    Returns
    -------
    Frase de retorno dizendo se a função foi atualizada ou criada
    """

    ObjTipoCaboFunc = TbTipoCaboFuncao.objects.get(pk=datas_func['tipo_cabo'])
    if datas_func['func_selected']:
        ObjFuncGeral = TbFuncaoGeral.objects.get(pk=datas_func['func_selected'])
        ObjFuncGeral.tb_fg_nome = datas_func['cod']
        ObjFuncGeral.tb_fg_desc = datas_func['desc']
        ObjFuncGeral.tb_fg_tipo = datas_func['tipo_func']
        ObjFuncGeral.tb_fg_tensao = float(datas_func['tensao'])
        ObjFuncGeral.tb_fg_id_tc = ObjTipoCaboFunc
        create_update = 'atualizada'
    else:
        ObjFuncGeral = TbFuncaoGeral(tb_fg_desc=datas_func['desc'], tb_fg_nome=datas_func['cod'],
                                     tb_fg_tipo=datas_func['tipo_func'], tb_fg_tensao=float(datas_func['tensao']),
                                     tb_fg_id_tc=ObjTipoCaboFunc)
        create_update = 'criada'
    ObjFuncGeral.save()
    return f'Função {ObjFuncGeral.tb_fg_nome} {create_update}'


@shared_task(bind=True, name='weba1.eletrica.export_lista_cabos_pdms')
def export_lista_cabos_pdms(self, osnum, area, debug=False):
    """
    Exporta a lista de cabos para um arquivo excel no padrão do PDMS
    Parameters
    ----------
    osnum: Os selecionada
    area: Area selecionada
    debug: Com True roda sem celery

    Returns
    -------
    Diretório do arquivo gerado
    """
    if not debug:
        progress = ProgressRecorder(export_lista_cabos_pdms)
        progress.set_progress(1, 3, 'Gerando os cabos para iniciar a exportação')
    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    if not debug:
        progress.set_progress(2, 3, 'Organizando os dados para preencher o arquivo')
    datas_for_excel = get_datas_for_export_lc_pdms(ObjArea, ObjOs, only_cabos=False)
    wb_export_lc_pdms = openpyxl.load_workbook(dir_template_export_lc_pdms)
    sheet = wb_export_lc_pdms['LCA']
    format_str_origem = openpyxl.styles.Font(name="Arial", sz=12, bold=True)
    format_str_content = openpyxl.styles.Font(name="Arial", sz=10, bold=False)
    align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
    align_cells_origem = openpyxl.styles.Alignment(horizontal="left", vertical="center")
    format_border = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='000000'),
                                           right=openpyxl.styles.Side(style='thin', color='000000'),
                                           top=openpyxl.styles.Side(style='thin', color='000000'),
                                           bottom=openpyxl.styles.Side(style='thin', color='000000'))
    bg_color_origem = openpyxl.styles.PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type='solid')
    bg_color_not_cabo = openpyxl.styles.PatternFill(start_color="FF9900", end_color="FF9900", fill_type='solid')
    line_insert_values = line_start_fill_excel_export_lc_pdms - 2
    if not debug:
        progress.set_progress(3, 3, 'Preenchendo o arquivo')
    for origem in datas_for_excel:
        # line_insert_values += 2
        # cell_origem = sheet.cell(column=column_index_from_string(map_index_cols_export_lc_pdms[key_circuito_export_lc_pdms][key_col_min_map_export_lc_pdms]),
        #                          row=line_insert_values)
        # cell_origem.value = f'ORIGEM:{origem}'
        # cell_origem.border = format_border
        # cell_origem.fill = bg_color_origem
        # cell_origem.font = format_str_origem
        # cell_origem.alignment = align_cells_origem
        # sheet.merge_cells(f'A{line_insert_values}:W{line_insert_values}')
        for func in datas_for_excel[origem]:
            line_insert_values += 2
            cell_func = sheet.cell(column=column_index_from_string(
                map_index_cols_export_lc_pdms[key_circuito_export_lc_pdms][key_col_min_map_export_lc_pdms]),
                row=line_insert_values)
            cell_func.value = f'ORIGEM-{func}:{origem}'
            cell_func.border = format_border
            cell_func.fill = bg_color_origem
            cell_func.font = format_str_origem
            cell_func.alignment = align_cells_origem
            sheet.merge_cells(f'A{line_insert_values}:W{line_insert_values}')
            create_header_mini_cols = {key_id_sinal_export_lc_pdms: 'ID-Sinal', key_id_motor_export_lc_pdms: 'ID-Motor',
                                       key_id_acess_export_lc_pdms: 'ID-Acess',
                                       key_tensao_func_export_lc_pdms: 'Tensão'}
            for col in create_header_mini_cols:
                new_col = sheet.cell(row=line_insert_values, column=column_index_from_string(
                    map_index_cols_export_lc_pdms[col][key_col_min_map_export_lc_pdms]))
                new_col.border = format_border
                new_col.font = format_str_content
                new_col.value = create_header_mini_cols[col]
            for dict_datas_cabo in datas_for_excel[origem][func]:
                line_insert_values += 1
                for col in dict_datas_cabo:
                    cell_content = sheet.cell(column=column_index_from_string(
                        map_index_cols_export_lc_pdms[col][key_col_min_map_export_lc_pdms]),
                                              row=line_insert_values)
                    cell_content.value = dict_datas_cabo[col]
                    cell_content.border = format_border
                    cell_content.font = format_str_content
                    cell_content.alignment = align_cells
                    if dict_datas_cabo[key_circuito_export_lc_pdms] == '-':
                        cell_content.fill = bg_color_not_cabo
                    sheet.merge_cells(
                        f'{map_index_cols_export_lc_pdms[col][key_col_min_map_export_lc_pdms]}{line_insert_values}:{map_index_cols_export_lc_pdms[col][key_col_max_map_export_lc_pdms]}{line_insert_values}')
    sheet.print_area = "A1:AA" + str(sheet.max_row)

    tmp_path = create_path()
    dir_file_export_lc_pdms = ospath.join(tmp_path, f'lc_pdms_{osnum}_{area}.xlsx')
    wb_export_lc_pdms.save(dir_file_export_lc_pdms)

    path_file_status_geracao = get_file_status_geracao(ObjOs, ObjArea)
    shutil.copy2(path_file_status_geracao, tmp_path)
    zip_path_ = zip_path(tmp_path)
    return zip_path_


def get_datas_for_export_lc_pdms(ObjArea, ObjOs, only_cabos=False):
    """
    Pega os dados e organiza para mandar pro excel de exportação no padrão de pdms
    Parameters
    ----------
    ObjArea: Objeto da Area selecionada no front
    ObjOs: Objeto da OS selecionada no front

    Returns
    -------
    dicionario organizado com os dados para exportação
    """
    TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                  TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    queryset_ligs = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                             tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)
    all_alis_in_area = {ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag: {} for ObjLig in queryset_ligs}
    for ObjLig in queryset_ligs:
        all_alis_in_area[ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag][
            ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_sigla] = []
    for ObjLig in queryset_ligs:
        origem = ObjLig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag.replace(' ', '_')
        destino = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag.replace(' ', '_')
        search_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=ObjLig)
        id_lig = ObjLig.pk
        tipo_func = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_sigla
        if search_cabos:
            ObjLc = search_cabos[first_element_queryset]
            for ObjLcTags in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=ObjLc):
                tag_cabo = replace_all_special_caracteres_for_underscor(ObjLcTags.tb_lc_tags_tag_cabo)
                obj_rotas = TbRota.objects.filter(tb_rota_id_lig=ObjLig, tb_rota_circuito=tag_cabo)
                if obj_rotas.exists():
                    obj_rotas = obj_rotas.first()
                    dist_rota = obj_rotas.tb_rota_rota
                else:
                    dist_rota = '-'
                dict_append = {}
                dict_append[key_circuito_export_lc_pdms] = ObjLcTags.tb_lc_tags_tag_cabo.replace(' ', '_')
                dict_append[key_tipo_export_lc_pdms] = ObjLcTags.tb_lc_tags_isol
                dict_append[key_class_isol_export_lc_pdms] = format_classe_isolacao_padrao_eletrica(
                    ObjLcTags.tb_lc_tags_class_isol)
                dict_append[
                    key_formacao_export_lc_pdms] = ObjLcTags.tb_lc_tags_form_cabo  # discover_formacao_cabo_exists(ObjLc.tb_lista_cabos_method_calc, ObjLig, pdms=True)
                dict_append[key_sec_export_lc_pdms] = format_secao_padrao_eletrica(ObjLcTags.tb_lc_tags_sec_calc)
                dict_append[key_origem_export_lc_pdms] = origem
                dict_append[key_destino_export_lc_pdms] = destino
                dict_append[key_dist_export_lc_pdms] = get_distance_for_use_parameter(ObjLig)
                dict_append[key_percurso_export_lc_pdms] = dist_rota
                dict_append[key_notas_export_lc_pdms] = '-'
                dict_append[key_rev_export_lc_pdms] = 0
                dict_append[key_id_sinal_export_lc_pdms] = '-'
                dict_append[key_id_motor_export_lc_pdms] = id_lig
                dict_append[key_id_acess_export_lc_pdms] = '-'
                dict_append[key_tensao_func_export_lc_pdms] = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao
                all_alis_in_area[origem][tipo_func].append(dict_append)
        else:
            if not only_cabos:
                dict_append = {}
                dict_append[key_origem_export_lc_pdms] = origem
                dict_append[key_destino_export_lc_pdms] = destino
                dict_append[key_id_motor_export_lc_pdms] = id_lig
                dict_append[key_tensao_func_export_lc_pdms] = ObjLig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tensao
                for key in keys_not_use_in_cabo_not_generate_pdms:
                    dict_append[key] = '-'
                all_alis_in_area[origem][tipo_func].append(dict_append)
    return all_alis_in_area


def register_new_item_tip_force_control(dict_request):
    try:
        if dict_request['id_tabela'] == 'tipo_carga_area':
            obj = TbTipicosForcaArea.objects.filter(tb_area_tip_identify=dict_request['caracter'])
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_area_tip_identify = dict_request['caracter']
                    obj.tb_area_tip_desc = dict_request['desc']
                    obj.tb_area_tip_motora = dict_request['carga_motora']
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaArea(tb_area_tip_identify=dict_request['caracter'],
                                         tb_area_tip_desc=dict_request['desc'],
                                         tb_area_tip_motora=dict_request['carga_motora'])
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        elif dict_request['id_tabela'] == 'tipo_componente':
            obj = TbTipicosForcaAcessorios.objects.filter(tb_acess_tip_identify=dict_request['caracter'])
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_acess_tip_identify = dict_request['caracter']
                    obj.tb_acess_tip_desc = dict_request['desc']
                    obj.tb_acess_tip_motora = dict_request['carga_motora']
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaAcessorios(tb_acess_tip_identify=dict_request['caracter'],
                                               tb_acess_tip_desc=dict_request['desc'],
                                               tb_acess_tip_motora=dict_request['carga_motora'])
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        elif dict_request['id_tabela'] == 'forma_alim':
            obj_acess = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['aux'])
            obj = TbTipicosForcaAlim.objects.filter(tb_alim_tip_identify=dict_request['caracter'],
                                                    tb_alim_tip_dependency=obj_acess.pk)
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_alim_tip_identify = dict_request['caracter']
                    obj.tb_alim_tip_desc = dict_request['desc']
                    obj.tb_alim_tip_dependency = obj_acess
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaAlim(tb_alim_tip_identify=dict_request['caracter'],
                                         tb_alim_tip_desc=dict_request['desc'],
                                         tb_alim_tip_dependency=obj_acess)
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}
        elif dict_request['id_tabela'] == 'diametro_eletroduto':
            obj = TbTipicosForcaDiameterEletroduct.objects.filter(tb_diameter_tip_identify=dict_request['caracter'])
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_diameter_tip_identify = dict_request['caracter']
                    obj.tb_diameter_tip_desc = dict_request['desc']
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaDiameterEletroduct(tb_diameter_tip_identify=dict_request['caracter'],
                                                       tb_diameter_tip_desc=dict_request['desc'])
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        elif dict_request['id_tabela'] == 'material_acess':
            obj_acess = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['aux'])
            obj = TbTipicosForcaMateriatAcessorio.objects.filter(tb_mat_acess_tip_identify=dict_request['caracter'],
                                                                 tb_mat_acess_tip_dependency=obj_acess.pk)
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_mat_acess_tip_identify = dict_request['caracter']
                    obj.tb_mat_acess_tip_desc = dict_request['desc']
                    obj.tb_mat_acess_tip_dependency = obj_acess
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaMateriatAcessorio(tb_mat_acess_tip_identify=dict_request['caracter'],
                                                      tb_mat_acess_tip_desc=dict_request['desc'],
                                                      tb_mat_acess_tip_dependency=obj_acess)
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        elif dict_request['id_tabela'] == 'diam_furo_caixa':
            obj = TbTipicosForcaDiametroFuroCaixa.objects.filter(
                tb_dia_furo_caixa_tip_identify=dict_request['caracter'],
                tb_dia_furo_caixa_tip_rosca=dict_request['aux'])
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_dia_furo_caixa_tip_identify = dict_request['caracter']
                    obj.tb_dia_furo_caixa_tip_desc = dict_request['desc']
                    obj.tb_dia_furo_caixa_tip_rosca = dict_request['aux']
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaDiametroFuroCaixa(tb_dia_furo_caixa_tip_identify=dict_request['caracter'],
                                                      tb_dia_furo_caixa_tip_desc=dict_request['desc'],
                                                      tb_dia_furo_caixa_tip_rosca=dict_request['aux'])
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}
        elif dict_request['id_tabela'] == 'tipo_rosca_ligacao_motor':
            obj_acess = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['aux']).pk
            obj = TbTipicosForcaRoscaEletroduto.objects.filter(tb_rosca_elet_tip_identify=dict_request['caracter'],
                                                               tb_rosca_elet_tip_dependency=obj_acess)
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_rosca_elet_tip_indentify = dict_request['caracter']
                    obj.tb_rosca_elet_tip_desc = dict_request['desc']
                    obj.tb_rosca_elet_tip_dependency = obj_acess
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaRoscaEletroduto(tb_rosca_elet_tip_identify=dict_request['caracter'],
                                                    tb_rosca_elet_tip_desc=dict_request['desc'],
                                                    tb_rosca_elet_tip_dependency=obj_acess)
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        elif dict_request['id_tabela'] == 'componente_ligacao_equip':

            obj_acess = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['aux']).pk
            obj = TbTipicosForcaMaterialEquip.objects.filter(tb_mat_equip_tip_identify=dict_request['caracter'],
                                                             tb_mat_equip_tip_dependency=obj_acess)
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_rosca_elet_tip_indentify = dict_request['caracter']
                    obj.tb_rosca_elet_tip_desc = dict_request['desc']
                    obj.tb_mat_equip_tip_dependency = obj_acess
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaMaterialEquip(tb_mat_equip_tip_identify=dict_request['caracter'],
                                                  tb_mat_equip_tip_desc=dict_request['desc'],
                                                  tb_mat_equip_tip_dependency=obj_acess)
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

        else:
            obj_acess = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['aux']).pk
            obj = TbTipicosForcaTipoRosca.objects.filter(tb_tipo_rosca_tip_motora=obj_acess,
                                                         tb_tipo_rosca_tip_identify=dict_request['caracter'])
            if obj.exists():
                if dict_request['acao'] == 'add':
                    obj = obj[0]
                    obj.tb_tipo_rosca_tip_identify = dict_request['caracter']
                    obj.tb_tipo_rosca_tip_desc = dict_request['desc']
                    obj.tb_tipo_rosca_tip_motora = dict_request['carga_motora']
                    obj.save()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - alterado com sucesso!"}
                else:
                    obj[0].delete()
                    return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - removido com sucesso!"}
            else:
                obj = TbTipicosForcaTipoRosca(tb_tipo_rosca_tip_identify=dict_request['caracter'],
                                              tb_tipo_rosca_tip_desc=dict_request['desc'],
                                              tb_tipo_rosca_tip_motora=obj_acess)
                obj.save()
                return {'success': f"({dict_request['caracter']} - {dict_request['desc']}) - adicionado com sucesso!"}

    except Exception as e:
        return {'error': f"Falha ao cadastrar item. Erro: {str(e)}"}


def return_list_options_fill_front(dict_request):
    """
    Função com regras necessárias e informações para preencher options
    """
    if dict_request['current_id'] == 'tipo_carga_area':
        rule = 1 if dict_request['tipo_carga'] == 'MO' else 0
        response = [
            {'title': f'{i.tb_area_tip_identify} | {i.tb_area_tip_desc}',
             'id': f'{i.tb_area_tip_identify}|{i.tb_area_tip_desc}|{i.tb_area_tip_motora}',
             'data-carga-motora': i.tb_area_tip_motora,
             'value': i.tb_area_tip_desc}
            for i in TbTipicosForcaArea.objects.filter(tb_area_tip_motora=rule)]

    elif (dict_request['current_id'] == 'tipo_componente' or dict_request[
        'current_id'] == 'tipo_componente_acessorios'):
        if dict_request['current_id'] == 'tipo_componente_acessorios':
            rule = 2 if dict_request['tipo_carga'] == 'MO' else 0
        else:
            rule = 1 if dict_request['tipo_carga'] == 'MO' else 0
        response = [
            {'title': f'{i.tb_acess_tip_identify} | {i.tb_acess_tip_desc}',
             'id': f'{i.tb_acess_tip_identify}|{i.tb_acess_tip_desc}|{i.tb_acess_tip_motora}',
             'data-carga-motora': i.tb_acess_tip_motora,
             'value': i.tb_acess_tip_desc}
            for i in TbTipicosForcaAcessorios.objects.filter(tb_acess_tip_motora=rule)]


    elif dict_request['current_id'] == 'forma_alim':
        # Com o caractere 3 que indica a posição física da alimentação pega o id
        rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1],
                                                    tb_acess_tip_motora=1).pk
        response = [
            {'title': f'{i.tb_alim_tip_identify} | {i.tb_alim_tip_desc}',
             'id': f'{i.tb_alim_tip_identify}|{i.tb_alim_tip_desc}|{i.tb_alim_tip_dependency.tb_acess_tip_identify}',
             'data-carga-motora': i.tb_alim_tip_dependency.tb_acess_tip_identify,
             'value': i.tb_alim_tip_desc}
            for i in TbTipicosForcaAlim.objects.filter(tb_alim_tip_dependency=rule)]

    elif (dict_request['current_id'] == 'tipo_rosca_ligacao_motor' or dict_request[
        'current_id'] == 'tipo_rosca_ligacao_acessorios'):
        teste = dict_request['code'][0]
        if dict_request['current_id'] == 'tipo_rosca_ligacao_motor':
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1],
                                                        tb_acess_tip_motora=1).pk
        else:
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][0],
                                                        tb_acess_tip_motora=2).pk
        response = [
            {'title': f'{i.tb_rosca_elet_tip_identify} | {i.tb_rosca_elet_tip_desc}',
             'id': f'{i.tb_rosca_elet_tip_identify}|{i.tb_rosca_elet_tip_desc}|{i.tb_rosca_elet_tip_dependency}',
             'data-carga-motora': i.tb_rosca_elet_tip_dependency,
             'value': i.tb_rosca_elet_tip_desc}
            for i in TbTipicosForcaRoscaEletroduto.objects.filter(tb_rosca_elet_tip_dependency=rule)]
        if dict_request['current_id'] == 'tipo_rosca_ligacao_motor' and dict_request['code'][1] == 'P':
            funcao_verifica_roscas_eletroduto_disponiveis('PRENSA CABO', response, dict_request['code'][0],
                                                          dict_request['os'])
        if dict_request['current_id'] == 'tipo_rosca_ligacao_motor' and dict_request['code'][1] == 'B':
            funcao_verifica_roscas_eletroduto_disponiveis('BUCHA ACABAMENTO', response, dict_request['code'][0],
                                                          dict_request['os'])
        if dict_request['current_id'] == 'tipo_rosca_ligacao_motor' and dict_request['code'][1] == 'F':
            funcao_verifica_roscas_eletroduto_disponiveis('CONECTER ELETRODUTOS', response, dict_request['code'][0],
                                                          dict_request['os'])
        if dict_request['current_id'] == 'tipo_rosca_ligacao_motor' and dict_request['code'][1] == 'S':
            funcao_verifica_roscas_eletroduto_disponiveis('CONECTER ELETRODUTOS', response, dict_request['code'][0],
                                                          dict_request['os'])
        # if dict_request['current_id'] == 'tipo_rosca_ligacao_acessorios' and dict_request['code'][0] == 'P':
        #    funcao_verifica_roscas_eletroduto_disponiveis('PRENSA CABO', response, dict_request['code'][0], dict_request['os'])
        # if dict_request['current_id'] == 'tipo_rosca_ligacao_acessorios' and dict_request['code'][0] == 'B':
        #    funcao_verifica_roscas_eletroduto_disponiveis('BUCHA ACABAMENTO', response, dict_request['code'][0], dict_request['os'])

    elif (dict_request['current_id'] == 'material_acess' or dict_request['current_id'] == 'material_acess_acessorios'):
        # Com o caractere 3 que indica a posição física da alimentação pega o id
        if dict_request['current_id'] == 'material_acess':
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1],
                                                        tb_acess_tip_motora=1).pk
        if dict_request['current_id'] == 'material_acess_acessorios':
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][0],
                                                        tb_acess_tip_motora=2).pk
        response = [
            {'title': f'{i.tb_mat_acess_tip_identify} | {i.tb_mat_acess_tip_desc}',
             'id': f'{i.tb_mat_acess_tip_identify}|{i.tb_mat_acess_tip_desc}|{i.tb_mat_acess_tip_dependency.tb_acess_tip_identify}',
             'data-carga-motora': i.tb_mat_acess_tip_dependency.tb_acess_tip_identify,
             'value': i.tb_mat_acess_tip_desc}
            for i in TbTipicosForcaMateriatAcessorio.objects.filter(tb_mat_acess_tip_dependency=rule)]
        if rule in [4, 11] and dict_request['current_id'] == 'material_acess':
            funcao_verifica_materiais_disponiveis('PRENSA CABO', response, dict_request['code'][0], dict_request['os'])
        if rule in [1, 9] and dict_request['current_id'] == 'material_acess':
            funcao_verifica_materiais_disponiveis('BUCHA ACABAMENTO', response, dict_request['code'][0],
                                                  dict_request['os'])
        if dict_request['code'][1] in ['F', 'S'] and dict_request['current_id'] == 'material_acess':
            funcao_verifica_conectores_disponiveis(response, dict_request['code'][3])


    elif dict_request['current_id'] == 'diam_furo_caixa':
        rule = 'BSP'
        response = [
            {'title': f'{i.tb_dia_furo_caixa_tip_identify} | {i.tb_dia_furo_caixa_tip_desc}',
             'id': f'{i.tb_dia_furo_caixa_tip_identify}|{i.tb_dia_furo_caixa_tip_desc}|{i.tb_dia_furo_caixa_tip_rosca}',
             'data-carga-motora': i.tb_dia_furo_caixa_tip_rosca,
             'value': i.tb_dia_furo_caixa_tip_desc}
            for i in TbTipicosForcaDiametroFuroCaixa.objects.filter(tb_dia_furo_caixa_tip_rosca=rule)]

    elif dict_request['current_id'] == 'tipo_conduite':
        rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1]).pk
        response = [
            {'title': f'{i.tb_rosca_elet_tip_identify} | {i.tb_rosca_elet_tip_desc}',
             'id': f'{i.tb_rosca_elet_tip_identify}|{i.tb_rosca_elet_tip_desc}|{i.tb_rosca_elet_tip_dependency}',
             'data-carga-motora': i.tb_rosca_elet_tip_dependency,
             'value': i.tb_rosca_elet_tip_desc}
            for i in TbTipicosForcaRoscaEletroduto.objects.filter(tb_rosca_elet_tip_dependency=rule)]


    elif dict_request['current_id'] == 'componente_ligacao_equip':
        if dict_request['code'][5] == 'F':
            rule = 0
        else:
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1],
                                                        tb_acess_tip_motora=1).pk

        response = [
            {'title': f'{i.tb_mat_equip_tip_identify} | {i.tb_mat_equip_tip_desc}',
             'id': f'{i.tb_mat_equip_tip_identify}|{i.tb_mat_equip_tip_desc}|{i.tb_mat_equip_tip_dependency}',
             'data-carga-motora': i.tb_mat_equip_tip_dependency,
             'value': i.tb_mat_equip_tip_desc}
            for i in TbTipicosForcaMaterialEquip.objects.filter(tb_mat_equip_tip_dependency=rule)]
        if dict_request['code'][1] in ['S', 'F']:
            funcao_verifica_conectores_disponiveis(response, dict_request['code'][3])
        if dict_request['code'][5] == 'M':
            funcao_verifica_materiais_disponiveis('PRENSA CABO CAIXA', response, dict_request['code'][0],
                                                  dict_request['os'])
        elif dict_request['code'][5] == 'F':
            pass
        else:
            funcao_verifica_materiais_disponiveis('PRENSA CABO', response, dict_request['code'][0], dict_request['os'])


    else:
        if dict_request['current_id'] == 'tipo_rosca_acessorios':
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][0],
                                                        tb_acess_tip_motora=1).pk
        else:
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=dict_request['code'][1],
                                                        tb_acess_tip_motora=1).pk
        # rule = 1 if dict_request['tipo_carga'] == 'MO' else 0
        response = [
            {'title': f'{i.tb_tipo_rosca_tip_identify} | {i.tb_tipo_rosca_tip_desc}',
             'id': f'{i.tb_tipo_rosca_tip_identify}|{i.tb_tipo_rosca_tip_desc}|{i.tb_tipo_rosca_tip_motora}',
             'data-carga-motora': i.tb_tipo_rosca_tip_motora,
             'value': i.tb_tipo_rosca_tip_desc}
            for i in TbTipicosForcaTipoRosca.objects.filter(tb_tipo_rosca_tip_motora=rule)]
        if dict_request['code'][1] not in ['F', 'S']:
            funcao_verifica_roscas_caixa_disponiveis(response, dict_request['code'][0], dict_request['os'])
        if dict_request['code'][1] in ['F', 'S'] and dict_request['current_id'] == 'tipo_rosca':
            funcao_verifica_conectores_disponiveis_ph2(response, dict_request['code'][3])
    return response


def return_message_register_info_cabos(dict_request):
    try:
        if not 'secao_nominal' in dict_request:
            obj_secao = TbSecaoNominalCabos.objects.get(
                tb_sec_nc_mm2=float(str(dict_request['secao_cabo']).replace(',', '.')))
            obj = TbInfoCabosSecaoMmDiamExterno.objects.filter(tb_info_cabo_sec_diam_ext_id_secao=obj_secao.pk,
                                                               tb_info_cabo_sec_diam_ext_formacao=dict_request[
                                                                   'formacao_cabo'])
            if obj.exists():
                obj = obj[0]
                obj.tb_info_cabo_sec_diam_ext_id_secao = obj_secao
                obj.tb_info_cabo_sec_diam_ext_valor = float(dict_request['value_input'].replace(',', '.'))
                obj.tb_info_cabo_sec_diam_ext_formacao = dict_request['formacao_cabo']
                obj.save()
                return {
                    'success': f"({dict_request['formacao_cabo']} | {dict_request['value_input']} | {dict_request['secao_cabo']}) - alterado com sucesso!"}

            else:
                obj = TbInfoCabosSecaoMmDiamExterno(tb_info_cabo_sec_diam_ext_id_secao=obj_secao,
                                                    tb_info_cabo_sec_diam_ext_valor=float(
                                                        dict_request['value_input'].replace(',', '.')),
                                                    tb_info_cabo_sec_diam_ext_formacao=dict_request['formacao_cabo'])
                obj.save()
                return {
                    'success': f"({dict_request['formacao_cabo']} - {dict_request['value_input']}) - adicionado com sucesso!"}

        else:
            obj_nominal = TbInfoCabosDiamNominal.objects.get(tb_info_cabo_diam_nom_id=dict_request['secao_nominal'])
            obj = TbInfoCabosEletrodutoAcoCarbonoGalv.objects.filter(
                tb_info_cabo_elet_aco_carb_diam_nominal=obj_nominal.pk)
            if obj.exists():
                obj = obj[0]
                obj.tb_info_cabo_elet_aco_carb_interno = float(dict_request['value_input_int'].replace(',', '.'))
                obj.tb_info_cabo_elet_aco_carb_externo = float(dict_request['value_input_ext'].replace(',', '.'))
                obj.tb_info_cabo_elet_aco_carb_diam_nominal = obj_nominal
                obj.save()

                return {'success': f"({dict_request['secao_nominal']}) - alterado com sucesso!"}

            else:
                obj = TbInfoCabosEletrodutoAcoCarbonoGalv(
                    tb_info_cabo_elet_aco_carb_interno=float(dict_request['value_input_int'].replace(',', '.')),
                    tb_info_cabo_elet_aco_carb_externo=float(dict_request['value_input_ext'].replace(',', '.')),
                    tb_info_cabo_elet_aco_carb_diam_nominal=obj_nominal)
                obj.save()
                return {'success': f"({dict_request['secao_nominal']}) - adicionado com sucesso!"}

    except Exception as e:
        return {'error': f"Falha ao cadastrar item. Erro: {str(e)}"}


def register_tala_simples_lst_mat(ObjOs, datas_gerenciar_mats, mats_adc, band_ele, ObjTipoMat):
    ObjTala = TbLstMatTalas.objects.get(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala='SIMPLES',
                                        tb_lst_mat_t_band_ele=band_ele, tb_lst_mat_t_id_tipo_material=ObjTipoMat) if \
        TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala='SIMPLES',
                                     tb_lst_mat_t_band_ele=band_ele, tb_lst_mat_t_id_tipo_material=ObjTipoMat) else \
        TbLstMatTalas(tb_lst_mat_t_id_os=ObjOs, tb_lst_mat_t_tala='SIMPLES', tb_lst_mat_t_band_ele=band_ele,
                      tb_lst_mat_t_id_tipo_material=ObjTipoMat)
    ObjTala.save()
    search_mats_adc = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=ObjTala)
    if search_mats_adc:
        for ObjMatsAdc in search_mats_adc:
            ObjMatsAdc.delete()
    search_filters_exists = TbLstMatGMatFiltros.objects.filter(tb_lst_mat_g_mat_ft_id_tala=ObjTala)
    if search_filters_exists:
        for ObjFilter in search_filters_exists:
            ObjFilter.delete()
    for dict_mat_adc in mats_adc:
        NewObjMatAdc = TbLstMatTalasMatsAdc(tb_lst_mat_talas_mats_adc_id_tala=ObjTala,
                                            tb_lst_mat_talas_mats_adc_code=dict_mat_adc['CODE'],
                                            tb_lst_mat_talas_mats_adc_quant=dict_mat_adc['QUANT'])
        NewObjMatAdc.save()
    for dict_datas in datas_gerenciar_mats:
        NewObjFiltro = TbLstMatGMatFiltros(tb_lst_mat_g_mat_ft_id_tala=ObjTala,
                                           tb_lst_mat_g_mat_ft_filter_name=dict_datas['FILTRO']['NOME'],
                                           tb_lst_mat_g_mat_ft_qnt_talas=dict_datas['FILTRO']['QUANT'])
        NewObjFiltro.save()
        for filhos in dict_datas['FILHOS']:
            NewObjFilho = TbLstMatGMatFilhosFiltros(tb_lst_mat_g_mat_ff_id_ft=NewObjFiltro,
                                                    tb_lst_mat_g_mat_ff_nome=filhos)
            NewObjFilho.save()
    return f'Tala {ObjTala.tb_lst_mat_t_tala} na OS: {ObjTala.tb_lst_mat_t_id_os.tb_os_p_num}'


def register_tipo_mat_lst_mat(nome, desc, tipo_selected):
    ObjTipoMat = TbLstMatTipoMateriais() if not tipo_selected else TbLstMatTipoMateriais.objects.get(pk=tipo_selected)
    ObjTipoMat.tb_lst_mat_tipo_mater_nome = nome
    ObjTipoMat.tb_lst_mat_tipo_mater_desc = desc
    ObjTipoMat.save()
    return f'{nome} salvo com sucesso!!'


def register_tipo_mat_lst_tamp(nome, desc, tipo_selected):
    ObjTipoTamp = TbLstMatTipoTampas() if not tipo_selected else TbLstMatTipoTampas.objects.get(pk=tipo_selected)
    ObjTipoTamp.tb_lst_mat_tipo_tamp_nome = nome
    ObjTipoTamp.tb_lst_mat_tipo_tamp_desc = desc
    ObjTipoTamp.save()
    return f'{nome} salvo com sucesso!!'


def register_or_update_tipo_cabo_func(datas_front):
    nome = datas_front['nome']
    sigla = datas_front['sigla']
    selected = datas_front['selected']
    if selected:
        ObjTipoCabo = TbTipoCaboFuncao.objects.get(pk=selected)
    else:
        ObjTipoCabo = TbTipoCaboFuncao()
    ObjTipoCabo.tb_tc_f_nome = nome
    ObjTipoCabo.tb_tc_f_sigla = sigla
    ObjTipoCabo.save()
    return f'Tipo de Cabo salvo!!'


@shared_task(bind=True, name='eletrica.utils.register_tags_default_in_db_a1pro')
def register_tags_default_in_db_a1pro(self):
    '''
    Função para cadastrar Tags ainda não registradas
    na tabela (tb_gt_manage_tags_templates)
    '''
    # Cria o Dataframe com base na tabela geral
    df = pd.DataFrame([(i.tb_gt_tem_id
                        , i.tb_gt_tem_tipico[0:12]
                        , i.tb_gt_tem_tipico)
                       for i in TbGtTemplates.objects.all()],
                      columns=['id', 'header_code', 'full_code'])

    # Adiciona uma coluna indicando se é a primeira linha de cada grupo 'header_text'
    df['primeira_linha'] = ~df.duplicated('header_code')

    # Filtra o DataFrame para manter apenas as primeiras linhas de cada grupo
    df_filtered = df[df['primeira_linha']]

    # Remove a coluna auxiliar 'primeira_linha'
    df_filtered = df_filtered.drop(columns='primeira_linha')

    # Percorre o dataframe para cadastrar os valores ainda não existentes
    for index, row in df_filtered.iterrows():
        # Busca queryset no banco
        tb_manage_tags = TbGtManageTagsTemplates.objects.filter(
            tb_gt_manage_tag_tem_codigo=row['header_code'])

        # Verifica se o bloco não existe
        if not tb_manage_tags.exists():
            tb_manage_tags = TbGtManageTagsTemplates(tb_gt_manage_tag_tem_codigo=row['header_code'],
                                                     tb_gt_manage_tag_tem_bloco=row['full_code'])
            tb_manage_tags.save()

    print('Tags verificadas e cadastradas em tb_gt_manage_tags_templates.')


@shared_task(bind=True, name='eletrica.utils.cadastro_de_bobinas_lote')
def cadastro_de_bobinas_lote(self, file, num_os, debug=False):
    """
    Esta função percorre o modelo Excel de Bobinas
    e cadastra os valores conforme a validação do preenchimento
    """
    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(cadastro_de_bobinas_lote)
        progress.set_progress(1, 5, 'Verificando permissão de cadastro...')
        sleep(1)

    try:
        document = pd.read_excel(file, sheet_name="BOBINAS", header=9, usecols='A:Z')
    except:
        return {'error': 'Não foi possível abrir o arquivo, pois esta diferente do padrão!'}

    required_header_columns_template = ['ISOLAÇÃO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'TIPO FORMAÇÃO',
                                        'SEÇÃO (mm²)', 'FABRICANTE', 'COMPRIMENTO', 'CÓDIGO A1']
    tmp_path = create_path() + '\\' + 'ERRORS_IMPORT_BOBINAS.txt'
    tmp_file = open(tmp_path, 'w+')
    # Filtra as colunas que não contêm 'Unnamed'
    document = document.filter(regex=r'^(?!Unnamed)')

    if [item for item in list(document.columns)[:14] if 'Unnamed' not in item] != required_header_columns_template:
        tmp_file.write('O Cabeçalho do arquivo que você enviou não está conforme o padrão!')
        tmp_file.close()
        return {'error': tmp_path}

    if document.empty:
        tmp_file.write('Preencha o arquivo para prosseguir com o cadastro!')
        tmp_file.close()
        return {'error': tmp_path}

    # Lista de tipagem das colunas
    list_type_validation = ['string', 'string', 'string', 'string', 'numeric', 'string', 'numeric', 'string']

    # Cria lista de erros vazia
    dict_errors = {}
    list_error = []

    # Atualiza o status do celery
    if not debug:
        progress.set_progress(3, 5, 'Verificando preenchimento do arquivo...')
        sleep(1)

    # Verifica se cada coluna tem o tipo de dados correto
    for col, dtype in zip(required_header_columns_template, list_type_validation):
        # Verifica se a coluna não contém NaN
        if not document[col].isnull().values.any():
            if dtype == 'numeric':
                is_correct = pd.to_numeric(document[col], errors='coerce').notnull().all()
            else:
                is_correct = document[col].apply(lambda x: isinstance(x, str)).all()

            if not is_correct:
                index = document.loc[~document[col].apply(
                    lambda x: isinstance(x, str) if dtype == 'string' else pd.Series(
                        pd.to_numeric(x, errors='coerce')).notnull().all())].index.tolist()
                dtype = 'número' if dtype == 'numeric' else 'texto'
                value = document[col][index[0]]
                list_error.append(
                    f"A coluna '{col}' deve ser do tipo {dtype} \n ( linha: '{index[0]}', valor: '{value}' ) \n ")
                dict_errors['error'] = list_error

        elif col in required_header_columns_template and document[col].isna().any():
            linhas = document.loc[document[col].isnull()].index.tolist()
            list_error.append(
                f"A coluna'{col}' possui dados vazios \n ( linha(s): '{linhas if len(linhas) > 1 else linhas[0]}' ) \n ")
            dict_errors['error'] = list_error

    # Verifica se foram encontrados erros de tipagem

    if bool(dict_errors):
        for error in list_error:
            tmp_file.write('ERRO DE TIPAGEM: ' + error)
        tmp_file.close()
        return {'error': tmp_path}

    # Listas de dados necessários
    list_isol = [ObjIsol.tb_isol_material for ObjIsol in TbIsol.objects.all()]
    list_cl_isol = [ObjClassIsol.tb_list_ci_desc for ObjClassIsol in TbListClasseIsol.objects.all()]
    list_formacao = ['1 x 1', '1 x 2', '1 x 3', '1 x 3 + sh', '1 x 4', '1 x 5']
    list_tipo_formacao = ['SINAL/ACESSORIO', 'ALIMENTAÇÃO']
    list_secao = [ObjSec.tb_sec_nc_mm2 for ObjSec in TbSecaoNominalCabos.objects.all()]
    list_fabricante = [i.tb_fabg_nome for i in TbFabricantesGeral.objects.all()]

    list_verification = [list_isol, list_cl_isol, list_formacao, list_tipo_formacao, list_secao, list_fabricante]

    # Verificar os valores das listas nas colunas correspondentes do DataFrame
    for list_valid, name_column in zip(list_verification, required_header_columns_template):
        error_rows = document.loc[~document[name_column].isin(list_valid)]
        for index, row in error_rows.iterrows():
            erro = f"Erro na coluna '{name_column}', linha {index}: '{row[name_column]}' não encontrado"
            list_error.append(erro)
            # Adiciona a lista de erros ao dicionário
            dict_errors['error'] = list_error

    # Verifica se os códigos preenchidos no template Excel existem no banco de materiais.
    for index, row in document.iterrows():
        caracter_secao = [key for key, val in dict_secao_cod_a1mat.items()
                          if val == TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2=row['SEÇÃO (mm²)']).tb_sec_nc_mm2][0]
        list_material_not_exists = TbMaterial.objects.filter(
            material_code__istartswith=row['CÓDIGO A1'] + caracter_secao)
        if not list_material_not_exists:
            erro = f'{row["CÓDIGO A1"] + caracter_secao} - Código não encontrados no banco de materiais'
            list_error.append(erro)
            dict_errors['error'] = list_error
        else:
            document["CÓDIGO A1"][index] = row["CÓDIGO A1"] + caracter_secao

    # Verifica se foram encontrados erros de preenchimento
    if bool(dict_errors):
        for error in list_error:
            tmp_file.write('ERRO DE PREENCHIMENTO: ' + error)
        tmp_file.close()
        return {'error': tmp_path}

    # Rescreve todos os valores NaN para '-'
    document = document.fillna('-')

    try:
        # Iterar pelas linhas do arquivo
        for index, row in document.iterrows():
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(4 + (index / len(document.index)), 5,
                                      'Salvando cadastros - ' + str(index) + ' de ' + str(len(document.index)))
                sleep(100 / 1000)

            ObjClassIsol = TbListClasseIsol.objects.get(tb_list_ci_desc=row['CL. ISOLAÇÃO'])
            ObjIsol = TbIsol.objects.get(tb_isol_material=row['ISOLAÇÃO'])
            ObjSecao = TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2=row['SEÇÃO (mm²)'])
            ObjFabricante = TbFabricantesGeral.objects.get(tb_fabg_nome=row['FABRICANTE'])

            search_if_bobina_exists = TbBobinas.objects.filter(tb_bobinas_id_fabg=ObjFabricante,
                                                               tb_bobinas_coda1=row['CÓDIGO A1'])
            if search_if_bobina_exists.exists():
                ObjBobina = search_if_bobina_exists[0]
                ObjBobina.tb_bobinas_id_class_isol = ObjClassIsol
                ObjBobina.tb_bobinas_id_isol = ObjIsol
                ObjBobina.tb_bobinas_id_sec = ObjSecao
                ObjBobina.tb_bobinas_id_fabg = ObjFabricante
                ObjBobina.tb_bobinas_coda1 = row['CÓDIGO A1']
                ObjBobina.tb_bobinas_comprimento = row['COMPRIMENTO']
                ObjBobina.tb_bobinas_tipo_formacao = row['TIPO FORMAÇÃO']
                ObjBobina.tb_bobinas_formacao = row['FORMAÇÃO']
                ObjBobina.save()
            else:
                ObjBobina = TbBobinas(tb_bobinas_id_class_isol=ObjClassIsol,
                                      tb_bobinas_id_isol=ObjIsol,
                                      tb_bobinas_id_sec=ObjSecao,
                                      tb_bobinas_id_fabg=ObjFabricante,
                                      tb_bobinas_coda1=row['CÓDIGO A1'],
                                      tb_bobinas_comprimento=row['COMPRIMENTO'],
                                      tb_bobinas_tipo_formacao=row['TIPO FORMAÇÃO'],
                                      tb_bobinas_formacao=row['FORMAÇÃO'])
                ObjBobina.save()

        return {'success': 'Códigos cadastrados com sucesso'}

    except Exception as e:
        return {'error': f"Falha ao cadastrar bobinas. Erro: {str(e)}"}


def excel_ocupado(excel):
    return excel.Application.CalculationState != 0


def esperando_excel(excel):
    while excel_ocupado(excel):
        pythoncom.PumpWaitingMessages()
        sleep(0.1)


def return_all_path_excel_calc_in_area(os_num, area) -> list:
    """
    Função para encontrar todos os excel que foram gerados no cálculo da area e retornar os caminhos em uma lista
    :param os_num: número da os
    :param area: número da area
    :return: Lista com caminhos de excel
    """
    list_files = []
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)
    TagInOs = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)
    TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]

    obj_lista_cabos = TbListaCabos.objects.filter(
        tb_lista_cabos_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagInOs,
        tb_lista_cabos_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
        tb_lista_cabos_id_lig__tb_lig_gera_cabos=True)
    lig = [ob_tag_cabos.tb_lista_cabos_id_lig for ob_tag_cabos in obj_lista_cabos]
    dict_obj_lig_for_order = {}
    last_tags = []
    try:
        for i, sl in enumerate(lig):
            last_tags_flag = False
            id_lig = sl.tb_lig_id
            id_rs = TbLigRegistrosSaida.objects.filter(tb_lig_rs_id_lig=id_lig)
            if id_rs:
                obj_reg_saida = id_rs.first()
                id_lig_rs_id = obj_reg_saida.tb_lig_rs_id_rs

                ###
                tag_circuit_lig = md_calccabos.TbCalcCabosRegistroSaida.objects.get(
                    tb_calc_rs_id=id_lig_rs_id).tb_calc_rs_id_re.tb_calc_re_circuito
                if tag_circuit_lig not in ['-', '']:
                    tag_lig_numeral = int(func_tag_to_numeral(tag_circuit_lig))
                else:
                    last_tags_flag = True

                ###
                if obj_reg_saida.tb_lig_rs_nivel_tensao == nivel_tensao_bt:
                    id_memor = md_calccabos.TbCalcCabosRegistroSaida.objects.get(tb_calc_rs_id=id_lig_rs_id)
                    id_memorial = TbMemorialCalculo.objects.filter(
                        tb_mem_calc_id=id_memor.tb_calc_rs_id_memorial_calc.pk)
                    path_memorial = id_memorial.first().tb_mem_calc_path_file
                    if not last_tags_flag:
                        dict_obj_lig_for_order.update({sl: [path_memorial, tag_lig_numeral]})
                    else:
                        last_tags.append(path_memorial)
                    # list_files.append(path_memorial)
                elif obj_reg_saida.tb_lig_rs_nivel_tensao == nivel_tensao_mt:
                    id_memor = md_calccabos.TbCalcCabosMtRegistroSaida.objects.get(tb_calc_rs_mt_id=id_lig_rs_id)
                    id_memorial = TbMemorialCalculo.objects.filter(tb_mem_calc_id=id_memor.tb_calc_rs_mt_id_memorial.pk)
                    path_memorial = id_memorial.first().tb_mem_calc_path_file
                    if not last_tags_flag:
                        dict_obj_lig_for_order.update({sl: [path_memorial, tag_lig_numeral]})
                    else:
                        last_tags.append(path_memorial)
                    # list_files.append(path_memorial)

    except Exception as e:
        print(e)

    dict_obj_for_order_by_key = dict(sorted(dict_obj_lig_for_order.items(), key=lambda item: item[1][1]))

    for path_numeral in dict_obj_for_order_by_key.values():
        list_files.append(path_numeral[0])
    list_files += last_tags
    return list_files


@shared_task(bind=True, name='eletrica.utils.convert_excel_file_to_pdf_memorial')
def convert_excel_file_to_pdf_memorial(self, os_num, area, capa, debug=False):
    """
    Função dedicada a exportar arquivos Microsoft excel para o formato PDF e mergealos
    """

    if not debug:
        progress = ProgressRecorder(convert_excel_file_to_pdf_memorial)
        progress.set_progress(0, 5, 'Iniciando Tarefa')
    list_files = []
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)

    list_files = return_all_path_excel_calc_in_area(os_num, area)

    tmp = os.path.dirname(capa)  # cria pasta temporaria
    if '.pdf' in capa:  # Adiciona capa a pasta temporária e renomeia
        if not os.path.exists(('\\').join(capa.split('\\')[:-1]) + '\\' + r'1a.pdf'):
            new_name = ('\\').join(capa.split('\\')[:-1]) + '\\' + r'1a.pdf'
            os.rename(capa, new_name)
    if not debug:
        progress.set_progress(1, 5, 'Abrindo Excel!')

    # Abre a aplicação Microsoft Excel
    excel = client.Dispatch("Excel.Application", pythoncom.CoInitialize())
    excel.Visible = False
    for index, file in enumerate(list_files):
        if os.path.isfile(file):
            if not debug:
                progress.set_progress(2, 5, 'Convertendo para PDF - ' + str(index) + ' de ' + str(len(list_files)))

            # Abre o arquivo Excel
            name_file = file.split('\\')[-1].split('.xlsx')[0]  # pega somente o nome do arquivo, sem a extensão
            sheets = excel.Workbooks.Open(file)
            work_sheets = sheets.Worksheets[1]
            work_sheets.PageSetup.PaperSize = DMPAPER_A4  # seta tamanho A3 para folha, com base em: https://learn.microsoft.com/pt-br/windows/win32/intl/paper-sizes?redirectedfrom=MSDN

            # Exporta arquivo para PDF e salva na pasta temporária
            work_sheets.ExportAsFixedFormat(0, tmp + '\\' + name_file + r'.pdf')
            sheets.Close(True)

    # Função brabíssima que mescla os PDFs, gerando o book
    if not debug:
        progress.set_progress(3, 5, 'Agrupando arquivos')
    book = PdfFileWriter()  # Cria variável do book
    # Obtém uma lista de todos os arquivos PDF na pasta.
    path_files = os.listdir(tmp)
    path_files_order = func_compare_to_order(list_files, path_files)
    input_files = [os.path.join(tmp, f) for f in path_files_order if f.endswith(".pdf")]

    # Itera sobre os arquivos PDF de entrada e os adiciona ao objeto PDFWriter.
    for input_file in input_files:
        with open(input_file, "rb") as f:
            reader = PdfFileReader(f)
            for page in reader.pages:
                book.addPage(page)
    if not debug:
        progress.set_progress(4, 5, 'Salvando arquivo')
    file_out = os.path.join(tmp, 'Book_projeto_' + os_num + '.pdf')
    with open(file_out, 'wb') as fh:  # Cria o book na pasta
        book.write(fh)
        sleep(0.2)
    # settings_pdf(file_out)
    path_file_status_geracao = get_file_status_geracao(ObjOs, ObjArea)
    shutil.copy2(path_file_status_geracao, tmp)
    zip_file = zip_path(tmp)
    return zip_file


@shared_task(bind=True, name='eletrica.utils.book_memorial_excel')
def gera_book_excel_memorial(self, os_num, area, debug=False):
    """
    Função gera um book Excel com todos os cálculos do projeto selecionado.

    os_num: id do projeto recebido do front

    """

    if not debug:
        progress = ProgressRecorder(gera_book_excel_memorial)
        progress.set_progress(0, 3, 'Iniciando Criação de Books Excel')
    list_files = []
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)

    list_files = return_all_path_excel_calc_in_area(os_num, area)

    tmp = create_path()
    lista_erro = []
    horario = str(datetime.now())
    data, hora = horario.split('.')
    data_arrumada = data[:11]
    client.Dispatch("Excel.Application", pythoncom.CoInitialize())
    app = xw.App(visible=False)
    book_excel = app.books[0]
    # print("Passou book excel")
    nome_arquivo = ''
    if not debug:
        progress.set_progress(1, 3, 'ABRINDO EXCEL.')

    list_files = list_files[::-1]
    for index, calculo in enumerate(list_files):
        # if not debug:
        #     progress.set_progress(2 + (index/len(list_files)), 3, f'Percorrendo: {index} de {len(list_files)}\nAguarde...')

        nome_proj = 'FILE'  # Pega o nome do projeto para renomear o arquivo .txt com os erros
        nome_circuito = calculo.split("\\")[-1].split('.')[
            0]  # Pega o nome do circuito para renomear a aba da planilha no Excel
        if ' ' in nome_circuito:
            renomear_circuito = nome_circuito.replace(" ", "")
            nome_circuito = renomear_circuito.split('-')[0]

        nome_arquivo = tmp + '\\' + nome_proj + ' ' + data_arrumada + "-ERRO.txt"

        try:
            # Abre o arquivo de origem
            with xw.books.open(calculo) as memorial:
                memorial.sheets.active.name = nome_circuito

                # Adiciona uma nova planilha e define o nome
                planilha_destino = book_excel.sheets[0]

                # Copia a planilha de origem para a planilha de destino
                memorial.sheets[str(nome_circuito)].api.Copy(Before=planilha_destino.api)

                # Salva o arquivo de destino
                memorial.save()

        except Exception as e:
            texto = f"\nO seguinte erro ocorreu no arquivo {calculo}: {str(e)} "
            lista_erro.append(texto)
            pass
    for erro in lista_erro:
        with open(nome_arquivo, "a") as arquivo:
            arquivo.write(erro)
    if not debug:
        progress = ProgressRecorder(gera_book_excel_memorial)
        progress.set_progress(3, 3, 'Salvando arquivo...')

    try:
        # Deleta a planilha em branco
        sheet = book_excel.sheets["Planilha1"]
        sheet.delete()

        # Salva o arquivo na pasta temporária e após fecha a aplicação
        book_excel.save(tmp + r'\bookExcel.xlsx')
        book_excel.close()
        app.kill()
    except Exception as e:
        print(e)
        app.kill()
    path_file_status_geracao = get_file_status_geracao(ObjOs, ObjArea)
    shutil.copy2(path_file_status_geracao, tmp)
    zip_file = zip_path(tmp)
    return zip_file


def convert_to_int(numb):
    """
    Função para converter um numero para inteiro e retornar zero caso não seja possivel
    :param numb: str() valor a ser convertido
    :return: int() valor convertido
    """
    try:
        return int(numb)
    except ValueError:
        return 0


def convert_to_float(string):
    """
    Função para converter uma string em float
    :param string: str() valor a ser convertido
    :return: float() valor convertido
    """
    try:
        value = float(str(string).replace(",", '.').replace('-', '0'))
    except ValueError:
        value = 0
    return value


def verify_rule_in_code_a1mat(objetos_filtrados):
    # Crie uma lista de tuplas contendo (valor, material_code)
    furos_e_material_code = [
        (float(i.material_dimension.split('Ø FURO ')[1].replace('MM.', '').replace(',', '.').replace('MM2.', '')),
         i.material_code) for i in
        objetos_filtrados]

    # Encontre o maior valor na lista de valores
    maior_furo = max(furos_e_material_code, key=lambda x: x[0])[0]

    # Agora, você pode encontrar o material_code correspondente ao maior valor
    material_code_do_maior_furo = next(item[1] for item in furos_e_material_code if item[0] == maior_furo)

    return material_code_do_maior_furo


def get_connection_db_materials():
    """
    Faz a conexao com o banco db_materials
    Returns
    -------
    Conexao e cursor
    """
    con = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_intra + ";DATABASE=db_materials;USER=" + user_intra + ";PASSWORD=" + password_intra + ";CHARSET=latin1",
        ansi=True)
    cursor = con.cursor()
    return con, cursor


def return_data_field_in_tb_material(field, coda1):
    """
    Funçãozinha que retorna o campo especifado do registro referente ao codigo
    Parameters
    ----------
    field: nome do campo na tabela de tb_material
    coda1: codigo que vai ser utilizado como parametro de pesquisa

    Returns
    -------
    O dado do campo solicitado
    """
    ObjMaterial = TbMaterial.objects.filter(material_code=coda1)

    if ObjMaterial.exists():
        ObjMaterial = ObjMaterial[first_element_queryset]
        field_object = ObjMaterial._meta.get_field(field)
        return field_object.value_from_object(ObjMaterial)
    else:
        return '-'


def funcao_verifica_materiais_disponiveis(tipo_material, opcoes, area, os):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=area).pk
    # lista = [i.tb_tm_fc_cod for i in codigo_material_salvo]
    for opcao in opcoes:
        codigo_material_salvo = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                     tb_tm_fc_nome=tipo_material).first()
        if not codigo_material_salvo:
            opcao['invalido'] = True
            continue
        else:
            descricao_codigo = codigo_material_salvo.tb_tm_fc_cod
        codigomat = TbTipicosForcaMateriatAcessorio.objects.filter(
            tb_mat_acess_tip_desc=opcao['value']).first().tb_mat_acess_tip_cod
        busca1 = TbMaterial.objects.filter(material_code__startswith=descricao_codigo)
        busca2 = busca1.filter(material_code__icontains=codigomat).first()
        if not busca2:
            opcao['invalido'] = True

    return opcoes


def funcao_verifica_roscas_eletroduto_disponiveis(tipo_material, opcoes, area, os):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=area).pk
    # lista = [i.tb_tm_fc_cod for i in codigo_material_salvo]
    for opcao in opcoes:
        codigo_material_salvo = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                     tb_tm_fc_nome=tipo_material).first()
        if not codigo_material_salvo:
            opcao['invalido'] = True
            continue
        else:

            descricao_codigo = codigo_material_salvo.tb_tm_fc_cod
        codigomat = TbTipicosForcaRoscaEletroduto.objects.filter(
            tb_rosca_elet_tip_desc=opcao['value']).first().tb_rosca_elet_tip_identify
        if codigomat == 'E':
            codigomat = 'S'
        busca1 = TbMaterial.objects.filter(material_code__startswith=descricao_codigo)
        busca2 = busca1.filter(material_code__endswith=codigomat).first()
        if not busca2 and (descricao_codigo != 'JEBARDBO' and tipo_material != 'BUCHA ACABAMENTO'):
            opcao['invalido'] = True

    return opcoes


def funcao_verifica_roscas_caixa_disponiveis(opcoes, area, os):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=area).pk
    # lista = [i.tb_tm_fc_cod for i in codigo_material_salvo]
    for opcao in opcoes:
        codigo_prensa_cabo_caixa = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                        tb_tm_fc_nome='PRENSA CABO CAIXA').first().tb_tm_fc_cod
        codigo_prensa_cabo = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                  tb_tm_fc_nome='PRENSA CABO').first().tb_tm_fc_cod
        if codigo_prensa_cabo_caixa is None or codigo_prensa_cabo is None:
            opcao['invalido'] = True
            continue
        codigomat = TbTipicosForcaTipoRosca.objects.filter(
            tb_tipo_rosca_tip_desc=opcao['value']).first().tb_tipo_rosca_tip_identify
        if codigomat == 'M':
            busca1 = TbMaterial.objects.filter(material_code__startswith=codigo_prensa_cabo_caixa)
        else:
            busca1 = TbMaterial.objects.filter(material_code__startswith=codigo_prensa_cabo)
        busca2 = busca1.filter(material_code__endswith=codigomat).first()
        if not busca2 and codigomat != 'F':
            opcao['invalido'] = True

    return opcoes


def funcao_verifica_prensas_caixa_disponiveis(opcoes, area, os):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=area).pk
    # lista = [i.tb_tm_fc_cod for i in codigo_material_salvo]
    for opcao in opcoes:
        codigo_prensa_cabo_caixa = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                        tb_tm_fc_nome='PRENSA CABO CAIXA').first().tb_tm_fc_cod
        codigo_prensa_cabo = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=id_os, tb_tm_fc_area=id_area,
                                                                  tb_tm_fc_nome='PRENSA CABO').first().tb_tm_fc_cod
        if codigo_prensa_cabo_caixa is None or codigo_prensa_cabo is None:
            opcao['invalido'] = True
            continue
        codigomat = TbTipicosForcaTipoRosca.objects.filter(
            tb_tipo_rosca_tip_desc=opcao['value']).first().tb_tipo_rosca_tip_identify
        if codigomat == 'M':
            busca1 = TbMaterial.objects.filter(material_code__startswith=codigo_prensa_cabo_caixa)
        else:
            busca1 = TbMaterial.objects.filter(material_code__startswith=codigo_prensa_cabo)
        busca2 = busca1.filter(material_code__endswith=codigomat).first()
        if not busca2 and codigomat != 'S' and codigomat != 'F':
            opcao['invalido'] = True

    return opcoes


def funcao_verifica_conectores_disponiveis(opcoes, rosca):
    if rosca == 'E':
        opcoes[1]['invalido'] = True
        opcoes[2]['invalido'] = True
    else:
        opcoes[0]['invalido'] = True
    return opcoes


def funcao_verifica_conectores_disponiveis_ph2(opcoes, rosca):
    if rosca == 'E':
        opcoes[0]['invalido'] = True
        opcoes[1]['invalido'] = True
        opcoes[2]['invalido'] = True
    else:
        opcoes[3]['invalido'] = True
    return opcoes


def funcao_find_detalhe_tip_of_motor(id_eqp: TbEquipEletric):
    code_tip = ''
    qs_tipicos_forca_equip = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq=id_eqp)
    if qs_tipicos_forca_equip.exists():
        qs_tipicos_forca_equip = qs_tipicos_forca_equip.first()
        code_tip = qs_tipicos_forca_equip.tb_equipamento_tip_cod

    return code_tip


@shared_task(bind=True, name='eletrica.utils.export_template_cod_a1_mat')
def export_template_cod_a1_mat(self, os_num, debug=False):
    if not debug:
        progress = ProgressRecorder(export_template_cod_a1_mat)
        progress.set_progress(1, 2, 'Organizando os dados para a exportação!')
    ObjOs = TbOsProjeto.objects.get(tb_os_p_num=os_num)
    all_funcs_in_os = [ObjFuncOs.tb_fos_id_fg.tb_fg_nome for ObjFuncOs in TbFuncaoOs.objects.filter(tb_fos_id_os=ObjOs)]
    all_sinais_in_os = [ObjSinalOs.tb_sos_id_sinais.tb_sinais_nome for ObjSinalOs in
                        TbSinaisOs.objects.filter(tb_sos_id_os_p=ObjOs)]
    all_acessorios_in_os = [ObjAcessOs.tb_acess_os_id_acess.tb_acess_nome for ObjAcessOs in
                            TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=ObjOs)]
    wb = load_workbook(dir_template_cods_a1_mat)
    sheet = wb.active

    if not debug:
        progress.set_progress(2, 2, 'Preenchendo template')

    fill_values_template_cod_a1_mat(sheet, all_funcs_in_os, col_func_export_template_cods_a1_mat)
    fill_values_template_cod_a1_mat(sheet, all_sinais_in_os, col_sinal_export_template_cods_a1_mat)
    fill_values_template_cod_a1_mat(sheet, all_acessorios_in_os, col_acess_export_template_cods_a1_mat)
    tmp = create_path()
    path_save = os.path.join(tmp, f"template_coda1mat_{os_num}.xlsx")
    wb.save(path_save)
    return path_save


def fill_values_template_cod_a1_mat(sheet, list_values, col_use):
    for index, valuezada in enumerate(list_values):
        line_insert = line_start_export_template_cods_a1_mat + index
        sheet[f'{col_use}{line_insert}'].value = valuezada


def find_equips_in_painel(id_painel, id_cub=None, id_gav=None):
    """
    Função para encontrar paineis de um determinado alimentador, pode ser filtrado por cubiculos e gavetas
    :param id_painel: int() id de TbEquipElet filtrado por painel
    :param id_cub: int() id de TbCub
    :param id_gav: int() id de TBGav
    :return:
    """
    if id_gav:
        list_lig = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_painel, tb_lig_id_dest_gav=id_gav)
    elif id_cub:
        list_lig = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_painel, tb_lig_id_dest_gav__tb_gav_id_cub=id_cub)
    else:
        list_lig = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_painel)
    list_equips_in_painel = list()
    for equip in list_lig:
        string_equipamento = f'{equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo} -- {equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tag} -- {equip.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo}'
        if get_sinal_or_acess_lig(equip):
            string_equipamento += f'  --  {get_sinal_or_acess_lig(equip)}'
        let_gav_in_ligacao = True if equip.tb_lig_id_dest_gav else False
        list_equips_in_painel.append((string_equipamento, let_gav_in_ligacao))

    return list_equips_in_painel


def comparacao_calc_cabos_a1pro(os, area):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    lista_cargas = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os)]
    lista_funcoes = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo='ALIMENTACAO')]
    lista_fos = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_os=id_os, tb_fos_id_fg__in=lista_funcoes)]
    lista_lig = [celula.pk for celula in
                 TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_cargas, tb_lig_id_fos__in=lista_fos)]

    ########### EXTRACAO DADOS A1PRO ############
    dict_cabos_a1pro = {}
    for id_lig in lista_lig:

        ### busca tag ####
        tag_mot = TbLigacao.objects.get(pk=id_lig).tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        ### corrente ###
        try:
            corrente_mot = TbLigacao.objects.get(pk=id_lig).tb_lig_id_orig_eq_ele.tb_eq_ele_corrente
        except:
            corrente_mot = ''
        ### busca tipo de partida ####
        try:
            id_mot = TbLigacao.objects.get(pk=id_lig).tb_lig_id_orig_eq_ele.pk
            tipo_partida = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=id_mot).tb_info_motor_id_tp.tb_tp_tipo
        except:
            tipo_partida = ''
        ### distancia ####
        try:
            QsRotaPdms = TbRotaPdms.objects.get(tb_r_pdms_id_lig=id_lig)
            if QsRotaPdms.tb_r_pdms_dist_manual_checked == 1:
                distancia = QsRotaPdms.tb_r_pdms_dist_manual
            else:
                distancia = QsRotaPdms.tb_r_pdms_dist_rota
        except:
            distancia = ''

        ### seção do cabo ###
        try:
            id_rs = TbLigRegistrosSaida.objects.get(tb_lig_rs_id_lig=id_lig).tb_lig_rs_id_rs
            secao = TbCalcCabosRegistroSaida.objects.get(pk=id_rs).tb_calc_rs_sec_nom_cond
            secao = str(secao)
            quantidade_cond = TbCalcCabosRegistroSaida.objects.get(pk=id_rs).tb_calc_rs_numero_cond_calc
            if quantidade_cond != 1:
                secao = str(int(quantidade_cond)) + ' x ' + secao
        except:
            secao = ''
        dict_cabos_a1pro[tag_mot] = {'STATUS A1PRO': True, 'CORRENTE A1PRO': corrente_mot, 'DISTÂNCIA A1PRO': distancia,
                                     'TIPO PARTIDA A1PRO': tipo_partida, 'SECAO A1PRO': secao}

    ########### EXTRACAO DADOS CALC CABOS ############
    dict_calc_cabos = {}
    id_os = TbProjeto.objects.get(tb_proj_nome=os).pk
    QsListaCargas = [celula.tb_calculos_id_rs for celula in TbCalculos.objects.filter(tb_calculos_id_proj=id_os)]
    for QsCarga in QsListaCargas:
        tag_carga = QsCarga.tb_calc_rs_id_re.tb_calc_re_circuito
        corrente = QsCarga.tb_calc_rs_id_re.tb_calc_re_corrente
        distancia = QsCarga.tb_calc_rs_id_re.tb_calc_re_comprimento
        tipo_partida = QsCarga.tb_calc_rs_id_re.tb_calc_re_tipo_partida
        quantidade_cond = QsCarga.tb_calc_rs_numero_cond_calc
        secao = QsCarga.tb_calc_rs_sec_nom_cond
        quantidade_cond = int(quantidade_cond)
        secao = str(secao)
        if quantidade_cond != 1:
            secao = str(quantidade_cond) + ' x ' + secao
        dict_calc_cabos[tag_carga] = {'STATUS CALC CABOS': True, 'CORRENTE CALC CABOS': corrente,
                                      'DISTÂNCIA CALC CABOS': distancia, 'TIPO PARTIDA CALC CABOS': tipo_partida,
                                      'SECAO CALC CABOS': secao}

    ####### MESCLANDO OS 2 DICIONÁRIOS CONSTRÍDOS ########

    dicionario_mesclado = {}

    # Obtém todas as chaves únicas de ambos os dicionários
    todas_chaves = set(dict_cabos_a1pro.keys()).union(dict_calc_cabos.keys())

    for chave in todas_chaves:
        # Valores de ambos os dicionários (ou vazio, caso não exista a chave)
        valores_a1pro = dict_cabos_a1pro.get(chave, {'STATUS A1PRO': False, 'CORRENTE A1PRO': '', 'DISTÂNCIA A1PRO': '',
                                                     'TIPO PARTIDA A1PRO': '', 'SECAO A1PRO': ''})
        valores_calc_cabos = dict_calc_cabos.get(chave, {'STATUS CALC CABOS': False, 'CORRENTE CALC CABOS': '',
                                                         'DISTÂNCIA CALC CABOS': '', 'TIPO PARTIDA CALC CABOS': '',
                                                         'SECAO CALC CABOS': ''})

        # Inicializa o item combinado para a chave
        dicionario_mesclado[chave] = {
            **{'STATUS CALC CABOS': valores_calc_cabos.get('STATUS CALC CABOS', False),
               'CORRENTE CALC CABOS': valores_calc_cabos.get('CORRENTE CALC CABOS', ''),
               'DISTÂNCIA CALC CABOS': valores_calc_cabos.get('DISTÂNCIA CALC CABOS', ''),
               'TIPO PARTIDA CALC CABOS': valores_calc_cabos.get('TIPO PARTIDA CALC CABOS', ''),
               'SECAO CALC CABOS': valores_calc_cabos.get('SECAO CALC CABOS', '')},
            **{'STATUS A1PRO': valores_a1pro.get('STATUS A1PRO', False),
               'CORRENTE A1PRO': valores_a1pro.get('CORRENTE A1PRO', ''),
               'DISTÂNCIA A1PRO': valores_a1pro.get('DISTÂNCIA A1PRO', ''),
               'SECAO A1PRO': valores_a1pro.get('SECAO A1PRO', '')},
        }
    itens_ordenados = sorted(
        dicionario_mesclado.items(),
        key=lambda item: (
            0 if item[1]['STATUS CALC CABOS'] and item[1]['STATUS A1PRO'] else
            1 if item[1]['STATUS CALC CABOS'] and not item[1]['STATUS A1PRO'] else
            2 if not item[1]['STATUS CALC CABOS'] and item[1]['STATUS A1PRO'] else
            3
        )
    )

    # Reconstrói o dicionário ordenado
    dicionario_mesclado = dict(itens_ordenados)
    ############################################

    ###### COLUNA DAS DEMAIS DIFERENÇAS ########
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    for carga in dicionario_mesclado:
        if dicionario_mesclado[carga]['STATUS A1PRO'] == True and dicionario_mesclado[carga][
            'STATUS CALC CABOS'] == True:

            # -------------------
            lista_cargas = [celula.pk for celula in
                            TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=carga)]
            lista_funcoes = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo='ALIMENTACAO')]
            lista_fos = [celula.pk for celula in
                         TbFuncaoOs.objects.filter(tb_fos_id_os=id_os, tb_fos_id_fg__in=lista_funcoes)]
            id_lig = TbLigacao.objects.get(tb_lig_id_orig_eq_ele__in=lista_cargas,
                                           tb_lig_id_fos__in=lista_fos).pk
            id_lig_rs = TbLigRegistrosSaida.objects.get(tb_lig_rs_id_lig=id_lig).tb_lig_rs_id_rs

            QsA1Pro = TbCalcCabosRegistroSaida.objects.get(pk=id_lig_rs).tb_calc_rs_id_re
            # QsA1Pro = TbCalcCabosRegistroEntrada.objects.get(pk=saida_a1_pro_calc_cabos)
            QsCalcCabos = TbCalcCabosRegistroEntrada.objects.get(tb_calc_re_circuito=carga)

            # -------------------
            diferencas_add = []
            ###### maneira de instalar #######
            maneira_instalar_calc_cabos = QsCalcCabos.tb_calc_re_id_modo_inst
            maneira_instalar_a1pro = QsA1Pro.tb_calc_re_id_modo_inst
            if maneira_instalar_calc_cabos != maneira_instalar_a1pro:
                diferencas_add.append('instalação')
            ###### formacao #######
            maneira_instalar_calc_cabos = QsCalcCabos.tb_calc_re_id_sistema
            maneira_instalar_a1pro = QsA1Pro.tb_calc_re_id_sistema
            if maneira_instalar_calc_cabos != maneira_instalar_a1pro:
                diferencas_add.append('formação')
            ###### material cabo ########
            material_cabo_a1pro = QsA1Pro.tb_calc_re_material_condutor
            material_cabo_calc_cabos = QsCalcCabos.tb_calc_re_material_condutor
            if material_cabo_calc_cabos != material_cabo_a1pro:
                diferencas_add.append('mat. cabo')
            ###### temperatura ambiente #####
            temperatura_a1pro = QsA1Pro.tb_calc_re_id_temperatura
            temperatura_calc_cabos = QsCalcCabos.tb_calc_re_id_temperatura
            if temperatura_calc_cabos != temperatura_calc_cabos:
                diferencas_add.append('temperatura')
            # if fator_correcao_temperatura
            ###### material do condutor ######

            material_cabo_calc_cabos = QsCalcCabos.tb_calc_re_id_tipo_cabo
            material_cabo_a1pro = QsA1Pro.tb_calc_re_id_tipo_cabo
            if material_cabo_a1pro != material_cabo_calc_cabos:
                diferencas_add.append('mat. condutor')
            ###### tensão nominal ######
            tensao_a1pro = QsA1Pro.tb_calc_re_tensao
            tensao_calc_cabos = QsCalcCabos.tb_calc_re_tensao
            if tensao_calc_cabos != tensao_a1pro:
                diferencas_add.append('tensão')
            ###### corrente fator de potência #######
            fp_calc_cabos = QsA1Pro.tb_calc_re_fp
            fp_a1pro = QsCalcCabos.tb_calc_re_fp
            if fp_a1pro != fp_calc_cabos:
                diferencas_add.append('fp')
            ###### fator de agrupamento ########
            fa_a1pro = QsA1Pro.tb_calc_re_fator_agrup
            fa_calc_cabos = QsCalcCabos.tb_calc_re_fator_agrup
            if fa_a1pro != fa_calc_cabos:
                diferencas_add.append('fat. agrup.')
            ###### curto-circuito ######
            corrente_cc_a1pro = QsA1Pro.tb_calc_re_corrente_cc
            corrente_cc_calc_cabos = QsCalcCabos.tb_calc_re_corrente_cc
            if corrente_cc_a1pro != corrente_cc_calc_cabos:
                diferencas_add.append('corrente cc')
            ###### harmônicios ######
            harmonicos_a1pro = QsA1Pro.tb_calc_re_harmonico
            harmonicos_calc_cabos = QsCalcCabos.tb_calc_re_harmonico
            if harmonicos_calc_cabos != harmonicos_a1pro:
                diferencas_add.append('hormônicos')
            ###### seção mínima ######
            sec_min_a1pro = QsA1Pro.tb_calc_re_id_secao_minima
            sec_min_calc_cabos = QsCalcCabos.tb_calc_re_id_secao_minima
            if sec_min_calc_cabos != sec_min_a1pro:
                diferencas_add.append('seção min.')
            ###### seção máxima ######
            sec_max_a1pro = QsA1Pro.tb_calc_re_id_secao_maxima
            sec_max_calc_cabos = QsCalcCabos.tb_calc_re_id_secao_maxima
            if sec_max_calc_cabos != sec_max_a1pro:
                diferencas_add.append('seção max.')
            ###### queda de tensao admitida #####
            queda_tensao_orig_a1pro = QsA1Pro.tb_calc_re_queda_tensao_origem
            queda_tensao_orig_calc_cabos = QsCalcCabos.tb_calc_re_queda_tensao_origem
            queda_tensao_partida_a1pro = QsA1Pro.tb_calc_re_queda_tensao_partida
            queda_tensao_partida_calc_cabos = QsCalcCabos.tb_calc_re_queda_tensao_partida
            if queda_tensao_partida_calc_cabos != queda_tensao_partida_a1pro or queda_tensao_orig_calc_cabos != queda_tensao_orig_a1pro:
                diferencas_add.append('% tensão')
            #####################
            if len(diferencas_add) != 0:

                mensagem = ''
                for dif in diferencas_add:
                    mensagem = mensagem + dif + ', '
                mensagem = mensagem[:-2]
                diferencas_adicionais = '⚠️ - ' + mensagem
            else:
                diferencas_adicionais = ''
            dicionario_mesclado[carga]['DIFERENCAS ADICIONAIS'] = diferencas_adicionais
    return dicionario_mesclado


def select_last_rev_lista_cabos(obj_os: TbOsProjeto, obj_area: TbArea):
    """
    Função para selecionar a última revisão da lisa de cabos de uma determinada area e OS
    :param obj_area: TbArea -> objeto de area
    :param obj_os: TbOsProjeto -> objeto informando a OS
    :return: int() -> inteiro com a informação da ultima revisão
    """
    actual_rev = TbRevListaCabos.objects.filter(tb_rev_lc_id_area=obj_area, tb_rev_lc_id_os=obj_os)

    if actual_rev.exists():
        actual_rev = actual_rev.order_by("-tb_rev_lc_rev_consolidado")[
                         first_element_queryset].tb_rev_lc_rev_consolidado + 1
    else:
        actual_rev = 0

    return actual_rev


def tidy_up_tag_alimentado(dataframe_equip_ele):
    dataframe_equip_ele['tag_projeto'] = dataframe_equip_ele['tag_projeto'].apply(
        lambda x: x.strip() if isinstance(x, str) else x)
    # dataframe_equip_ele['tag_alimentador'] = dataframe_equip_ele['tag_alimentador'].apply(lambda x: x.strip() if isinstance(x, str) else x)
    return dataframe_equip_ele


def func_tag_to_numeral(tag_circuit_lig):
    numeral_resul = ''
    trecho = ''
    for c in tag_circuit_lig:
        if c not in ['.', ' ', '-', '_']:  # Aqui configura marcadores/separadores.
            trecho += c
        else:
            for c_trecho in trecho:
                if not c_trecho.isdigit():
                    trecho = ''
                    break
            numeral_resul += trecho
            trecho = ''
    for c_trecho in trecho:
        if not c_trecho.isdigit():
            trecho = ''
            break
    numeral_resul += trecho
    return numeral_resul


def func_compare_to_order(list_files, path_files):
    try:
        path_files_format = []
        for non_formated_file in list_files:
            path_files_format.append(non_formated_file[non_formated_file.rfind('\\') + 1:].replace('.xlsx', '.pdf'))
        if path_files[0].replace('.xlsx', '.pdf') not in path_files_format:
            path_files_format.insert(0, path_files[0].replace('.xlsx', '.pdf'))
        return path_files_format
    except Exception as e:
        print(e)


def create_path_to_dwg(base_directory: str, project_code: str, equipment_tag: str, *folders: str) -> str:
    """
    Gera um caminho completo para arquivo .dwg de forma generica.

    Args:
        base_directory: Diretorio base.
        project_code: Codigo do projeto.
        equipment_tag: Nome base do arquivo (sem extensao).
        *folders: Pastas opcionais entre project_code e arquivo final.

    Returns:
        Caminho normalizado para arquivo .dwg.

    Exemplo:
        create_path_to_dwg('C:/temp', 'PRJ-2026', 'Project-01', 'typesArchive')
        -> C:/temp/PRJ-2026/typesArchive/Project-01.dwg
    """
    clean_folders = [folder.strip() for folder in folders if folder and folder.strip()]
    filename = f"{equipment_tag}.dwg"
    full_path = os.path.normpath(os.path.join(base_directory, project_code, *clean_folders, filename))
    return full_path