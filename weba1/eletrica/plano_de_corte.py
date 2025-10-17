import json
from pyparsing import alphanums
from .defines import *
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .models import *
from a1hub.utils import create_path, zip_path
import pandas as pd
from time import sleep
import re
import numpy as np
import shutil
import openpyxl
from .defines import *
from openpyxl.styles import Border, Side, Font, Alignment, PatternFill
from materials.models import TbMaterial
from django.db.models import Q
from collections import Counter, defaultdict
from .utils_general import *
from math import ceil
from django.core.paginator import Paginator

def progress_celery(numerator, denominator, progress, info_for_progress, time_for_progress):
    if progress is not None:
        progress.set_progress(numerator, denominator, info_for_progress)
        sleep(time_for_progress)

@shared_task(bind=True, name='eletrica.plano_de_cortes.gerar_plano_cortes')
def gerar_plano_cortes(self, os_str, area_str, path_to_save,  debug=False):
    """
    Função principal que gera o plano de corte via celery.
    Args:
        os_str ⇾ Código da ordem de serviço. (Inteiro)
        area_str ⇾ Código de qual área. (String)
        path_to_save ⇾ Caminho temporário para salvar o arquivo zip. (String)
    Returns:
        zip_tmp_path ⇾ Caminho do arquivo zip gerado. (String)
    """
    if not debug:
        progress = ProgressRecorder(gerar_plano_cortes)
        progress.set_progress(1, 4, 'Verificando requisitos de geração.')
        sleep(3)
    else:
        progress = None
    maior_rev_consolidada = search_current_rev_pc(os_str, area_str)
    if maior_rev_consolidada is None:
        dict_plano_de_corte_rev0, info_record = func_create_plano_de_corte_rev0(os_str, area_str, progress)
        func_update_pc_in_db_rev0(dict_plano_de_corte_rev0, area_str, os_str)
    else:
        new_rev_coils, info_record, dict_map_id_lig = func_create_plano_de_corte_rev_plus(os_str, area_str, maior_rev_consolidada, progress)
        func_update_pc_in_db_rev_plus(new_rev_coils, os_str, area_str, maior_rev_consolidada, dict_map_id_lig, progress)

    df_pc_livres = func_create_df_pc(os_str, area_str, maior_rev_consolidada, progress)
    zip_tmp_path = func_df_to_excel_pc(df_pc_livres, path_to_save, progress, info_record, os_str, area_str)
    return zip_tmp_path


@shared_task(bind=True, name='eletrica.plano_de_cortes.gerar_plano_de_corte_to_excel')
def gerar_plano_de_corte_to_excel(self, os_str, area_str, current_rev, path_to_save,info_record, debug=False, canal='LIVRE'):

    if not debug:
        progress = ProgressRecorder(gerar_plano_cortes)
    else:
        progress = None

    df_pc_consolidado = func_create_df_pc(os_str, area_str, current_rev, progress, new_generate=False, canal=canal)
    zip_tmp_path = func_df_to_excel_pc(df_pc_consolidado, path_to_save, progress, info_record, os_str, area_str, canal=canal)

    return zip_tmp_path


def get_colors_cables_a1mat(code):
    """
    Busca a cor conforme o código do cabo
    """
    textos_entre_parenteses = ''
    try:
        df = pd.DataFrame([(i.material_long_desc)
                       for i in TbMaterial.objects.filter(material_code=code)])[0]
    except:
        return ''

    # Percorre as linhas do DataFrame
    for _, texto in df.iteritems():
        # Verifica se o texto contém 'VEIA COLORIDA' ou 'VEIAS COLORIDAS'
        if 'VEIA COLORIDA' in texto:
            # Busca o texto entre parênteses usando a expressão regular
            matches = re.findall(r'VEIA COLORIDA \((.*?)\)', texto)
            if not matches:
                matches = re.findall(r'VEIA COLORIDA  \((.*?)\)', texto)

            # Adiciona o texto encontrado ao conjunto
            textos_entre_parenteses = matches[0]

        elif 'VEIAS COLORIDAS' in texto:
            # Busca o texto entre parênteses usando a expressão regular
            matches = re.findall(r'VEIAS COLORIDAS \((.*?)\)', texto)
            if matches:
                # Adiciona o texto encontrado ao conjunto
                textos_entre_parenteses = matches[0]
        break

    if textos_entre_parenteses == '':
        return ''
    else:
        # Verificar se o texto contém "CONDUTOR EM"
        if re.search(r'\b\d+(?:\.\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*', textos_entre_parenteses):
            # Usa o primeiro padrão para remover "CONDUTOR EM"
            pattern = r'\b\d+(?:\.\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*'

        else:
            # Usa o segundo padrão para remover apenas "CONDUTOR"
            pattern = r'\b\d+(?:\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*'

        # Substituir os condutores por uma string vazia
        cleaned_text = re.sub(pattern, '', textos_entre_parenteses)
        cleaned_text = cleaned_text[1:] if cleaned_text[0] == ' ' else cleaned_text
        cleaned_text = cleaned_text.replace('AZUL CLARO', 'AZUL-CLARO')
        cleaned_text = cleaned_text.replace('AZUL-CLARA', 'AZUL-CLARO')
        cleaned_text = cleaned_text.replace('MARRON', 'MARROM')
        cleaned_text = cleaned_text.replace('VERMELHO', 'VERMELHA')
        cores = cleaned_text.split(',')

        # Substituir cada cor pela sua sigla no dicionário
        for i, cor in enumerate(cores):
            for c, sigla in dict_color_plan_corte.items():
                cor = cor.replace(c, sigla)
            cores[i] = cor.strip()

        # Une as cores novamente em uma única string usando ', ' como separador
        texto_formatado = ', '.join(cores)
        texto_formatado = texto_formatado.replace('E', 'e')

        return texto_formatado


def replace_all_special_caracteres_for_underscor(tag: str):
    """
    Função para substituir todos os especiais caracteres por _, recebe uma tag de um equipamento ou cabo e transforma
    para se padronizar e se conseguir fazer o track das revisões
    :param tag: str() -> TAG do cabo ou equipamento
    :return: str() -> string com os caracteres especiais substituidos.
    """
    return '_'.join(re.split(r'[^\w]+', tag))


def func_consolida_livres(request_consolida_bob_cabos):
    """
    Função que consolida a revisão que está no modo livre.
    """
    obj_os = TbOsProjeto.objects.get(tb_os_p_num=request_consolida_bob_cabos.COOKIES['OS'])
    obj_area = TbArea.objects.get(tb_area_nome=request_consolida_bob_cabos.COOKIES['Area'], tb_area_id_os_p=obj_os.pk)

    qs_maior_rev_consolidada = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=obj_area.pk,
                                                                 tb_plano_corte_status='CONSOLIDADO'
                                                                 ).order_by('-tb_plano_corte_rev_consolidado')
    if not qs_maior_rev_consolidada:
        maior_rev_consolidada = 0
    else:
        maior_rev_consolidada = qs_maior_rev_consolidada.first().tb_plano_corte_rev_consolidado + 1

    qs_plano_de_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=obj_area.pk,tb_plano_corte_status='LIVRE')

    for bob_livre in qs_plano_de_corte:
        qs_plano_de_corte_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=bob_livre)
        bob_livre.tb_plano_corte_status = 'CONSOLIDADO'
        bob_livre.tb_plano_corte_rev_consolidado = maior_rev_consolidada
        for cabos_livre in qs_plano_de_corte_cabos:
            cabos_livre.tb_plano_corte_cabos_status = 'CONSOLIDADO'
            cabos_livre.tb_plano_corte_cabos_rev_consolidado = maior_rev_consolidada
            cabos_livre.save()
        bob_livre.save()


def func_create_plano_de_corte_rev0(os_str, area_str, progress):
    """
    Função que cria a revisão zero das bobinas.
    Args:
        os_str ⇾ Código da ordem de serviço. (Inteiro)
        area_str ⇾ Código de qual área. (String)
    Returns:
        dict_plano_de_corte ⇾ Dicionário com todas as informações do plano de corte.
        info_record ⇾ Informações de problemas.
    """
    time_for_progress = 1
    info_for_progress = 'Pre-geração em andamento.'
    if progress is not None:
        progress.set_progress(2, 4, info_for_progress)
        sleep(time_for_progress)
    list_equip_sub_area = search_tags_equip_in_area(os_str, area_str)
    dict_equip_id = searh_id_equip(list_equip_sub_area, os_str)
    dict_equip_cabos_specs, dict_routes = func_searh_espec_cabos_equips_and_routes(dict_equip_id, os_str, area_str)
    if progress is not None:
        progress.set_progress(3, 4, info_for_progress)
        sleep(time_for_progress)
    list_df_cabos_specs, map_id_lig_tag = func_create_df_group_specs(dict_equip_cabos_specs)
    list_fab = func_search_fabricantes_bobinas_os(os_str)
    dict_bobinas_fab = func_search_bobinas_espec(list_fab)
    if progress is not None:
        progress.set_progress(4, 4, info_for_progress)
        sleep(time_for_progress)
    dict_plano_de_corte, info_record = func_create_bobinas_rev0(list_df_cabos_specs, dict_bobinas_fab, dict_routes, area_str, os_str, map_id_lig_tag, progress)
    return dict_plano_de_corte, info_record


def func_searh_espec_cabos_equips_and_routes(dict_equip_id, os_str, area_str, map_lig=False):
    """
    Função que relaciona os cabos e ligação de um equipamento.
    Args:
        dict_equip_id ⇾ Dicionario com as tags equipamentos versus id's. (Dict)
        os_str ⇾ Código da ordem de serviço. (String)
    Returns:
        dict_equip_cabos_specs ⇾ {TAG_EQUIP1: {TAG_CABO1: {SPEC1: VAL1, SPEC2: VAL2, ... }, TAG_CABO2: {... }, ..., TAG_EQUIP2: ... }}
        dict_cabos_rotas ⇾ {TAG_CABO1: ROTA1, ...}
    """
    os_id, area_id = search_id_area_os(os_str, area_str)
    dict_equip_cabos_specs = {}
    dict_all_routes = {}
    dict_map_id_lig = {}
    for tag_equip, id_equip in dict_equip_id.items():
        # Setado para encontrar ligação somente de alimentação e acessório.
        list_id_orig_lig = search_ligacao_with_id_equip(id_equip, os_id, [tipo_cabo_acess_ftag, tipo_cabo_ali_ftag]) # O atributo origem e destino em ligação está trocado.

        dict_equip_cabos_specs.update({tag_equip: {}})
        for obj_orig_lig in list_id_orig_lig:

            # Se os cabos não tiverem sido gerados, essas qs serão vazias.
            qs_lista_cabos_orig = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=obj_orig_lig)
            list_lista_cabos_tags = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=qs_lista_cabos_orig)

            for obj_tag_cabo in list_lista_cabos_tags:

                tag_cabo = obj_tag_cabo.tb_lc_tags_tag_cabo
                dict_route = search_route_cabo(os_id, area_id, obj_orig_lig, tag_cabo)
                dict_equip_cabos_specs[tag_equip].update({tag_cabo: {}})
                format_class_isol = func_fix_class_isol(obj_tag_cabo.tb_lc_tags_class_isol)
                if obj_tag_cabo.tb_lc_tags_isol not in [class_isol.tb_isol_material for class_isol in TbIsol.objects.all()]:
                    isol = func_search_class_isol(obj_orig_lig, format_class_isol)
                else:
                    isol = obj_tag_cabo.tb_lc_tags_isol

                dict_equip_cabos_specs[tag_equip][tag_cabo].update({STRING_PC_ISOLACAO: isol,
                                                                    STRING_PC_CLASSE_ISOLACAO: format_class_isol,
                                                                    STRING_PC_FORMACAO: obj_tag_cabo.tb_lc_tags_form_cabo,
                                                                    STRING_PC_TIPO_FORMACAO: format_type_cabo(obj_tag_cabo.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo),
                                                                    STRING_PC_SECAO: obj_tag_cabo.tb_lc_tags_sec_calc,
                                                                    STRING_PC_MATERIAL: find_code_a1mat_registered_in_general(os_str, obj_tag_cabo, obj_tag_cabo.tb_lc_tags_sec_calc, 'BOBINA'),
                                                                    INT_ID_LIGACAO: obj_orig_lig.pk})
                dict_all_routes.update(dict_route)

                if map_lig:
                    dict_map_id_lig.update({tag_cabo: obj_orig_lig})
    if map_lig:
        return dict_equip_cabos_specs, dict_all_routes, dict_map_id_lig
    else:
        return dict_equip_cabos_specs, dict_all_routes


def func_create_df_group_specs(dict_equip_cabos_specs):
    """
    Função que cria uma lista com dataframes que agrupa as especificações de cabos versus circuitos que possuem essas especificações.
    Args:
        dict_equip_cabos_specs ⇾ Dicionário que acumula os cabos, suas especificações e seus equipamentos correspondentes.
    Returns:
        list_df_especs ⇾ Lista de dicionário com todos os tipos de cabos agrupados for dicionário.
    """
    try:
        list_df_especs = []
        group_specs = defaultdict(list)
        map_id_lig_tag = {}
        for tag_equip in dict_equip_cabos_specs:
            for tag_cabo, especs in  dict_equip_cabos_specs[tag_equip].items():
                map_id_lig_tag.update({tag_cabo: especs['ID_LIGACAO']})
                del especs['ID_LIGACAO']
                specs_tuple = tuple(especs.items())
                group_specs[specs_tuple].append(tag_cabo)

        for especs, tag_cabos in group_specs.items():
            df = pd.DataFrame([dict(especs)]*len(tag_cabos), index=tag_cabos)
            list_df_especs.append(df)

        for df_specs in list_df_especs:
            for tag_cabo in df_specs.itertuples():
                for tag_equip in dict_equip_cabos_specs:
                    if tag_cabo.Index in list(dict_equip_cabos_specs[tag_equip].keys()):
                        df_specs.at[tag_cabo.Index, STRING_PC_EQUIPAMENTO] = tag_equip
                        break
        return list_df_especs, map_id_lig_tag
    except Exception as e:
        print(e)


def func_search_bobinas_espec(list_fab, new_rev=False):
    """
    Função que encontra todas as bobinas dos fabricantes desejados.
    Args:
        list_fab ⇾ Lista das strings dos fabricantes. (List)
    Returns:
        dict_all_bobinas ⇾ dicionário com todas as bobinas.
    """
    id_fab = [celula.pk for celula in TbFabricantesGeral.objects.filter(tb_fabg_nome__in=list_fab)]
    list_obj_bobinas = TbBobinas.objects.filter(tb_bobinas_id_fabg__in=id_fab)

    dict_all_bobinas = {}
    for i, spec_bobina in enumerate(list_obj_bobinas):
        isol = spec_bobina.tb_bobinas_id_isol.tb_isol_material
        clas_isol = f'{spec_bobina.tb_bobinas_id_class_isol.tb_list_ci_desc}'.replace("/1 ", "/1 ").replace(" kV", "").replace(" Kv", "").replace(" KV", "").replace(",", ".").replace("1,0", "1").replace("1.0", "1") + ' KV'
        sec = spec_bobina.tb_bobinas_id_sec.tb_sec_nc_mm2
        form = spec_bobina.tb_bobinas_formacao
        tipo_form = spec_bobina.tb_bobinas_tipo_formacao
        cod_mat = spec_bobina.tb_bobinas_coda1
        if new_rev:
            dict_all_bobinas.update({(isol, clas_isol, form, tipo_form, sec, cod_mat): {spec_bobina.tb_bobinas_id_fabg.tb_fabg_nome: spec_bobina.tb_bobinas_comprimento}})
        else:
            dict_all_bobinas.update({(isol, clas_isol, sec, form, tipo_form, cod_mat): {spec_bobina.tb_bobinas_id_fabg.tb_fabg_nome: spec_bobina.tb_bobinas_comprimento}})
    return dict_all_bobinas


def func_create_bobinas_rev0(list_df_cabos_specs, dict_bobinas_fab, dict_route, area_str, os_str, map_id_lig_tag, progress):
    """
    Função que cria o plano de corte.
    Args:
        list_df_cabos_specs ⇾ Lista de dataframe, onde cada dataframe tem o conjunto de cabos de mesmas espec.
        dict_bobinas_fab ⇾ Dicionário das bobinas fornecidas pelos fabricantes.
        dict_route ⇾ Dicionario com todas as rotas dos cabos.
        os_str ⇾ Código da ordem de serviço. (String)
    Returns:
        dict_all_plano_de_corte ⇾ Dicionário com t.odo plano de corte.
        info_record ⇾ Bobinas não encontradas.
    """
    num_bob = 0
    dict_spec_not_found = {}
    dict_equip_cabos_specs = {}
    dict_all_plano_de_corte = {}
    for i, df_cabos_specs in enumerate(list_df_cabos_specs):

        if progress is not None:
            progress = ProgressRecorder(gerar_plano_cortes)
            progress.set_progress(i, len(list_df_cabos_specs), f'Gerando specs de bobinas. ({i}/{len(list_df_cabos_specs)})...')
            sleep(0.1)

        bob_prop = tuple(df_cabos_specs.loc[df_cabos_specs.index[index_pc_espec], [STRING_PC_ISOLACAO, STRING_PC_CLASSE_ISOLACAO, STRING_PC_SECAO, STRING_PC_FORMACAO, STRING_PC_TIPO_FORMACAO, STRING_PC_MATERIAL]])
        bob_choose = dict_bobinas_fab.get(bob_prop, info_erro_miss_bob)

        id_lig_for_tipo_cabo = map_id_lig_tag[df_cabos_specs.index[0]]

        folga, id_folga = func_folga_tipo_cabo(os_str, id_lig_for_tipo_cabo)
        folga_calc = folga / 100  # A entrada é um valor de 1 a 100, por isso dividimos por 100.

        if bob_choose == info_erro_miss_bob:
            # Agrupar as especificações não encontradas
            if bob_prop not in dict_spec_not_found:
                dict_spec_not_found[bob_prop] = df_cabos_specs
            
            # Criar estrutura de equipamentos para a função func_adjust_info_record
            for idx, row in df_cabos_specs.iterrows():
                equip_name = row[STRING_PC_EQUIPAMENTO]
                if equip_name not in dict_equip_cabos_specs:
                    dict_equip_cabos_specs[equip_name] = {}
                dict_equip_cabos_specs[equip_name][idx] = row.to_dict()
            
            continue

        bob_fab = list(bob_choose.keys())[0]
        comp_max_bob = list(bob_choose.values())[0]
        sum_comp_cabo = 0
        num_bob += 1
        bobina_name = f'{area_str}-{num_bob:04d}'
        dict_bob = {bobina_name: {STRING_SPEC_COIL: bob_prop,
                                  STRING_PC_FABRICANTE: bob_fab,
                                  STRING_LISTA_CABOS: [],
                                  STRING_CORTE_TOTAL: sum_comp_cabo,
                                  STRING_FOLGA: folga,
                                   # 'ID_FOLGA': id_folga,
                                  INT_ID_LIGACAO: {}}}

        for tag_cabo_espec in df_cabos_specs.itertuples():

            comp_route = dict_route[tag_cabo_espec.Index]
            sum_comp_cabo += comp_route*(1 + folga_calc)

            if sum_comp_cabo < comp_max_bob:
                dict_bob[bobina_name][STRING_CORTE_TOTAL] = sum_comp_cabo
                dict_bob[bobina_name][STRING_LISTA_CABOS].append({tag_cabo_espec.Index: comp_route})
                dict_bob[bobina_name][INT_ID_LIGACAO].update({tag_cabo_espec.Index: map_id_lig_tag[tag_cabo_espec.Index]})
            else:
                dict_all_plano_de_corte.update(dict_bob)
                num_bob += 1
                sum_comp_cabo = comp_route*(1 + folga_calc)
                bobina_name = f'{area_str}-{num_bob:04d}'
                dict_bob = {bobina_name: {STRING_SPEC_COIL: bob_prop,
                                          STRING_PC_FABRICANTE: bob_fab,
                                          STRING_LISTA_CABOS: [{tag_cabo_espec.Index: comp_route}],
                                          STRING_CORTE_TOTAL: sum_comp_cabo,
                                          STRING_FOLGA: folga,
                                           # 'ID_FOLGA': id_folga,
                                          INT_ID_LIGACAO: {tag_cabo_espec.Index: map_id_lig_tag[tag_cabo_espec.Index]}}}
        dict_all_plano_de_corte.update(dict_bob)
    dict_all_plano_de_corte_ceil = func_ceil_all_dict_coil(dict_all_plano_de_corte)
    
    # Usar func_adjust_info_record para gerar o arquivo de informações estruturado
    info_record = func_adjust_info_record(dict_spec_not_found, dict_equip_cabos_specs)
    
    return dict_all_plano_de_corte_ceil, info_record


def func_search_fabricantes_bobinas_os(os_str):
    """
    Função que retorna os fabricantes cadastrados numa ordem de serviço.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
    Returns:
        [FABRICANTE 1, FABRICANTE 2, ...]
    """
    return [celula.tb_fab_os_id_fabg.tb_fabg_nome for celula in TbFabricantesOs.objects.filter(tb_fab_os_id_os=search_id_area_os(os_str))]


def func_folga_tipo_cabo(os_str, id_ligacao):
    """
    Função que pega a folga correta a partir do tipo de cabo. Como todos os circuitos de uma bobina tem o mesmo tipo de
    cabo, basta pegar o id da primeira linha.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        id_ligacao ⇾ Int do id do primeiro cabo do dataframe de cabos. (int)
    Returns:
        str_folga ⇾ Porcentagem da folga por tipo de cabo. (Float)
        id_folga ⇾ Int id da folga. (Int)
    """
    id_os = search_id_area_os(os_str)
    id_fos = TbLigacao.objects.filter(tb_lig_id=id_ligacao).first().tb_lig_id_fos
    id_fg = TbFuncaoOs.objects.filter(tb_fos_id=id_fos.pk, tb_fos_id_os=id_os).first().tb_fos_id_fg
    id_tc = TbFuncaoGeral.objects.filter(tb_fg_id=id_fg.pk).first().tb_fg_id_tc
    folga = TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=id_tc, tb_tc_f_id_os=id_os).first()
    if not folga:
        str_folga = 0
        id_folga = None
    else:
        str_folga = folga.tb_tc_f_folga
        id_folga = folga.pk
    return str_folga, id_folga


def func_update_pc_in_db_rev0(dict_bobinas, area_str, os_str):
    """
    Função que grava as informações do dicionário do plano de corte no banco de dados.
    Args:
        dict_bobinas ⇾ Dicionário com as informações do plano de corte.
        area_str ⇾ Código de qual área. (String)
        os_str ⇾ Código da ordem de serviço. (String)
    """
    func_delete_livre(area_str, os_str)
    obj_os, obj_area = search_obj_id_area_obj_os(os_str, area_str)
    for bob_num, bobina in dict_bobinas.items():

        obj_classe_isol = TbListClasseIsol.objects.get(tb_list_ci_desc__in=bobina[STRING_SPEC_COIL])
        obj_isol = TbIsol.objects.get(tb_isol_material__in=bobina[STRING_SPEC_COIL])
        obj_sec = TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2=bobina[STRING_SPEC_COIL][2])
        obj_fabricante_geral = TbFabricantesGeral.objects.get(tb_fabg_nome=bobina[STRING_PC_FABRICANTE])
        qs_bobina = TbBobinas.objects.filter(tb_bobinas_coda1__in=bobina[STRING_SPEC_COIL],
                                             tb_bobinas_id_fabg=obj_fabricante_geral.pk,
                                             tb_bobinas_tipo_formacao__in=bobina[STRING_SPEC_COIL]).first()

        TbPlanoDeCorteArea(tb_plano_corte_id_area=obj_area,
                           tb_plano_corte_bobina_name=bob_num,
                           tb_plano_corte_id_bobina=qs_bobina,
                           tb_plano_corte_disponibilidade='DISPONIVEL',
                           tb_plano_corte_id_class_isol=obj_classe_isol,
                           tb_plano_corte_id_isol=obj_isol,
                           tb_plano_corte_id_sec=obj_sec or 0,
                           tb_plano_corte_comprimento=bobina[STRING_CORTE_TOTAL],
                           tb_plano_corte_formacao=bobina[STRING_SPEC_COIL][3],
                           tb_plano_corte_rev=0,
                           tb_plano_corte_rev_consolidado=0,
                           tb_plano_corte_rev_consolidado_cliente=None,
                           tb_plano_corte_status='LIVRE'
                           ).save()

        qs_plano_de_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=obj_area,
                                                              tb_plano_corte_bobina_name=bob_num,
                                                              tb_plano_corte_id_bobina=qs_bobina,
                                                              tb_plano_corte_disponibilidade='DISPONIVEL',
                                                              tb_plano_corte_id_class_isol=obj_classe_isol,
                                                              tb_plano_corte_id_isol=obj_isol,
                                                              tb_plano_corte_id_sec=obj_sec,
                                                              tb_plano_corte_formacao=bobina[STRING_SPEC_COIL][3],
                                                              tb_plano_corte_rev=0,
                                                              tb_plano_corte_rev_consolidado=0,
                                                              tb_plano_corte_rev_consolidado_cliente=None,
                                                              tb_plano_corte_status='LIVRE'
                                                              ).first()

        for circuito_in_bobina in bobina[STRING_LISTA_CABOS]:

            TbPlanoDeCorteCabos(tb_plano_corte_cabos_id_bobina=qs_plano_de_corte,
                                tb_plano_corte_cabos_desc=list(circuito_in_bobina.keys())[0],
                                tb_plano_corte_cabos_desc_modif=replace_all_special_caracteres_for_underscor(list(circuito_in_bobina.keys())[0]),
                                tb_plano_corte_cabos_comp=list(circuito_in_bobina.values())[0],
                                tb_plano_corte_cabos_status='LIVRE',
                                tb_plano_corte_cabos_rev=0,
                                tb_plano_corte_cabos_rev_consolidado=0,
                                tb_plano_corte_cabos_rev_consolidado_cliente=None,
                                # tb_plano_corte_cabos_id_tc_f=TbTipoCaboFolga.objects.get(tb_tc_f_id=bobina['ID_FOLGA']),
                                tb_plano_corte_cabos_tc_f_folga=bobina[STRING_FOLGA],
                                tb_plano_corte_cabos_id_lig=bobina[INT_ID_LIGACAO][list(circuito_in_bobina.keys())[0]]
                                ).save()



def func_create_plano_de_corte_rev_plus(os_str, area_str, maior_rev_consolidada, progress):
    """
    Função que gera as bobinas em função de mudanças que ocorrem de uma revisão para outra.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código key do código da área. (String)
        maior_rev_consolidada ⇾ Valor inteiro da revisão. (Int)
    Returns:
        dict_new_rev_coils ⇾ Dicionário com as bobinas da revisão plus. (Dict)
        dict_spec_not_found ⇾ Dicionário com erros gerais.
    """
    time_for_progress = 1
    info_for_progress = 'Pre-geração em andamento.'
    progress_celery(2, 4, progress, info_for_progress, time_for_progress)
    id_os, id_area = search_id_area_os(os_str, area_str)
    dict_df_rev_current = func_create_df_group_specs_rev_current(id_area, maior_rev_consolidada)
    dict_df_rev_new, dict_map_id_lig, dict_equip_cabos_specs = func_create_df_group_specs_new_rev(os_str, area_str)
    dict_df_rev_new_verify, dict_spec_not_found = func_verify_existence_in_fab(os_str, dict_df_rev_new)
    info_record = func_adjust_info_record(dict_spec_not_found, dict_equip_cabos_specs)
    progress_celery(3, 4, progress, info_for_progress, time_for_progress)
    dict_new_rev_coils = func_create_bobinas_rev_plus(dict_df_rev_current, dict_df_rev_new_verify, dict_map_id_lig, os_str, area_str, progress)
    return dict_new_rev_coils, info_record, dict_map_id_lig


def func_create_df_group_specs_rev_current(id_area, maior_rev_consolidada):
    """
    Função que cria um dicionário de dataframes do plano de corte da maior revisão consolidada.
    Args:
        maior_rev_consolidada ⇾ Inteiro com o valor da maior revisão consolidada. (INT)
        id_area ⇾ Primary key do código da área. (INT)
    Returns:
        dict_df_specs_current ⇾ Lista de dataframes separado. (Dict)
        {(specs1): df1, ...}
    """
    dict_info_last_consolidada = func_searh_info_rev_current(id_area, maior_rev_consolidada)
    dict_specs_current = {}
    for bobina, list_cabos in dict_info_last_consolidada.items():
        obj_specs_bob = TbPlanoDeCorteArea.objects.get(tb_plano_corte_id=bobina[index_tuple_id_bob])
        isol = obj_specs_bob.tb_plano_corte_id_isol.tb_isol_material
        class_isol = obj_specs_bob.tb_plano_corte_id_class_isol.tb_list_ci_desc
        form = obj_specs_bob.tb_plano_corte_formacao
        tipo_form = obj_specs_bob.tb_plano_corte_id_bobina.tb_bobinas_tipo_formacao
        sec = obj_specs_bob.tb_plano_corte_id_sec.tb_sec_nc_mm2
        material = obj_specs_bob.tb_plano_corte_id_bobina.tb_bobinas_coda1
        specs = (isol, class_isol, form, tipo_form, sec, material)

        if specs not in dict_specs_current:
            dict_specs_current.update({specs:[]})

        for cabos in list_cabos:
            dict_specs_current[specs].append(cabos)

    dict_df_specs_current = {}
    for specs, list_cabos in dict_specs_current.items():
        dict_spec_cabos = {specs: []}
        list_tag_corte_cod = []
        for tuple_cabo in list_cabos:
            list_tag_corte_cod.append(tuple_cabo[index_tuple_id_cabo])
            list_tag_corte_cod.append(tuple_cabo[index_tuple_name_cabo])
            list_tag_corte_cod.append(TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=tuple_cabo[index_tuple_id_cabo]).tb_plano_corte_cabos_comp)
            list_tag_corte_cod.append(TbPlanoDeCorteArea.objects.get(tb_plano_corte_id=TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=tuple_cabo[index_tuple_id_cabo]).tb_plano_corte_cabos_id_bobina.pk).tb_plano_corte_bobina_name)
            dict_spec_cabos[specs].append(list_tag_corte_cod)
            list_tag_corte_cod = []
        dict_df_specs_current.update({specs: pd.DataFrame(dict_spec_cabos[specs], columns=['ID_CABO', 'TAG_CABO', 'CORTE', 'CODIGO_BOBINA'])})
    return dict_df_specs_current


def func_create_df_group_specs_new_rev(os_str, area_str):
    """
    Função que cria um dicionário de dataframes da próxima revisão.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código key do código da área. (String)
    Returns:
        dict_df_rev_new ⇾ Lista de dataframes. (Dict)
        {(specs1): df1, ...}
    """
    list_equip_sub_area = search_tags_equip_in_area(os_str, area_str)
    dict_equip_id = searh_id_equip(list_equip_sub_area, os_str)
    dict_equip_cabos_specs, dict_routes, dict_map_id_lig = func_searh_espec_cabos_equips_and_routes(dict_equip_id, os_str, area_str, True)
    list_df_cabos_specs, map_id_lig_tag = func_create_df_group_specs(dict_equip_cabos_specs)
    dict_df_rev_new = func_adjustment_for_compare(list_df_cabos_specs, dict_routes)
    return dict_df_rev_new, dict_map_id_lig, dict_equip_cabos_specs


def func_searh_info_rev_current(id_area, maior_rev_consolidada):
    """
    Função que acumula as informações do plano de corte da revisão atual.
    Args:
        id_area ⇾ Primary key do código da área. (INT)
        maior_rev_consolidada ⇾ Inteiro da maior revisão consolidada. (INT)
    Returns:
        {(nome bobina, id bobina): [(cabo 1, id 1), ...]}
    """
    list_obj_plano_de_corte_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=id_area,
                                                                     tb_plano_corte_rev_consolidado=maior_rev_consolidada,
                                                                     tb_plano_corte_status='CONSOLIDADO')
    dict_info_last_consolidada = {}
    for obj_pc in list_obj_plano_de_corte_area:
        nome_bobina = obj_pc.tb_plano_corte_bobina_name
        dict_info_bob = {(nome_bobina, obj_pc.pk): []}
        list_obj_pc_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_pc)
        for obj_pc_cabos in list_obj_pc_cabos:
            dict_info_bob[(nome_bobina, obj_pc.pk)].append((obj_pc_cabos.tb_plano_corte_cabos_desc, obj_pc_cabos.pk))
        dict_info_last_consolidada.update(dict_info_bob)
    return dict_info_last_consolidada


def func_adjustment_for_compare(list_df_cabos_specs, dict_routes):
    """
    Função que adequa a lista de dataframes para a etapa de comparação.
    Args:
        list_df_cabos_specs ⇾ Lista com dataframes por especificação de cabo.
    Returns:
        dict_df_rev_new ⇾ Dicionario de dataframes onde a chave é a espec.
    """
    dict_df_adjustment_all = {}
    dict_adjustment = {}
    for df_cabo_spec in list_df_cabos_specs:
        key_spec = tuple(df_cabo_spec.iloc[index_pc_espec])[:6] # Recorta o que interessa, que é o que define uma bobina.

        if key_spec not in dict_adjustment:
            dict_adjustment.update({key_spec: []})

        for tag_cabo, _ in df_cabo_spec.iterrows():
            dict_adjustment[key_spec].append([tag_cabo, dict_routes[tag_cabo]])

        dict_df_adjustment_all.update({key_spec: pd.DataFrame(dict_adjustment[key_spec], columns=['TAG_CABO', 'CORTE'])})
    return dict_df_adjustment_all


def func_create_bobinas_rev_plus(dict_df_rev_current, dict_df_rev_new_verify, dict_map_id_lig, os_str, area_str, progress):
    """
    Função que cria um dicionário com todas as bobinas da nova revisão.
    Args:
        dict_df_rev_current ⇾ Dicionário de dataframes com as bobinas atuais, separado por specs. (Dict)
        dict_df_rev_new_verify ⇾ Dicionário de dataframes com os cabos da nova revisão separados por specs. (Dict)
        dict_map_id_lig ⇾ Dicionário que mapeia cabo com o seu id de ligação. (Dict)
        os_str ⇾ String da ordem de serviço. (String)
    Returns:
        dict_coil_new_rev ⇾ Dicionário com as novas bobinas. (Dict)
    """
    # dict_map_bob_tag = func_map_df_current(dict_df_rev_current)
    dict_coils = {}
    for i, spec_key_new in enumerate(dict_df_rev_new_verify):
        if progress is not None:
            progress = ProgressRecorder(gerar_plano_cortes)
            progress.set_progress(i, len(dict_df_rev_new_verify), f'Gerando specs de bobinas. ({i}/{len(dict_df_rev_new_verify)}).')
            sleep(0.05)
        if spec_key_new in dict_df_rev_current:
            df_equals, df_new_includes, dict_coils = func_compare_current_with_new(dict_df_rev_current[spec_key_new], dict_df_rev_new_verify[spec_key_new])
            folga_change_bool, folga = func_verify_change_in_folga(df_new_includes, df_equals, dict_map_id_lig, os_str, area_str, spec_key_new)
            list_corte_equals, list_corte_diff = func_searh_dif_in_corte(df_equals)
            # dict_coils = func_insert_old_code_coil(df_equals)
            dict_coils = create_dict_coils_part1(spec_key_new, df_equals, list_corte_equals, folga, folga_change_bool, dict_coils)
            dict_coils = func_taper_coils(dict_coils, folga)
            dict_coils = create_dict_coils_part2(spec_key_new, df_equals, list_corte_diff, folga, dict_coils, folga)
            dict_coils = create_dict_coils_part3(df_new_includes, folga, dict_df_rev_current[spec_key_new].iloc[index_pc_espec].ID_CABO, dict_coils, dict_df_rev_new_verify)
        else:
            dict_coils = func_insert_new_spec(spec_key_new, dict_df_rev_new_verify, dict_coils, os_str, area_str, dict_map_id_lig)
    dict_coils = func_clear_dict_coil(dict_coils)
    return dict_coils


def func_verify_existence_in_fab(os_str, dict_df_rev_new):
    """
    Função que faz uma pre verificação se existe disponível no catálogo do fabricante se há as especificações desejadas.
    Args:
        os_str ⇾ Código da ordem de serviço. (Inteiro)
        dict_df_rev_new ⇾ Dicionario com dataframes. Chave é a espec, valor é o dataframe com os cabos da espec.
    """
    dict_df_rev_new_verify = {}
    dict_spec_not_found = {}
    dict_bobinas_fab = func_search_bobinas_espec(func_search_fabricantes_bobinas_os(os_str), True)
    for key_spec in dict_df_rev_new.keys():
        if key_spec in list(dict_bobinas_fab.keys()):
            dict_df_rev_new_verify.update({key_spec: dict_df_rev_new[key_spec]})
        else:
            dict_spec_not_found.update({key_spec: dict_df_rev_new[key_spec]})
    return dict_df_rev_new_verify, dict_spec_not_found


def func_map_df_current(dict_df_rev_current):
    """
    Função que mapeia para um dicionário as rotas atuais para cada circuito e gera o dataframe formatado para comparação
    direta com o dataframe da nova revisão.
    Args:
        dict_df_rev_current ⇾ Dicionário de dataframes. Chave é spec, valor é df com tag-cabo, corte e número bobina.
    Returns:
        dict_df_rev_current_for_compare ⇾ Dicionário de dataframes. Chave é spec, valor é dataframe com tag cabo e corte.
        dict_map_bob_tag ⇾ Dicionário que mapeia rotas dos circuitos.
    """
    dict_df_rev_current_for_compare = {}
    dict_map_bob_tag = {}
    for key_spec, df_pc_current in dict_df_rev_current.items():
        dict_df_rev_current_for_compare.update({key_spec: df_pc_current.drop(columns=['CODIGO_BOBINA'])})
        for line_cabo in df_pc_current.itertuples():
            if line_cabo.CODIGO_BOBINA not in dict_map_bob_tag:
                dict_map_bob_tag.update({line_cabo.CODIGO_BOBINA: [line_cabo.TAG_CABO]})
            else:
                dict_map_bob_tag[line_cabo.CODIGO_BOBINA].append(line_cabo.TAG_CABO)
    return dict_map_bob_tag, # dict_df_rev_current_for_compare


def func_compare_current_with_new(df_current_selected, df_new_selected):
    """
    Função que faz a comparação dos dataframes da revisão nova com a mais recente consolidada.
    Args:
        df_current_selected ⇾ Dataframe com os últimos cabos consolidados com os seus id's e corte.
        df_new_selected ⇾ mudanças prevista para a nova spec ou nova revisão, com os cabos e corte.
    Returns:
        df_equals ⇾ Dataframe com as informações que não mudaram.
        df_new_includes ⇾ Dataframe com novos cabos incluidos.
        df_excluded ⇾ Dataframe com cabos excluidos. (Ainda não foi implementado)
    """
    dict_coils = {}
    # AQUI É POSSÍVEL IMPLEMENTAR A UM FUNÇÃO QUE VAI SERVIR PARA INDICAR SE UMA BOBINA DEIXOU DE EXISTIR.
    df_current_sorted = df_current_selected.sort_values(by='TAG_CABO')
    df_new_sorted = df_new_selected.sort_values(by='TAG_CABO')
    df_tag_equals = pd.merge(df_current_sorted, df_new_sorted, how='inner', on=['TAG_CABO'], suffixes=('_OLD', '_NEW'))
    df_tag_news = df_new_sorted.merge(df_current_sorted['TAG_CABO'], how='left', on=['TAG_CABO'], indicator=True)
    df_tag_news = df_tag_news[df_tag_news['_merge'] == 'left_only'].drop(columns=['_merge'])

    try:
        if len(df_tag_equals) > 0:
            specs_obj_coil = func_search_obj_spec_coil_from_id_pc(df_tag_equals.iloc[index_pc_espec].ID_CABO)
            id_cabo = df_tag_equals.iloc[index_pc_espec].ID_CABO
            max_size_coil, size_corte_current = func_find_size_max_coil(id_cabo)
            for coil in df_tag_equals.itertuples():
                dict_coils.update({coil.CODIGO_BOBINA: {STRING_TAMANHO_TOTAL: max_size_coil,
                                                        STRING_CORTE_TOTAL: 0,
                                                        STRING_SPEC_COIL: specs_obj_coil,
                                                        STRING_LISTA_CABOS: {},
                                                        STRING_CHANGE_IN_CABOS: {},
                                                        STRING_CHANGES_BOBINA: None,
                                                        STRING_FOLGA: 0
                                                        }})
    except Exception as e:
        print(e)
    return df_tag_equals, df_tag_news, dict_coils


def func_verify_change_in_folga(df_new_includes, df_equals, dict_map_id_lig, os_str, area_str, spec_key_new):
    """
    Basta verificar apenas um cabo do dataframe para saber se a folga mudou para esse tipo de spec de bobina. Caso todos
    os cabos tenham mudado é necessário ENCONTRAR ALGUMA FORMA DE PEGAR A NOVA FOLGA.
    Args:
        info_circ ⇾ Linha do dataframe com informações. (Dtype)
    Returns:
        folga_change ⇾ Booleano que indica mudança na folga. (Bool)
    """
    try:
        os_id, area_id = search_id_area_os(os_str, area_str)
        folga_change = False
        if not df_equals.empty:
            info_circ_current = df_equals.iloc[index_pc_espec]
            id_fg = TbFuncaoOs.objects.get(tb_fos_id=TbLigacao.objects.get(tb_lig_id=dict_map_id_lig[info_circ_current.TAG_CABO].pk).tb_lig_id_fos.pk).tb_fos_id_fg
            id_tc_f = TbTipoCaboFuncao.objects.get(tb_tc_f_id=TbFuncaoGeral.objects.get(tb_fg_id=id_fg.pk).tb_fg_id_tc.pk)
            new_folga = TbTipoCaboFolga.objects.get(tb_tc_f_id_tc=id_tc_f.pk, tb_tc_f_id_os=os_id).tb_tc_f_folga
            current_folga = TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=info_circ_current.ID_CABO).tb_plano_corte_cabos_tc_f_folga
        else:
            info_circ_new = df_new_includes.iloc[index_pc_espec]
            id_coil_fab = func_search_id_coil(spec_key_new)
            current_folga = func_search_folga_current(id_coil_fab, os_str, area_str)
            new_folga = func_search_folga_new(os_id, dict_map_id_lig, info_circ_new.TAG_CABO)
        if current_folga != new_folga:
            folga_change = True
        return folga_change, new_folga
    except Exception as e:
        print(e)


def func_delete_livre(area_str, os_str):
    """
    Função que deleta os registros não consolidados da área.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
    """
    obj_os = TbOsProjeto.objects.get(tb_os_p_num=os_str)
    obj_area = TbArea.objects.get(tb_area_id_os_p=obj_os, tb_area_nome=area_str)
    qs_plano_de_corte_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=obj_area.pk, tb_plano_corte_status='LIVRE')
    for bobina in qs_plano_de_corte_area:
        bobina.delete()


def func_searh_dif_in_corte(df_equals):
    """
    Função que acumula quais cabos tem modificação no corte e não tem.
    Args:
        df_equals ⇾ Dataframe com cabos de mesma spec de bobina.
    Returns:
        list_equal ⇾ Lista com os cabos que não mudou o corte. (List)
        list_dif ⇾ Lista com os cabos que houve mudança no corte. (List)
    """
    list_corte_equal = []
    list_corte_dif = []
    if len(df_equals) > 0:
        for old_and_new in df_equals.itertuples():
            if old_and_new.CORTE_OLD == old_and_new.CORTE_NEW:
                list_corte_equal.append(old_and_new.TAG_CABO)
            else:
                list_corte_dif.append(old_and_new.TAG_CABO)
    return list_corte_equal, list_corte_dif


def func_create_df_pc(os_str, area_str, current_rev, progress,  new_generate=True, canal='LIVRE'):
    """
    Função que constrói um dataframe para exportação Excel da revisão mais atual consolidada ou livre, se for após a
    geração.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
        current_rev ⇾ Inteiro da revisão maior consolidada. (Int)
    Returns:
        df_pc_for_excel ⇾ Dataframe para exportação Excel.
    """
    try:
        os_id, area_id = search_id_area_os(os_str, area_str)
        # Define como consolidado e livre
        status_alvo = 'CONSOLIDADO' if str(canal).upper() == 'CONSOLIDADO' else 'LIVRE'
    
        if status_alvo == 'LIVRE':
            rev_para_busca = (current_rev + 1) if current_rev is not None else 0
        else:
            rev_para_busca = current_rev if current_rev is not None else 0

        list_obj_pc_coil = TbPlanoDeCorteArea.objects.filter(
            tb_plano_corte_id_area=area_id,
            tb_plano_corte_rev_consolidado=rev_para_busca,
            tb_plano_corte_status=status_alvo
        )
        # dict_coil = {}
        list_specs = []
        for i, obj_coil in enumerate(list_obj_pc_coil):
            if progress is not None:
                progress.set_progress(i, len(list_obj_pc_coil), f'Preparando para exportação. ({i if i < len(list_obj_pc_coil) else len(list_obj_pc_coil)}/{len(list_obj_pc_coil)})...')
                sleep(0.1)

            any_last_id_lig = type_isol = insulation_class = construction = section = veias = cod_mat = ''
            coil_name = obj_coil.tb_plano_corte_bobina_name
            list_obj_pc_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_coil)
            comp_coil_sem_folga = sum(cel.tb_plano_corte_cabos_comp for cel in list_obj_pc_cabos)
            list_specs += [[coil_name, '', '', '', '', '', '', '', '', '', '', '', True]]
            for obj_cabos in list_obj_pc_cabos:
                circuit_tag = obj_cabos.tb_plano_corte_cabos_desc
                type_isol = obj_coil.tb_plano_corte_id_isol.tb_isol_material
                insulation_class = obj_coil.tb_plano_corte_id_class_isol.tb_list_ci_desc
                construction = obj_coil.tb_plano_corte_formacao
                section = obj_coil.tb_plano_corte_id_sec.tb_sec_nc_mm2
                obj_lig = func_find_obj_lig_orig(os_id, circuit_tag)
                from_orig = obj_lig.tb_lig_id_dest_eq_ele.tb_eq_ele_tag
                comp = obj_cabos.tb_plano_corte_cabos_comp
                obj_pc_to_obj_lista_tags = func_adjust_object_tag(circuit_tag, os_str, area_str)
                if obj_pc_to_obj_lista_tags:
                    cod_mat = find_code_a1mat_registered(os_str, obj_pc_to_obj_lista_tags, section, 'BOBINA')
                else:
                    cod_mat = ''
                note = ''
                veias = get_colors_cables_a1mat(cod_mat)
                rev = rev_para_busca
                list_specs.append([coil_name, circuit_tag, type_isol, insulation_class, construction, section, veias, cod_mat, from_orig, comp, note, rev, False])
                any_last_id_lig = obj_lig.pk # Tanto faz o ID, pois todos os ids de ligação vão apontar para mesma folga.
            list_specs.append([coil_name, 'FOLGA', type_isol, insulation_class, construction, section, veias, cod_mat, 'FOLGA', int(obj_coil.tb_plano_corte_comprimento - comp_coil_sem_folga), f'{int(func_folga_tipo_cabo(os_str, any_last_id_lig)[0])}%', rev, False])
            list_specs.append(['', '', '', '', '', '', '', '', 'TOTAL', int(obj_coil.tb_plano_corte_comprimento), '', '', False])
            list_specs.append(['', '', '', '', '', '', '', '', '', '', '', '', False])

            # dict_coil.update({coil_name: list_specs})
        df_pc_for_excel = pd.DataFrame(list_specs, columns=['COIL','CIRCUIT_TAG', 'TYPE', 'INSULATION_CLASS', 'CONSTRUCTION', 'SECTION', 'VEIAS', 'CODE', 'FROM', 'COMP', 'NOTE', 'REV', 'COLOR'])
        return df_pc_for_excel
    except Exception as e:
        print(e)

def func_df_to_excel_pc(df_consolidado, path_to_save, progress, info_record, os_str, area_str, canal='LIVRE'):
    """
    Função que a partir de um dataframe do plano de corte, gera um Excel no template padrão.
    """
    try:
        rev = search_current_rev_pc(os_str, area_str)
        if isinstance(path_to_save, list):
            path_to_save = str(path_to_save[0]) if path_to_save else ""
        
        temp = create_path()

        # Caminho do template excel
        pasta_atual = r"C:\A1Fer\htdocs\a1ferramentas\templates\eletrica\template_plano_de_corte.xlsx"

        # Nome do arquivo conforme tipo (CONSOLIDADOE E LIVRE)
        sufixo = 'CONSOLIDADO' if str(canal).upper() == 'CONSOLIDADO' else 'LIVRE'
        # prox_rev = (rev + 1) if sufixo == 'LIVRE' else (rev if rev is not None else 0)
        if sufixo == 'LIVRE':
            prox_rev = 0 if rev is None else rev + 1
        else:
            prox_rev = 0 if rev is None else rev
        excel_new_file = os.path.join(path_to_save, f'plano_de_corte_{sufixo}_Rev{prox_rev}.xlsx')

        # Copia o arquivo template para a nova pasta
        shutil.copy(pasta_atual, excel_new_file)
        borda_preta = Border(
        left=Side(border_style='thin', color='000000'),
        right=Side(border_style='thin', color='000000'),
        top=Side(border_style='thin', color='000000'),
        bottom=Side(border_style='thin', color='000000'))

        borda_pretaColunas = Border(
        left=Side(border_style='thin', color='000000'),
        right=Side(border_style='thin', color='000000'),
        top=Side(border_style='thin', color='000000'),)


        wb = openpyxl.load_workbook(excel_new_file)
        ws = wb.active
        ws.sheet_view.showGridLines = False
        start_row = 13
        df_pc = df_consolidado
        start_col = 2
        final_col = 13
        highlight_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")


        for row_idx, row in enumerate(df_pc.itertuples(index=False), start=start_row + 1):

            if progress is not None:
                progress.set_progress(row_idx, len(df_pc) + 10, f'Gerando Excel. ({row_idx}/{len(df_pc) + 10})')

            is_alert = row[-1]

            for col_idx, value in enumerate(row, start=start_col):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)

                if is_alert:
                    cell.border = borda_pretaColunas
                    cell.border = Border(left=Side(border_style=None), right=Side(border_style=None), top=Side(border_style='thin', color='000000'), bottom=Side(border_style=None))
                    if col_idx != start_col:
                        cell.border = Border(left=Side(border_style=None), right=Side(border_style=None), top=Side(border_style='thin', color='000000'), bottom=Side(border_style=None))
                        ws.cell(row=row_idx, column=final_col).border = Border(left=Side(border_style=None), right=Side(border_style='thin', color='000000'), top=Side(border_style='thin', color='000000'), bottom=Side(border_style=None))
                    else:
                        cell.border = Border(left=Side(border_style='thin', color='000000'), right=Side(border_style=None), top=Side(border_style='thin', color='000000'), bottom=Side(border_style=None))

                    cell.fill = highlight_fill
                    cell.font = Font(name='Tahoma', size=9, bold=True)
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    ws.cell(row=row_idx -1 , column=col_idx).border = Border(left=Side(border_style=None), right=Side(border_style=None),
                            top=Side(border_style=None), bottom=Side(border_style=None))

                    if col_idx < 10:

                        ws.cell(row=row_idx - 2, column=col_idx).border = Border(left=Side(border_style=None),
                                                                                 right=Side(border_style=None),
                                                                                 top=Side(border_style=None),
                                                                                 bottom=Side(border_style=None))
                        ws.cell(row=row_idx - 2, column=10).font = Font(name='Tahoma', size=9, bold=True)
                        ws.cell(row=row_idx - 2, column=11).font = Font(name='Tahoma', size=9, bold=True)


                if not is_alert:
                    cell.border = borda_preta
                    cell.font = Font(name='Tahoma', size=9, bold=False)
                    cell.alignment = Alignment(horizontal='center', vertical='center')

        if 'row_idx' in locals():
            last_row = row_idx - 1

            for col in range(start_col, final_col + 1):
                ws.cell(row=last_row, column=col).border = Border(left=Side(border_style=None),
                                                                  right=Side(border_style=None),
                                                                  top=Side(border_style=None),
                                                                  bottom=Side(border_style=None))

                ws.cell(row=last_row + 1, column=col).border = Border(left=Side(border_style=None),
                                                                      right=Side(border_style=None),
                                                                      top=Side(border_style=None),
                                                                      bottom=Side(border_style=None))

                if col >= 10:
                    ws.cell(row=last_row, column=col).border = Border(
                        left=Side(border_style='thin', color='000000'),
                        right=Side(border_style='thin', color='000000'),
                        top=Side(border_style='thin', color='000000'),
                        bottom=Side(border_style='thin', color='000000')
                    )
                    ws.cell(row=last_row, column=10).font = Font(name='Tahoma', size=9, bold=True)
                    ws.cell(row=last_row, column=11
                            ).font = Font(name='Tahoma', size=9, bold=True)
        ws.delete_rows(13)
        ws.delete_cols(14)
        wb.save(excel_new_file)
        sleep(5)
        
        # Verifica se o arquivo info_record existe e move para o path_to_save
        if info_record:
            # Garantir que info_record é uma string
            if isinstance(info_record, list):
                info_record = str(info_record[0]) if info_record else ""
            
            if os.path.exists(info_record):
                # Move o arquivo para o destino do .ZIP
                destination_file = os.path.join(path_to_save, 'info_record.txt')
                shutil.move(info_record, destination_file)
                print(f'Arquivo info_record.txt movido para: {destination_file}')
            else:
                print('Arquivo info_record.txt não encontrado ou não foi criado.')
                
        zip_tmp_path = zip_path(path_to_save)
        # df_ws = os.path.join(excel_new_file)
        # return df_ws
        return zip_tmp_path
    except Exception as e:
        print(e)

def func_adjust_object_tag(circuit_tag, os_str, area_str):
    """
    Função que pega o objeto correto para filtrar na tabela tb_lista_cabos_tags.
    Args:
        circuit_tag ⇾ Tag de interesse. (String)
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
    Returns:
    """
    list_obj_lig_in_area = search_id_lig_in_area(os_str, area_str)
    list_obj_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=list_obj_lig_in_area)
    obj_circuit_tag = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=list_obj_lista_cabos, tb_lc_tags_tag_cabo=circuit_tag).first()
    return obj_circuit_tag


def func_search_obj_spec_coil_from_id_pc(id_cabo_pc):
    """
    Função que pega as propriedades da bobina do plano de corte.
    Args:
        id_cabo ⇾ Id do plano de cortes cabos. (Int)
    """
    obj_area = TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=id_cabo_pc).tb_plano_corte_cabos_id_bobina
    obj_bobina = obj_area.tb_plano_corte_id_bobina
    isol = obj_bobina.tb_bobinas_id_isol.tb_isol_material
    clas_isol = obj_bobina.tb_bobinas_id_class_isol.tb_list_ci_desc
    form = obj_bobina.tb_bobinas_formacao
    tipo_form = obj_bobina.tb_bobinas_tipo_formacao
    sec = obj_bobina.tb_bobinas_id_sec.tb_sec_nc_mm2
    coda1 = obj_bobina.tb_bobinas_coda1
    specs_obj_coil = {STRING_PC_ISOLACAO: isol,
                      STRING_PC_CLASSE_ISOLACAO: clas_isol,
                      STRING_PC_FORMACAO: form,
                      STRING_PC_TIPO_FORMACAO: tipo_form,
                      STRING_PC_SECAO: sec,
                      STRING_PC_MATERIAL: coda1,
                      STRING_PC_FABRICANTE: obj_bobina.tb_bobinas_id_fabg.tb_fabg_nome}
    return specs_obj_coil


def create_dict_coils_part1(spec_key_new, df_equals, list_corte_equal, folga, folga_change_bool, dict_coils):
    """
    Primeira etapa da criação de bobinas rev plus.


    Cria-se um dicionário de bobinas com os cabos que não mudaram o corte, ajustando o corte caso um cabo tenha sido
    retirado. Recalcula os tamanhos caso a folga tenha mudado.
    Args:
        df_equals ⇾ Dataframe com todos os cabos se se repetiram para nova revisão. (Df)
        list_tag_equals ⇾ Lista com cabos que não mudou o corte. (list)
        folga ⇾ Folga associada ao tipo de cabo. (Int)
        folga_change_bool ⇾ Booleano que determina.
    Returns:
        dict_coil_p1 ⇾ Dicionário com a nova relação de bobinas. (Dict)
    Obs:
        Se nao mudou a folga, basta repetir as bobinas com os seus respetivos circuitos, e depois disso, tentar inserir o
        novo em algum já existente. Se não couber, criar uma bobina na sequência numérica.
    """
    if len(df_equals) > 0:
        specs_obj_coil = func_search_obj_spec_coil_from_id_pc(df_equals.iloc[index_pc_espec].ID_CABO)
    else:
        id_coil_fab = func_search_id_coil(spec_key_new)
        specs_obj_coil = func_create_dict_spec_from_id_coil(id_coil_fab)

    dict_coil_p1 = dict_coils
    if folga_change_bool:
        dict_coil_p1 = func_recalculate_coil_folga(df_equals, list_corte_equal, folga, specs_obj_coil)
    else:
        for circ_tag in list_corte_equal:
            id_cabo = df_equals[df_equals['TAG_CABO'] == circ_tag].ID_CABO.iloc[0]
            codigo_bobina = df_equals[df_equals['TAG_CABO'] == circ_tag].CODIGO_BOBINA.iloc[0]
            max_size_coil, size_corte_current = func_find_size_max_coil(id_cabo)
            size_corte = df_equals[df_equals['TAG_CABO'] == circ_tag].CORTE_OLD.iloc[0]*(1 + folga/100)
            # Automaticamente vai levar em conta o novo tamanho de bobina, caso seja mudado.
            if codigo_bobina not in dict_coil_p1:
                dict_coil_p1.update({codigo_bobina: {STRING_TAMANHO_TOTAL: max_size_coil,
                                                     STRING_CORTE_TOTAL: size_corte,
                                                     STRING_SPEC_COIL: specs_obj_coil,
                                                     STRING_LISTA_CABOS: {circ_tag: df_equals[df_equals['TAG_CABO'] == circ_tag].CORTE_OLD.iloc[0]},
                                                     STRING_CHANGE_IN_CABOS: {circ_tag: False},
                                                     STRING_CHANGES_BOBINA: False,
                                                     STRING_FOLGA: folga}})
            else:
                dict_coil_p1[codigo_bobina][STRING_CORTE_TOTAL] += size_corte
                dict_coil_p1[codigo_bobina][STRING_LISTA_CABOS].update({circ_tag: df_equals[df_equals['TAG_CABO'] == circ_tag].CORTE_OLD.iloc[0]})  # Pegar da coluna OLD ou NEW dá no mesmo, pois em list_tag_equals temos apenas os cabos que não mudaram o corte.
                dict_coil_p1[codigo_bobina][STRING_CHANGE_IN_CABOS].update({circ_tag: False})
    return dict_coil_p1


def func_find_size_max_coil(id_cabo):
    """
    Função que retorna o tamanho máximo disponibilizado por uma bobina e o corte atual.
    Args:
        id_cabo ⇾ Id do plano de cortes cabos. (Int)
    Returns:
        max_size_coil ⇾ Tamanho máximo da bobina. (float)
        size_corte_current ⇾ Corte atual. (float)
    """
    obj_pc_area = TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=id_cabo).tb_plano_corte_cabos_id_bobina
    id_coil_catalogo = obj_pc_area.tb_plano_corte_id_bobina
    size_corte_current = obj_pc_area.tb_plano_corte_comprimento
    max_size_coil = TbBobinas.objects.get(tb_bobinas_id=id_coil_catalogo.pk).tb_bobinas_comprimento
    return  max_size_coil, size_corte_current


def func_recalculate_coil_folga(df_equals, list_tag_equals, folga_int, specs_obj_coil):
    """
    Função que recalcula as bobinas levando em conta a nova folga.
    Args:
        df_equals ⇾ Dataframe com todos os cabos se se repetiram para nova revisão. (Df)
        list_tag_equals ⇾ Lista com cabos que não mudou o corte. (list)
        folga_int ⇾ Folga associada ao tipo de cabo. (Int)
        specs_obj_coil ⇾ Dicionário com as especificações da bobina. (Dict)
    Returns:
        dict_coil_p1 ⇾ Dicionário com a nova relação de bobinas. (Dict)
    Obs:
        Se True, houve modificação, se false, não houve e se None, nao existia.
    """
    dict_coil_recalculate = {}
    for coil in df_equals['CODIGO_BOBINA'].unique():
        df_coil = df_equals[df_equals['CODIGO_BOBINA'] == coil]
        current_coil = coil
        if df_coil.TAG_CABO.iloc[0] in list_tag_equals:
            max_size_coil, size_corte_current = func_find_size_max_coil(df_coil.ID_CABO.iloc[0])
            dict_coil_recalculate.update({current_coil: {STRING_TAMANHO_TOTAL: max_size_coil,
                                                         STRING_CORTE_TOTAL: 0,
                                                         STRING_SPEC_COIL: specs_obj_coil,
                                                         STRING_LISTA_CABOS: {},
                                                         STRING_CHANGE_IN_CABOS: {},
                                                         STRING_CHANGES_BOBINA: True,
                                                         STRING_FOLGA: folga_int}})
            sum_corte = 0
            for cabo_in_coil in df_coil.itertuples():
                sum_corte += cabo_in_coil.CORTE_OLD*(1 + folga_int/100)

                if sum_corte < max_size_coil:
                    dict_coil_recalculate[current_coil][STRING_CORTE_TOTAL] = sum_corte
                    dict_coil_recalculate[current_coil][STRING_LISTA_CABOS].update({cabo_in_coil.TAG_CABO: cabo_in_coil.CORTE_OLD})  # Pegar da coluna OLD ou NEW dá no mesmo, pois em list_tag_equals temos apenas os cabos que não mudaram o corte.
                    if current_coil != coil:
                        dict_coil_recalculate[current_coil][STRING_CHANGE_IN_CABOS].update({cabo_in_coil.TAG_CABO: None})
                    else:
                        dict_coil_recalculate[current_coil][STRING_CHANGE_IN_CABOS].update({cabo_in_coil.TAG_CABO: False})
                else:
                    sum_corte = cabo_in_coil.CORTE_NEW*(1 + folga_int/100)
                    current_coil = func_create_new_cod_coil(df_coil.ID_CABO.iloc[0], dict_coil_recalculate)
                    dict_coil_recalculate.update({current_coil: {STRING_TAMANHO_TOTAL: max_size_coil,
                                                                 STRING_CORTE_TOTAL: sum_corte,
                                                                 STRING_SPEC_COIL: specs_obj_coil,
                                                                 STRING_LISTA_CABOS: {cabo_in_coil.TAG_CABO: cabo_in_coil.CORTE_OLD},
                                                                 STRING_CHANGE_IN_CABOS: {cabo_in_coil.TAG_CABO: None},
                                                                 STRING_CHANGES_BOBINA: None,
                                                                 STRING_FOLGA: folga_int}})
    return dict_coil_recalculate


def func_create_new_cod_coil(id_cabo, dict_coil):
    """
    Função que cria novo código de bobina a partir dos que já existem na área e ordem de serviço. Encontra o maior
    valor e incrementa um.
    Args:
        id_cabo ⇾ Id do cabo da bobina. (Int)
        dict_coil ⇾ Dicionario com as bobinas que já foram incluidas e/ou geradas.
    Returns:
        new_cod_coil ⇾ Novo código para bobina. (Str)
    """
    id_pc_area = TbPlanoDeCorteCabos.objects.get(tb_plano_corte_cabos_id=id_cabo).tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_area.pk
    obj_area = TbArea.objects.get(tb_area_id=id_pc_area)
    rev_current = search_current_rev_pc(str(obj_area.tb_area_id_os_p.tb_os_p_num), obj_area.tb_area_nome)
    list_obj_pc_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=id_pc_area,
                                                         tb_plano_corte_rev=rev_current,
                                                         tb_plano_corte_status='CONSOLIDADO')
    maior_code_int = max([int(cod.tb_plano_corte_bobina_name[cod.tb_plano_corte_bobina_name.find('-') + 1:]) for cod in list_obj_pc_area] + [int(tag_coil[tag_coil.find('-') + 1:]) for tag_coil in dict_coil.keys()])
    return f'{obj_area.tb_area_nome}-{maior_code_int + 1:04d}'


def create_dict_coils_part2(spec_key_new, df_equals, list_corte_dif, folga_int, dict_coil, folga):
    """
    Segunda etapa da criação de bobinas rev plus.


    Função que encontra nova bobina para cabos que mudaram o corte para os circuitos que não mudaram.
    Obs:
        Para o caso em que o novo corte e folga aumentaram tanto o comprimento do cabo, vai dar erro. É necessário tratar
        essa condição, não deixando o segundo for começar caso
    """
    if len(df_equals) > 0:
        any_id = df_equals.iloc[index_pc_espec].ID_CABO
        specs_obj_coil = func_search_obj_spec_coil_from_id_pc(any_id)
    else:
        id_coil_fab = func_search_id_coil(spec_key_new)
        specs_obj_coil = func_create_dict_spec_from_id_coil(id_coil_fab)

    cabos_not_inserted = []
    # Nessa etapa, tentamos incluir os circuitos que mudaram nas bobinas que já existem.
    for circ_tag in list_corte_dif:
        for coil, specs in dict_coil.items():
            max_size_coil, size_corte_current  = specs[STRING_TAMANHO_TOTAL], specs[STRING_CORTE_TOTAL]
            corte_new =  df_equals[df_equals['TAG_CABO'] == circ_tag].CORTE_NEW.iloc[0]
            possible_new_corte = size_corte_current + corte_new*(1 + folga_int/100)
            if possible_new_corte < max_size_coil:
                dict_coil[coil][STRING_LISTA_CABOS].update({circ_tag: corte_new})
                dict_coil[coil][STRING_CORTE_TOTAL] = possible_new_corte
                dict_coil[coil][STRING_CHANGE_IN_CABOS].update({circ_tag: True})
                dict_coil[coil][STRING_CHANGES_BOBINA] = True
                break
        else:
            cabos_not_inserted.append(circ_tag)

    # Caso não tenha sido possível incluir, precisamos criar bobinas para os casos de cortes diferentes.
    if cabos_not_inserted:
        max_size_coil, size_corte_current = func_find_size_max_coil(any_id) # Não entra aqui se len(df_equals) == 0.
        new_code_coil = func_create_new_cod_coil(any_id, dict_coil)
        dict_coil.update({new_code_coil: {STRING_TAMANHO_TOTAL: max_size_coil,
                                          STRING_CORTE_TOTAL: 0,
                                          STRING_SPEC_COIL: specs_obj_coil,
                                          STRING_LISTA_CABOS: {},
                                          STRING_CHANGE_IN_CABOS: {},
                                          STRING_CHANGES_BOBINA: True,
                                          STRING_FOLGA: folga}})
        for circ_tag in cabos_not_inserted:
            id_cabo = df_equals[df_equals['TAG_CABO'] == circ_tag].ID_CABO.iloc[0]
            corte_new = df_equals[df_equals['TAG_CABO'] == circ_tag].CORTE_NEW.iloc[0]
            sum_curte = dict_coil[new_code_coil][STRING_CORTE_TOTAL] + corte_new * (1 + folga_int / 100)
            if sum_curte < max_size_coil:
                dict_coil[new_code_coil][STRING_CORTE_TOTAL] = sum_curte
                dict_coil[new_code_coil][STRING_LISTA_CABOS].update({circ_tag: corte_new})
                dict_coil[new_code_coil][STRING_CHANGE_IN_CABOS].update({circ_tag: True})
            else:
                new_code_coil = func_create_new_cod_coil(id_cabo, dict_coil)
                dict_coil.update({new_code_coil: {STRING_TAMANHO_TOTAL: max_size_coil,
                                                  STRING_CORTE_TOTAL: corte_new * (1 + folga_int / 100),
                                                  STRING_SPEC_COIL: specs_obj_coil,
                                                  STRING_LISTA_CABOS: {circ_tag: corte_new},
                                                  STRING_CHANGE_IN_CABOS: {circ_tag: True},
                                                  STRING_CHANGES_BOBINA: True,
                                                  STRING_FOLGA: folga}})
    return dict_coil


def func_taper_coils(dict_coil, folga):
    """
    Função que afunila os circuitos para os menores valores de código de bobina.
    Args:
        dict_coil ⇾ Dicionário com as bobinas new rev. (Dict)
        folga ⇾ Porcentagem da folga p/ o tipo de cabo. (Int)
    Returns:
        dict_coil ⇾ Dicionário afunilado. (Dict)
    """
    coil_name_sorted = sorted(dict_coil)
    modif_exist = False
    assist_modif_exist = False
    init = True
    while modif_exist or init is True:
        for i_r in range(len(coil_name_sorted) - 1, 0, -1):
            dict_lista_cabos = dict_coil[coil_name_sorted[i_r]][STRING_LISTA_CABOS]
            for i in range(i_r):
                list_tags_changes = {}
                tamanho_coil = dict_coil[coil_name_sorted[i]][STRING_TAMANHO_TOTAL]
                for circuit_tag, corte in dict_lista_cabos.items():
                    current_curte = dict_coil[coil_name_sorted[i]][STRING_CORTE_TOTAL]
                    possible_new_corte = current_curte + corte*(1 + folga/100)
                    if possible_new_corte < tamanho_coil:
                        modif_exist = True
                        assist_modif_exist = True
                        dict_coil[coil_name_sorted[i]][STRING_LISTA_CABOS].update({circuit_tag: corte})
                        dict_coil[coil_name_sorted[i]][STRING_CORTE_TOTAL] = possible_new_corte
                        dict_coil[coil_name_sorted[i]][STRING_CHANGES_BOBINA] = True
                        dict_coil[coil_name_sorted[i]][STRING_CHANGE_IN_CABOS].update({circuit_tag: True})
                        list_tags_changes.update({circuit_tag: corte*(1 + folga/100)})
                else:
                    if not assist_modif_exist:
                        modif_exist = False
                for tag_change, corte in list_tags_changes.items():
                    dict_coil[coil_name_sorted[i_r]][STRING_CHANGES_BOBINA] = True
                    dict_coil[coil_name_sorted[i_r]][STRING_CORTE_TOTAL] -= corte
                    del dict_coil[coil_name_sorted[i_r]][STRING_LISTA_CABOS][tag_change]
                    del dict_coil[coil_name_sorted[i_r]][STRING_CHANGE_IN_CABOS][tag_change]
        init = False
        assist_modif_exist = False
    return dict_coil


def create_dict_coils_part3(df_new_includes, folga, id_any_cabo_in_coil, dict_coil, dict_df_rev_new_verify):
    """
    Terceira etapa da criação de bobinas rev plus.


    Aqui, cabos que não existiam na revisão anterior e são de uma spec que na revisão anterior já existia, são incluídos
    nas bobinas existentes ou é gerado um novo código de bobina para tal.
    Args:
        df_new_includes ⇾ Dataframe com os cabos incluídos. (Df)
        folga ⇾ Porcentagem da folga p/ o tipo de cabo. (Int)
    Returns:
        dict_coil ⇾ Dicionário afunilado. (Dict)
    """
    specs_obj_coil = func_search_obj_spec_coil_from_id_pc(id_any_cabo_in_coil)
    max_size_coil, size_corte_current = func_find_size_max_coil(id_any_cabo_in_coil)

    for new_cabo in df_new_includes.itertuples():
        for coil, infos in dict_coil.items():
            possible_new_corte_total = new_cabo.CORTE*(1 + folga/100) + infos[STRING_CORTE_TOTAL]
            if infos[STRING_TAMANHO_TOTAL] > possible_new_corte_total:
                infos[STRING_CORTE_TOTAL] = possible_new_corte_total
                infos[STRING_CHANGES_BOBINA] = True
                dict_coil[coil][STRING_CHANGE_IN_CABOS].update({new_cabo.TAG_CABO: True})
                dict_coil[coil][STRING_LISTA_CABOS].update({new_cabo.TAG_CABO: new_cabo.CORTE})
                break
        else:
            new_coil_code = func_create_new_cod_coil(id_any_cabo_in_coil, dict_coil)
            dict_coil.update({new_coil_code: {STRING_TAMANHO_TOTAL: max_size_coil,
                                              STRING_CORTE_TOTAL: new_cabo.CORTE*(1 + folga/100),
                                              STRING_SPEC_COIL: specs_obj_coil,
                                              STRING_LISTA_CABOS: {new_cabo.TAG_CABO: new_cabo.CORTE},
                                              STRING_CHANGE_IN_CABOS: {new_cabo.TAG_CABO: None},
                                              STRING_CHANGES_BOBINA: None,
                                              STRING_FOLGA: folga}})
    return dict_coil


def func_search_class_isol(obj_lig, clas_isol):
    """
    Função para ajustar problema de nomeclatura da lista de cabos. Tende a funcionar porque a isolação não é encontrada de
    primeira em tb_isol, implica em média tensão.
    """
    id_list_class_isol = TbListClasseIsol.objects.get(tb_list_ci_desc=clas_isol).tb_list_ci_id
    isol = TbClasseIsol.objects.filter(tb_ci_id_list=id_list_class_isol,tb_ci_type=nivel_tensao_mt)
    if isol:
        isol = TbClasseIsolIsol.objects.get(tb_ci_iso_id_fos=obj_lig.tb_lig_id_fos, tb_ci_iso_id_ci__in=isol).tb_ci_iso_id_iso.tb_isol_material
    return isol


def func_insert_new_spec(spec_key, dict_df_tags, dict_coil, os_str, area_str, dict_map_id_lig):
    """
    Função que gera as bobinas de nova espec, ou seja, specs que ainda não existia na revisão anterior.
    Args:
        spec_key ⇾ Tupla/chave com as especs da bobina. (Tuple)
        dict_df_tags ⇾ Dicionário de dataframes com o dataframe de interesse da espec em spec_key. (Dict)
        dict_coil ⇾ Dicionário com as bobinas geradas até o momento. (Dict)
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
        dict_map_id_lig ⇾ Dicionário com as ligações mapeadas para as tags de cabos. (Dict)
    """
    specs_obj_coil, max_size_coil = func_search_obj_spec_coil_from_specs(spec_key, os_str)
    any_id_lig = dict_map_id_lig[dict_df_tags[spec_key].TAG_CABO[index_pc_espec]]
    folga = func_search_folga_in_new_spec(any_id_lig, os_str)/100
    new_coil_code = func_create_new_cod_coil_for_new_spec(os_str, area_str, dict_coil)
    dict_coil.update({new_coil_code: {STRING_TAMANHO_TOTAL: max_size_coil,
                                      STRING_CORTE_TOTAL: 0,
                                      STRING_SPEC_COIL: specs_obj_coil,
                                      STRING_LISTA_CABOS: {},
                                      STRING_CHANGE_IN_CABOS: {},
                                      STRING_CHANGES_BOBINA: True,
                                      STRING_FOLGA: folga}})

    for new_spec_tag in dict_df_tags[spec_key].itertuples():
        corte = dict_coil[new_coil_code][STRING_CORTE_TOTAL] + new_spec_tag.CORTE*(1 + folga)
        if corte < max_size_coil:
            dict_coil[new_coil_code][STRING_CORTE_TOTAL] = corte
            dict_coil[new_coil_code][STRING_LISTA_CABOS].update({new_spec_tag.TAG_CABO: new_spec_tag.CORTE})
            dict_coil[new_coil_code][STRING_CHANGE_IN_CABOS].update({new_spec_tag.TAG_CABO: True})
        else:
            new_coil_code = func_create_new_cod_coil_for_new_spec(os_str, area_str, dict_coil)
            dict_coil.update({new_coil_code: {STRING_TAMANHO_TOTAL: max_size_coil,
                                              STRING_CORTE_TOTAL: new_spec_tag.CORTE*(1 + folga),
                                              STRING_SPEC_COIL: specs_obj_coil,
                                              STRING_LISTA_CABOS: {new_spec_tag.TAG_CABO: new_spec_tag.CORTE},
                                              STRING_CHANGE_IN_CABOS: {new_spec_tag.TAG_CABO: True},
                                              STRING_CHANGES_BOBINA: True,
                                              STRING_FOLGA: folga}})
    return dict_coil


def func_search_obj_spec_coil_from_specs(spec_key_new, os_str):
    """
    Função que busca o primeiro fabricante que encontrar que está cadastrada na ordem de serviço com base na espec requerida.
    Args:
        spec_key_new ⇾ tupla com as especificações. (Tuple)
        os_str ⇾ String do código da ordem de serviço. (String)
    Returns:
        specs_obj_coil ⇾ Tupla com as especificações da bobina. (Tuple)
    """
    list_id_fab_os = [fab.pk for fab in TbFabricantesGeral.objects.filter(tb_fabg_nome__in=func_search_fabricantes_bobinas_os(os_str))]
    coil_chosen = TbBobinas.objects.filter(tb_bobinas_coda1__in=spec_key_new, tb_bobinas_tipo_formacao__in=spec_key_new, tb_bobinas_id_fabg__in=list_id_fab_os).first()
    isol = coil_chosen.tb_bobinas_id_isol.tb_isol_material
    clas_isol = coil_chosen.tb_bobinas_id_class_isol.tb_list_ci_desc
    form = coil_chosen.tb_bobinas_formacao
    tipo_form = coil_chosen.tb_bobinas_tipo_formacao
    sec = coil_chosen.tb_bobinas_id_sec.tb_sec_nc_mm2
    coda1 = coil_chosen.tb_bobinas_coda1
    max_size_coil = coil_chosen.tb_bobinas_comprimento
    specs_obj_coil = {STRING_PC_ISOLACAO: isol,
                      STRING_PC_CLASSE_ISOLACAO: clas_isol,
                      STRING_PC_FORMACAO: form,
                      STRING_PC_TIPO_FORMACAO: tipo_form,
                      STRING_PC_SECAO: sec,
                      STRING_PC_MATERIAL: coda1,
                      STRING_PC_FABRICANTE: coil_chosen.tb_bobinas_id_fabg.tb_fabg_nome}
    return specs_obj_coil, max_size_coil


def func_create_new_cod_coil_for_new_spec(os_str, area_str, dict_coil):
    """
    Função que cria um novo código para caso de nova espec de bobina.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
        dict_coil ⇾ Dicionário resultante atual de bobinas. (Dict)
    """
    os_id, area_id = search_id_area_os(os_str, area_str)
    obj_area = TbArea.objects.get(tb_area_id=area_id)
    rev_current = search_current_rev_pc(os_str, obj_area.tb_area_nome)
    list_obj_pc_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id,
                                                         tb_plano_corte_rev=rev_current,
                                                         tb_plano_corte_status='CONSOLIDADO')
    maior_code_int = max([int(cod.tb_plano_corte_bobina_name[cod.tb_plano_corte_bobina_name.find('-') + 1:]) for cod in list_obj_pc_area] + [int(tag_coil[tag_coil.find('-') + 1:]) for tag_coil in dict_coil.keys()])
    return f'{obj_area.tb_area_nome}-{maior_code_int + 1:04d}'


def func_search_folga_in_new_spec(any_id_lig, os_str):
    """
    Função que busca a folga para um tipo de cabo que ainda não havia sido gerada na revisão anterior.
    Args:
        any_id_lig ⇾ Um id qualquer do dataframe para achar o tipo de cabo. (Int)
         os_str ⇾ Código da ordem de serviço. (String)
    Returns:
        folga ⇾ Inteiro de zero a cém para ponderar tamanho total ou folga. (Int)
    """
    obj_tipo_cabo_funcao = TbLigacao.objects.get(tb_lig_id=any_id_lig.pk).tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc
    obj_tipo_cabo_folga = TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=obj_tipo_cabo_funcao.pk, tb_tc_f_id_os=search_id_area_os(os_str)).first()
    if not obj_tipo_cabo_folga:
        folga = 0
    else:
        folga = obj_tipo_cabo_folga.tb_tc_f_folga
    return folga


def func_update_pc_in_db_rev_plus(new_rev_coils, os_str, area_str, maior_rev_consolidada, dict_map_id_lig, progress):
    """
    Função que salve a nova revisão no banco de dados.
    Args:
        new_rev_coils ⇾ Dicionário com todas as novas bobinas ajustadas, modificadas ou criadas da nova revisão; (Dict)
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
        maior_rev_consolidada ⇾ Valor da maior revisão consolidada. (Int)
        dict_map_id_lig ⇾ Dicionário com as ligações mapeadas por tag. (Com os devidos filtros)
    """
    try:
        time_for_progress = 0.001
        count = 0
        func_delete_livre(area_str, os_str)
        obj_os, obj_area = search_obj_id_area_obj_os(os_str, area_str)
        for name_coil, info_coil in new_rev_coils.items():
            if progress is not None:
                progress.set_progress(count, len(new_rev_coils), f'Salvando no banco. ({count}/{len(new_rev_coils)})')
                count += 1
                sleep(time_for_progress)
            dict_obj_coil = func_create_dict_coil_for_register(info_coil[STRING_SPEC_COIL])
            # any_tag_in_coil = list(info_coil[STRING_LISTA_CABOS].keys())[first_element_list]
            last_rev_in_coil = func_find_last_change_in_rev(maior_rev_consolidada, os_str, area_str, name_coil, dict_obj_coil)
            par_pc_area = {'tb_plano_corte_id_area': obj_area,
                           'tb_plano_corte_bobina_name': name_coil,
                           'tb_plano_corte_id_bobina': dict_obj_coil[STRING_PC_COIL_FABRICANTE],
                           'tb_plano_corte_disponibilidade': 'DISPONIVEL',
                           'tb_plano_corte_id_class_isol': dict_obj_coil[STRING_PC_CLASSE_ISOLACAO],
                           'tb_plano_corte_id_isol': dict_obj_coil[STRING_PC_ISOLACAO],
                           'tb_plano_corte_id_sec': dict_obj_coil[STRING_PC_SECAO] or 0,
                           'tb_plano_corte_comprimento': info_coil[STRING_CORTE_TOTAL],
                           'tb_plano_corte_formacao': dict_obj_coil[STRING_PC_FORMACAO],
                           'tb_plano_corte_rev': maior_rev_consolidada + 1 if info_coil[STRING_CHANGES_BOBINA] is True else last_rev_in_coil,
                           'tb_plano_corte_rev_consolidado': maior_rev_consolidada + 1,
                           'tb_plano_corte_rev_consolidado_cliente': None,
                           'tb_plano_corte_status': 'LIVRE'}
            obj_pc_area = TbPlanoDeCorteArea(**par_pc_area)
            obj_pc_area.save()
            for circuit_in_coil in info_coil[STRING_LISTA_CABOS]:
                last_rev_in_cabo = func_find_last_change_in_rev(maior_rev_consolidada, os_str, area_str, name_coil, dict_obj_coil, circuit_in_coil)
                par_pc_cabos = {'tb_plano_corte_cabos_id_bobina': obj_pc_area,
                                'tb_plano_corte_cabos_desc': circuit_in_coil,
                                'tb_plano_corte_cabos_desc_modif': replace_all_special_caracteres_for_underscor(circuit_in_coil),
                                'tb_plano_corte_cabos_comp': info_coil[STRING_LISTA_CABOS][circuit_in_coil],
                                'tb_plano_corte_cabos_rev': maior_rev_consolidada + 1 if info_coil[STRING_CHANGE_IN_CABOS][circuit_in_coil] is True else last_rev_in_cabo,
                                'tb_plano_corte_cabos_rev_consolidado': maior_rev_consolidada + 1,
                                'tb_plano_corte_cabos_rev_consolidado_cliente': None,
                                'tb_plano_corte_cabos_tc_f_folga': info_coil[STRING_FOLGA],
                                'tb_plano_corte_cabos_id_lig': dict_map_id_lig[circuit_in_coil].pk,
                                'tb_plano_corte_cabos_status': 'LIVRE'}
                obj_pc_cabos = TbPlanoDeCorteCabos(**par_pc_cabos)
                obj_pc_cabos.save()
    except Exception as e:
        print(e)

def func_create_dict_coil_for_register(dict_spec_coil):
    """
    Dicionário de objetos necessários para criação do registro da bobina no banco de dados.
    Args:
        dict_spec_coil ⇾ Dicionário com as specs.
    Returns:
        dict_obj_spec_coil ⇾ Dicionário com os objetos
    """
    obj_bobinas = TbBobinas.objects.get(tb_bobinas_coda1=dict_spec_coil[STRING_PC_MATERIAL],
                                        tb_bobinas_id_fabg__tb_fabg_desc=dict_spec_coil[STRING_PC_FABRICANTE],
                                        tb_bobinas_tipo_formacao=dict_spec_coil[STRING_PC_TIPO_FORMACAO])
    obj_isol = TbIsol.objects.get(tb_isol_material=dict_spec_coil[STRING_PC_ISOLACAO])
    obj_class_isol = TbListClasseIsol.objects.get(tb_list_ci_desc=dict_spec_coil[STRING_PC_CLASSE_ISOLACAO])
    str_formacao = obj_bobinas.tb_bobinas_formacao
    obj_secao = TbSecaoNominalCabos.objects.get(tb_sec_nc_mm2=dict_spec_coil[STRING_PC_SECAO])
    dict_obj_spec_coil = {STRING_PC_COIL_FABRICANTE: obj_bobinas,
                          STRING_PC_ISOLACAO: obj_isol,
                          STRING_PC_CLASSE_ISOLACAO: obj_class_isol,
                          STRING_PC_FORMACAO: str_formacao,
                          STRING_PC_SECAO: obj_secao}
    return dict_obj_spec_coil


def func_clear_dict_coil(dict_coils):
    """
    Função que exclui as bobinas que não possuem mais cabos e arredonda valor do corte.
    Args:
        dict_coils ⇾ Dicionário com bobinas rev plus. (Dict)
    Returns:
        dict_coil_clear ⇾ Dicionário sem as bobinas
    """
    dict_coil_clear = {}
    for code_coil, infos in dict_coils.items():
        if infos[STRING_LISTA_CABOS]:
            infos[STRING_CORTE_TOTAL] = ceil(infos[STRING_CORTE_TOTAL])
            dict_coil_clear.update({code_coil: infos})
    return dict_coil_clear


def func_find_last_change_in_rev(maior_rev_consolidada, os_str, area_str, name_coil, dict_obj_coil, cabo=''):
    """
    Função que encontra a última revisão do cabo ou bobina.
    Args:
        maior_rev_consolidada ⇾ Valor da maior revisão consolidada. (Int)
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código da área. (String)
        name_coil ⇾ código da bobina. (String)
        dict_obj_coil ⇾ Dicionário dos objetos relacionados a bobina. (Obj)
        cabo ⇾ Tag/cabo incluso na bobina. (String)
    Returns:
        last_rev_coil ⇾ Valor da última revisão. (Int)
    """
    os_id, area_id = search_id_area_os(os_str, area_str)
    obj_pc_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id,
                                                    tb_plano_corte_bobina_name=name_coil,
                                                    tb_plano_corte_id_bobina=dict_obj_coil[STRING_PC_COIL_FABRICANTE].pk,
                                                    tb_plano_corte_id_class_isol=dict_obj_coil[STRING_PC_CLASSE_ISOLACAO].pk,
                                                    tb_plano_corte_id_isol=dict_obj_coil[STRING_PC_ISOLACAO],
                                                    tb_plano_corte_id_sec=dict_obj_coil[STRING_PC_SECAO],
                                                    tb_plano_corte_formacao=dict_obj_coil[STRING_PC_FORMACAO],
                                                    tb_plano_corte_rev_consolidado=maior_rev_consolidada).order_by('-tb_plano_corte_rev').first()
    if obj_pc_area:
        last_rev_coil = obj_pc_area.tb_plano_corte_rev
    else:
        last_rev_coil = maior_rev_consolidada
    if cabo and obj_pc_area:
        obj_pc_cabo = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_pc_area.pk,
                                                         tb_plano_corte_cabos_desc=cabo,
                                                         tb_plano_corte_cabos_desc_modif=replace_all_special_caracteres_for_underscor(cabo),
                                                         tb_plano_corte_cabos_rev_consolidado=maior_rev_consolidada).order_by('-tb_plano_corte_cabos_rev').first()
        if obj_pc_cabo:
            last_rev_coil = obj_pc_cabo.tb_plano_corte_cabos_rev
        else:
            last_rev_coil = maior_rev_consolidada
    return last_rev_coil


def func_context_tela_pc(os_str, area_str):
    """
    Função que busca os valores para contextualizar a tela do plano de corte.
    Args:
         os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código da área. (String)
    Returns:
    """
    try:
        dict_context_tela_pc = {}
        os_id, area_id = search_id_area_os(os_str, area_str)
        list_coil_livres = [(coil.pk, coil.tb_plano_corte_bobina_name, func_diff_corte(coil), coil.tb_plano_corte_id_bobina.tb_bobinas_coda1) for coil in TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id, tb_plano_corte_status='LIVRE')]
        tipo = 'LIVRES'
        retorno = func_find_generate_spec(os_str, area_str, tipo)
        dict_context_tela_pc.update({'coil_livres': list_coil_livres, 'filtro_livres' : retorno })

        list_coil_consolidado = [(coil.pk, coil.tb_plano_corte_bobina_name, func_diff_corte(coil), coil.tb_plano_corte_id_bobina.tb_bobinas_coda1) for coil in TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id, tb_plano_corte_status='CONSOLIDADO')]
        func_find_generate_spec(os_str, area_str, tipo)
        tipo = 'CONSOLIDADO'
        retorno = func_find_generate_spec(os_str, area_str, tipo)
        dict_context_tela_pc.update({'coil_consolidado': list_coil_consolidado, 'filtro_consolidado' : retorno})

        # DIV FILTRO
        #teste = func_find_generate_spec(os_str, area_str)

        # list_coil_livres = Paginator(list_coil_livres, 48)
        return list_coil_livres, list_coil_consolidado, retorno

    except Exception as e:
        print(e)


def func_filtro_de_cria(os_str, area_str):
    """
    Função que retorna informações das bobinas consolidadas para filtros de interface.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código da área. (String)
    Returns:
        result ⇾ Lista de dicionários com informações das bobinas consolidadas. (List)
    """
    try:
        os_id, area_id = search_id_area_os(os_str, area_str)
        consolidadas_coils = TbPlanoDeCorteArea.objects.filter(
            tb_plano_corte_id_area=area_id,
            tb_plano_corte_status='LIVRE'
        ).select_related(
            'tb_plano_corte_id_bobina',
            'tb_plano_corte_id_area',
            'tb_plano_corte_id_isol',
            'tb_plano_corte_id_class_isol',
            'tb_plano_corte_id_sec'
        )
        
        result = {}
        for coil in consolidadas_coils:
            # filtro salvo para pegar dados 
            isolacao_info = coil.tb_plano_corte_id_isol
            isolacao_material = isolacao_info.tb_isol_material if isolacao_info else "N/A"
            
            
            # Informações adicionais 
            
            result.update({
                coil.pk: {
                    'id': coil.pk,
                    'nome': coil.tb_plano_corte_bobina_name,
                    'status': coil.tb_plano_corte_status,
                    'revisao': coil.tb_plano_corte_rev_consolidado,
                    'corte_total': func_diff_corte(coil),
                    'formacao': coil.tb_plano_corte_formacao,
                    'isolacao_material': isolacao_material,
                    'isolacao_id': coil.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                    'codA1': coil.tb_plano_corte_id_bobina.tb_bobinas_coda1,
                }
            })

        #print(result)
        return result
    except Exception as e:
        print(f"Erro em func_filtro_por_isolacao: {e}")
        return {}
    

def saida_filtro(os_str, area_str):
    filtro = func_filtro_de_cria(os_str,area_str)
    return 'filtro'

def func_diff_corte(coil):

    size_coil = TbBobinas.objects.get(tb_bobinas_id=coil.tb_plano_corte_id_bobina.pk).tb_bobinas_comprimento
    corte_dif = size_coil - coil.tb_plano_corte_comprimento
    return corte_dif


def func_search_info_for_id_coil(id_coil):
    """
    Função que por meio do id da bobina, puxa as informações de especificação.
    Args:
        id_coil ⇾ Primary key ou id da bobina no db. (Int)
    Returns:
        spec_coil ⇾ Dicionário para requisição do front com informações da bobina. (Dict)
    """
    obj_coil = TbPlanoDeCorteArea.objects.get(tb_plano_corte_id=id_coil)
    obj_coil_fab = obj_coil.tb_plano_corte_id_bobina
    dict_info_coil = {STRING_PC_ISOLACAO: obj_coil.tb_plano_corte_id_isol.tb_isol_material,
                      STRING_PC_CLASSE_ISOLACAO: obj_coil.tb_plano_corte_id_class_isol.tb_list_ci_desc,
                      STRING_PC_FORMACAO: obj_coil.tb_plano_corte_formacao,
                      STRING_PC_TIPO_FORMACAO: obj_coil_fab.tb_bobinas_tipo_formacao,
                      STRING_PC_SECAO: obj_coil.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                      STRING_PC_MATERIAL: obj_coil_fab.tb_bobinas_coda1,
                      STRING_PC_FABRICANTE: obj_coil_fab.tb_bobinas_id_fabg.tb_fabg_desc,
                      STRING_TAMANHO_TOTAL: obj_coil_fab.tb_bobinas_comprimento,
                      STRING_CORTE_TOTAL: obj_coil.tb_plano_corte_comprimento}
    return dict_info_coil


def func_adjust_info_record(dict_spec_not_found, dict_equip_cabos_specs):
    """
    Função que ajusta os dados dos cabos que não encontraram bobina apropriada para geração do txt...
    """
    try:
        if dict_spec_not_found:
            equipamentos_filtrados = []
            especificacoes_list = []
            for spec, df_cabos in dict_spec_not_found.items():
                # guarda as especificações
                especificacoes_list.append(str(spec))
                # pega as tags dos cabos não encontrads
                if isinstance(df_cabos, pd.DataFrame):
                    if 'TAG_CABO' in df_cabos.columns:
                        cabos_nao_encontrados = df_cabos['TAG_CABO'].astype(str).tolist()
                    else:
                        # converte em umas lista de strings
                        cabos_nao_encontrados = [str(idx) for idx in df_cabos.index.tolist()]
                elif isinstance(df_cabos, (list, tuple, set)):
                    cabos_nao_encontrados = [str(x) for x in df_cabos]
                else:
                    cabos_nao_encontrados = [str(df_cabos)]
                # agrupa os equipamentos e deixa como =  tags
                for nome_equipamento, cabos_dict in dict_equip_cabos_specs.items():
                    for tag_cabo in cabos_nao_encontrados:
                        if tag_cabo in cabos_dict:
                            equipamentos_filtrados.append(f"{nome_equipamento} -> ['{tag_cabo}']")
            mensagem = "NENHUM FABRICANTE POSSUI BOBINAS NESSAS ESPECIFICAÇÕES."
            especificacoes = "Especificações requeridas:" + "\n".join(especificacoes_list) if especificacoes_list else "Especificações requeridas: "
            temp = create_path()
            name_file = os.path.join(temp, 'info_record.txt')
            with open(name_file, 'w', encoding="utf-8") as f:
                f.write(mensagem + "\n")
                f.write(especificacoes + "\n")
                f.write("Equipamento:\n")
                f.write("\n".join(equipamentos_filtrados) + "\n")
            print(name_file)
            return name_file
        else:
            mensagem = "NENHUM FABRICANTE POSSUI BOBINAS NESSAS ESPECIFICAÇÕES."
            especificacoes = "Especificações requeridas: "
            temp = create_path()
            name_file = os.path.join(temp, 'info_record.txt')
            with open(name_file, 'w', encoding="utf-8") as f:
                f.write(mensagem + "\n")
                f.write(especificacoes + "\n")
                f.write("Equipamento:\n")
            return name_file
    except Exception as e:
        print(e)


def func_fix_class_isol(class_isol):
    """
    Função que formata/padroniza a classe de isolação da lista de cabos.
    Args:
        class_isol → Valor da classe de isolação. (String)
    Returns:
        format_class_isol → Valor final da refatoração. (String)
    """
    format_class_isol = f'{class_isol.replace("/1 ", "/1 ").replace(" KV", "").replace(" kV", "").replace(" Kv", "").replace(",", ".").replace("1,0", "1").replace("1.0", "1")} KV'
    for dot_index in [i for i, carac in enumerate(format_class_isol) if carac == '.']:
        if format_class_isol[dot_index + 1] == '0':
            if format_class_isol[dot_index:].find('/') != -1:
                format_class_isol = format_class_isol[:dot_index] + format_class_isol[format_class_isol.find('/'):]
            else:
                format_class_isol = format_class_isol[:dot_index] + 'KV'
    return format_class_isol


def func_ceil_all_dict_coil(dict_all_plano_de_corte):
    """
    Função que arredonda PARA CIMA o corte total da bobina.
    Args:
        dict_all_plano_de_corte → Dicionário com todas as bobinas. (Dict)
    Returns:
        dict_all_plano_de_corte → Dicionário com todas as bobinas com o arredondamento. (Dict)
    """
    for coil, specs in dict_all_plano_de_corte.items():
        dict_all_plano_de_corte[coil][STRING_CORTE_TOTAL] = int(ceil(specs[STRING_CORTE_TOTAL]))
    return dict_all_plano_de_corte


def func_search_id_coil(spec_key_new):
    """
    Função que pega o id da bobina em função das especificações.
    Args:
        spec_key_new ⇾ Especificação da bobina.
    Obs: Se, por acaso, for retirado a bobina do catálogo, vai dar problema.
    """
    try:
        obj_coil = TbBobinas.objects.filter(tb_bobinas_id_isol__tb_isol_material=spec_key_new[dict_key_spec_isol],
                                            tb_bobinas_id_class_isol__tb_list_ci_desc=spec_key_new[dict_key_spec_class_isol],
                                            tb_bobinas_id_sec__tb_sec_nc_mm2=spec_key_new[dict_key_sec],
                                            tb_bobinas_coda1=spec_key_new[dict_key_coda1]).first()
        if obj_coil:
            id_coil = obj_coil.pk

        else:
            # Nunca pode cair aqui. Tratar caso isso aconteça.
            id_coil = None
        return id_coil
    except Exception as e:
        print(e)


def func_search_folga_current(id_coil_fab, os_str, area_str):
    """
    Encontra a folga atual usada para calcular o tamanho do corte. (Garante a query para casos que mudou todos os cabos
    de uma bobina)
    Para garantir que essa função funcione sempre, será necessário criar uma trava na bobina quando usada na geração.
    Args:
        id_coil_fab ⇾ Id/primary-key da bobina do fabricante. (Inteiro)
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código da área. (String)
    """
    try:
        os_id, area_id = search_id_area_os(os_str, area_str)
        num_rev_current = search_current_rev_pc(os_str, area_str)

        id_pc_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id,
                                                       tb_plano_corte_rev_consolidado=num_rev_current,
                                                       tb_plano_corte_id_bobina=id_coil_fab).first().tb_plano_corte_id

        obj_pc_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=id_pc_area).first()
        folga_current = obj_pc_cabos.tb_plano_corte_cabos_tc_f_folga
        return folga_current
    except Exception as e:
        print(e)


def func_search_folga_new(os_id, dict_map_id_lig, tag_circ_new):
    """
    Função que encontra a folga registrada no banco.
    Args:
        dict_map_id_lig ⇾ Mapa dos objetos com todas as novas ligações. (Lista de objetos)
        tag_circ_new ⇾ Tag qualquer para encontrar a folga registrada;
    Returns:
        folga ⇾ Folga registrada. (Inteiro)
    Obs: Vale ressaltar que a folga é por tipo de cabo, por isso, por meio de um cabo, a query é possível.
    """
    try:
        obj_lig = dict_map_id_lig[tag_circ_new]
        id_tipo_cabo_funcao = obj_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_id
        obj_tipo_cabo_folga = TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=id_tipo_cabo_funcao, tb_tc_f_id_os=os_id).first()
        folga = obj_tipo_cabo_folga.tb_tc_f_folga
        return folga
    except Exception as e:
        print(e)


def func_create_dict_spec_from_id_coil(id_coil_fab):
    """
    Forma alternativa de acumular as informações da bobina.
    Args:
        id_coil_fab ⇾ Id/primary-key da bobina do catalogo. (INT)
    Returns:
        specs_obj_coil ⇾ Especificações da bobina. (Dict)
    """
    obj_coil = TbBobinas.objects.get(tb_bobinas_id=id_coil_fab)
    specs_obj_coil = {STRING_PC_ISOLACAO: obj_coil.tb_bobinas_id_isol.tb_isol_material,
                      STRING_PC_CLASSE_ISOLACAO: obj_coil.tb_bobinas_id_class_isol.tb_list_ci_desc,
                      STRING_PC_FORMACAO: obj_coil.tb_bobinas_formacao,
                      STRING_PC_TIPO_FORMACAO: obj_coil.tb_bobinas_tipo_formacao,
                      STRING_PC_SECAO: obj_coil.tb_bobinas_id_sec.tb_sec_nc_mm2,
                      STRING_PC_MATERIAL: obj_coil.tb_bobinas_coda1,
                      STRING_PC_FABRICANTE: obj_coil.tb_bobinas_id_fabg.tb_fabg_nome}
    return specs_obj_coil


def func_find_obj_lig_orig(os_id, circuit_tag):
    """
    Função que encontra o objeto da ligação do equipamento de origem em função de um circuito.
    Args:
        os_id ⇾ Id primary-key da ordem de serviço. (Int)
        circuit_tag ⇾ String do tag do circuito. (String)
    """
    list_id_lista_cabos = [cel.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.pk for cel in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=circuit_tag)]
    list_obj_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id)
    obj_ligacao = TbLigacao.objects.filter(pk__in=list_id_lista_cabos, tb_lig_id_dest_eq_ele__in=list_obj_equip_eletric).first()
    return obj_ligacao


def func_find_generate_spec(os_str, area_str, tipo):
    """
    Pega as specs para o dropdown do filtro.
    """
    try:
        #aqui
        
        os_id, area_id = search_id_area_os(os_str, area_str)
        list_obj_pc_area = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_id, tb_plano_corte_status=tipo)
        list_id_coil = []
        list_obj_coil = []
        list_obj_coil_f = []
        
        #fazer uma lista para filtrar novamente com not in 
        for ob_pc_area in list_obj_pc_area:
            if ob_pc_area.tb_plano_corte_id_bobina not in list_id_coil:
                list_obj_coil.append(ob_pc_area)

        dict_all_specs = {STRING_PC_ISOLACAO: [],
                          STRING_PC_CLASSE_ISOLACAO: [],
                          STRING_PC_FORMACAO: [],
                          STRING_PC_TIPO_FORMACAO: [],
                          STRING_PC_SECAO: [],
                          STRING_PC_MATERIAL: [],
                          STRING_PC_CODA1: [],
                          STRING_PC_NAME_COIL : [],
                          STRING_PC_SECAO : [],
                          STRING_PC_DESCRICAO : [],

                          }
        for obj_coil in list_obj_coil:
            dict_all_specs[STRING_PC_ISOLACAO].append((obj_coil.tb_plano_corte_id_class_isol.tb_list_ci_id, obj_coil.tb_plano_corte_id_class_isol.tb_list_ci_desc))
            dict_all_specs[STRING_PC_CLASSE_ISOLACAO].append((obj_coil.tb_plano_corte_id_sec.tb_sec_nc_id, obj_coil.tb_plano_corte_id_sec.tb_sec_nc_mm2))
            dict_all_specs[STRING_PC_FORMACAO].append(((obj_coil.tb_plano_corte_formacao or '').strip(), (obj_coil.tb_plano_corte_formacao or '').strip()))
            
            dict_all_specs[STRING_PC_CODA1].append((obj_coil.tb_plano_corte_id_bobina, obj_coil.tb_plano_corte_id_bobina.tb_bobinas_coda1))
            dict_all_specs[STRING_PC_NAME_COIL].append((obj_coil.pk, obj_coil.tb_plano_corte_bobina_name))
            dict_all_specs[STRING_PC_SECAO].append((obj_coil.tb_plano_corte_id_sec, func_diff_corte(obj_coil)))
            cabos_desc = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_coil.pk)
            for cabo_desc in cabos_desc:
                dict_all_specs[STRING_PC_DESCRICAO].append((cabo_desc.tb_plano_corte_cabos_id, cabo_desc.tb_plano_corte_cabos_desc))

        for key_spec, spec_repeat in dict_all_specs.items():
            dict_all_specs[key_spec] = set([tupla for tupla in spec_repeat])

        #print(list_obj_coil)
        return dict_all_specs
    except Exception as e:
        print(e)


def func_insert_old_code_coil(df_equals):
    """
    Função que garante a reutilização do código da antiga revisão da bobina.
    """
    try:
        ...
    except Exception as e:
        print(e)


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# REVISAR:

def verificador_plano_cortes(os_num, area):

    dict_errors = {}
    list_error = []
    os_obj = TbOsProjeto.objects.get(tb_os_p_num=os_num)
    tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=os_num).first()
    tb_equip_sub_area = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=tb_area)
    tb_equipamento = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p__tb_os_p_num=os_num, tb_eq_ele_tag__in=[i.tb_eq_sub_area_tag for i in tb_equip_sub_area])
    tb_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=tb_equipamento)
    tb_lista_tag = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=tb_ligacao)

    # Verifica se não existe os cabos

    if not tb_lista_tag.exists():

        list_error.append("Cabos não encontrados.")
        dict_errors['error'] = list_error

        return True, dict_errors

    objs_list_cabos_tags = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=tb_lista_tag)

    list_tags = [ObjTag.tb_lc_tags_tag_cabo for ObjTag in objs_list_cabos_tags]

    tag_counts = Counter(list_tags)

    duplicates = [tag for tag, count in tag_counts.items() if count > 1]

    if duplicates:

        list_tags_duplicated = [f'TAG (<b>{item}</b>)' for item in duplicates]
        list_error.append(' - duplicada na lista de cabos, \n'.join(list_tags_duplicated))

        dict_errors['error'] = list_error
        return True, dict_errors

    for obj_lis_cabos_tag in objs_list_cabos_tags:

        error, str_error = verifica_se_bobina_e_compativel(os_obj, obj_lis_cabos_tag.tb_lc_tags_tag_cabo)

        if error:
            list_error.append(str_error)

    if list_error:
        dict_errors['error'] = list_error
        return True, dict_errors

    return False, dict_errors


@shared_task(bind=True, name='eletrica.utils.cadastro_de_bobinas_plano_de_corte')
def cadastro_de_bobinas_plano_de_corte(self, Os, area, dict_request, debug=False):
    """
    Esta função percorre o modelo Excel de Plano de corte
    e cadastra os valores conforme a validação do preenchimento;
    - Parâmetros: Número da OS, Nome Area, Dicionario de cabos(caso exista), debug celery.
    - Retorno: Objeto Json via celery conforme o tratamento de erros.
    """
    # Cria lista de erros vazia
    dict_errors = {}
    list_error = []

    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(cadastro_de_bobinas_plano_de_corte)
        progress.set_progress(1, 5, 'Verificando requisitos de geração...')
        sleep(1)

    try:
        # Busca a area e verifica se a TAG existe
        tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=Os)

        ################################ Início de requisitos básicos ################################
        # Verifica se não existe a Area
        if not tb_area.exists():
            list_error.append("Area não encontrada.")
            dict_errors['error'] = list_error
            return dict_errors
        else:
            tb_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area__in=tb_area)

            # Verifica se não existe a SubArea
            if not tb_sub_area.exists():
                list_error.append("SubArea não encontrada.")
                dict_errors['error'] = list_error
                return dict_errors
            else:
                tb_equip_sub_area = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__in=tb_sub_area)

                # Verifica se não existe o equipamento na subarea
                if not tb_equip_sub_area.exists():
                    list_error.append("Equipamento da SubArea não encontrado.")
                    dict_errors['error'] = list_error
                    return dict_errors
                else:
                    tb_equipamento = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p__tb_os_p_num=Os,
                        tb_eq_ele_tag__in=[i.tb_eq_sub_area_tag for i in tb_equip_sub_area])

                    # Verifica se não existe o equipamento
                    if not tb_equipamento.exists():
                        list_error.append("Equipamento não encontrado.")
                        dict_errors['error'] = list_error
                        return dict_errors
                    else:
                        tb_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=tb_equipamento)

                        # Verifica se não existe a ligação
                        if not tb_equipamento.exists():
                            list_error.append("Ligação não encontrada.")
                            dict_errors['error'] = list_error
                            return dict_errors
                        else:
                            tb_lista_tag = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=tb_ligacao)

                            # Verifica se não existe os cabos
                            if not tb_lista_tag.exists():
                                list_error.append("Cabos não encontrados.")
                                dict_errors['error'] = list_error
                                return dict_errors
                            else:
                                list_tags = [ObjTag.tb_lc_tags_tag_cabo for ObjTag in
                                             TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=tb_lista_tag)]

                                # Verifica se não existe a TAG
                                if not list_tags:
                                    list_error.append("TAG's não encontradas.")
                                    dict_errors['error'] = list_error
                                    return dict_errors

        ################################ Fim de requisitos básicos ################################

        # Busca ultimas revisões e plano de corte
        rev_plan_corte = list(set([i.tb_plano_corte_rev for i in TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area[0].pk)]))
        obj_area_plan = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area[0].pk, tb_plano_corte_rev=max(rev_plan_corte, default=None))

        # Atualiza o status do celery
        if not debug:
            progress.set_progress(2, 5, 'Buscando cabos para geração...')
            sleep(1)

        ################################ Início preenchimento do plano de corte ################################
        # Caso o plano de corte não exista, cria um novo
        if not obj_area_plan.exists():
            tb_lista_tag = busca_tags_lista_cabos(tb_ligacao, list_tags)

            # Verifica se não existe a TAG
            if not tb_lista_tag:
                list_error.append("TAG's não encontrada.")
                dict_errors['error'] = list_error
                return dict_errors

            # Verifica se não há tags repetidas
            is_unique = len(tb_lista_tag) == len(set(tb_lista_tag))

            # Notifica o usuário se há tags repetidas
            if not is_unique:
                list_tags_duplicated = [f'TAG (<b>{item}</b>)' for item in tb_lista_tag if tb_lista_tag.count(item) > 1]
                list_error.append(' - duplicada na lista de cabos, \n'.join(list_tags_duplicated))
                dict_errors['error'] = list_error
                return dict_errors

            # Cria dataframe do plano de corte com cabos da lista de cabos
            df_plano_corte = pd.DataFrame([(obj_tag.tb_lc_tags_tag_cabo,
                                            TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[
                                                0].tb_isol_id,
                                            TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[
                                                0].tb_isol_material,
                                            TbListClasseIsol.objects.filter(
                                                tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0', '').replace(
                                                    ' KV', '') + ' KV')[0].tb_list_ci_id,
                                            TbListClasseIsol.objects.filter(
                                                tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0', '').replace(
                                                    ' KV', '') + ' KV')[0].tb_list_ci_desc,
                                            obj_tag.tb_lc_tags_form_cabo,
                                            obj_tag.tb_lc_tags_sec_calc,
                                            TbSecaoNominalCabos.objects.filter(
                                                tb_sec_nc_mm2=obj_tag.tb_lc_tags_sec_calc)[
                                                0].pk,
                                            obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                            get_distance_for_use_parameter(obj_list_cabos.tb_lista_cabos_id_lig),
                                            TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                           obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                           tb_tc_f_id_os__tb_os_p_num=Os)[
                                                0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                                                         obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                                                         tb_tc_f_id_os__tb_os_p_num=Os).exists() else 0,
                                            False, '-', 0)
                                           for obj_tag in
                                           TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo__in=tb_lista_tag)
                                           for obj_list_cabos in TbListaCabos.objects.filter(
                    tb_lista_cabos_id=obj_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)])

            # Adiciona nome as colunas do Dataframe
            df_plano_corte.columns = ['CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC', 'FORMAÇÃO',
                                      'SEÇÃO (mm²)', 'ID_SECAO', 'ORIGEM', 'COMP', 'FOLGA',
                                      'TACHADO', 'NOTAS', 'REV']
            df_plano_corte, list_error_ = adiciona_bobina_compativel(df_plano_corte, list_error, tb_area[0].tb_area_id_os_p.tb_os_p_num)
            if list_error_:
                return {'error': list_error_}
        else:
            # Verifica se não há tags repetidas
            is_unique = len(tb_lista_tag) == len(set(tb_lista_tag))

            # Notifica o usuário se há tags repetidas
            if not is_unique:
                list_tags_duplicated = [f'TAG (<b>{item}</b>)' for item in tb_lista_tag if tb_lista_tag.count(item) > 1]
                list_error.append(' - duplicada na lista de cabos, \n'.join(list_tags_duplicated))
                dict_errors['error'] = list_error
                return dict_errors

            # Função para verificar e notificar usuário sobre mudanças
            # de configuração de cabo na lista de cabos e alterar plano de corte
            _result_compare, list_error = compare_info_plan_corte_with_list_cable(tb_area, tb_lista_tag, list_error)

            # Verifica se foram encontrados erros de tipagem
            if len(list_error) != 0:
                dict_errors['error'] = list_error
                return dict_errors

            # Atualiza o status do celery
            if not debug:
                if _result_compare:
                    progress.set_progress(3, 5, 'Mudanças Encontradas:\n' +
                                                ' A lista de cabo foi atualizada após a ultima geração do plano de corte, \n' +
                                                'Tenha paciência, estamos cuidando disso...')
                    sleep(5)

            # Lê a lista de dicionarios do plano de corte como dataframe
            df_plano_corte = pd.DataFrame([i for i in dict_request])

            # Renomeia as colunas do dataframe
            df_plano_corte.rename(
                columns={'bobina_name': 'NAME_FRONT_BOBINA', 'id_bobina_plan': 'ID_BOBINA_PLAN', 'info_cabo': 'DICT_BOBINA', 'tag_cabo': 'CIRCUITO',
                         'comp_cabo': 'COMP'}, inplace=True)

            # Remove as vírgulas e converte para float
            df_plano_corte['COMP'] = df_plano_corte['COMP'].str.replace(',', '.').astype(float)

            # Percorre agrupamento de dataframe para remover cabos movidos de bobinas
            for id_bobina, circuito in df_plano_corte.groupby('ID_BOBINA_PLAN')['CIRCUITO', 'NAME_FRONT_BOBINA']:
                seach_items_delete = TbPlanoDeCorteCabos.objects.filter(
                    tb_plano_corte_cabos_id_bobina=id_bobina).exclude(
                    tb_plano_corte_cabos_desc__in=circuito['CIRCUITO'].tolist())

                # Se o cabo não existe mais na bobina, registra o histórico e deleta
                if seach_items_delete.exists():
                    for i in seach_items_delete:
                        obj_lixeira = TbPlanoDeCorteCabosLixeira.objects.filter(
                            tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                            tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc)
                        if not obj_lixeira.exists():
                            # Registra o histórico de exclusão do cabo
                            obj_lixeira = TbPlanoDeCorteCabosLixeira(
                                tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                                tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc,
                                tb_plano_corte_cabos_comp=i.tb_plano_corte_cabos_comp,
                                tb_plano_corte_cabos_status=i.tb_plano_corte_cabos_status,
                                tb_plano_corte_cabos_rev=i.tb_plano_corte_cabos_rev)
                            obj_lixeira.save()

                    seach_items_delete.delete()

                # Cadastra os cabos que mudaram ou são novos na bobina
                for tag in circuito['CIRCUITO'].tolist():
                    find_new_tag = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=id_bobina,
                                                                      tb_plano_corte_cabos_desc=tag)

                    # Verifica se o cabo não existe
                    if not find_new_tag.exists():
                        # Registra o novo cabo
                        obj_new_tag = TbPlanoDeCorteCabos(
                            tb_plano_corte_cabos_id_bobina=TbPlanoDeCorteArea.objects.filter(pk=id_bobina)[0],
                            tb_plano_corte_cabos_desc=tag,
                            tb_plano_corte_cabos_comp=df_plano_corte.loc[df_plano_corte['CIRCUITO'] == tag]['COMP'].iloc[0],
                            tb_plano_corte_cabos_status='LIVRE',
                            tb_plano_corte_cabos_rev=TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=obj_area_plan[0].pk).order_by('-tb_plano_corte_cabos_rev').first().tb_plano_corte_cabos_rev)
                        obj_new_tag.save()

            # Cria dataframe auxiliar com base na tag da lixeira
            # df_aux_bobina_exclude = pd.DataFrame([(
            #                f'BOBINA: {tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name}',
            #                tag.tb_plano_corte_cabos_id_bobina.pk,
            #                str(tag.tb_plano_corte_cabos_id_bobina.pk),
            #                tag.tb_plano_corte_cabos_comp,
            #                tag.tb_plano_corte_cabos_desc,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_material,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
            #                tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
            #                obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
            #                TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
            #                                               obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
            #                                               tb_tc_f_id_os__tb_os_p_num=Os)[
            #                    0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
            #                                                                             obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
            #                                                                             tb_tc_f_id_os__tb_os_p_num=Os) else 0,
            #
            #                True, '-', tag.tb_plano_corte_cabos_rev)
            #               for tag in TbPlanoDeCorteCabosLixeira.objects.filter(tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=tb_area[0].pk)
            #               for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=tag.tb_plano_corte_cabos_desc)
            #               for obj_list_cabos in TbListaCabos.objects.filter(tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
            # ], columns=['NAME_FRONT_BOBINA', 'ID_BOBINA_PLAN', 'DICT_BOBINA', 'COMP',
            #                           'CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC',
            #                           'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

            # Cria dataframe auxiliar com base na tag do cabo
            df_aux_bobina = pd.DataFrame([(obj_tag.tb_plano_corte_cabos_id_bobina.pk,
                                           obj_tag.tb_plano_corte_cabos_desc,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_material,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
                                           obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                           TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                          obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                          tb_tc_f_id_os__tb_os_p_num=Os)[
                                               0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                                                        obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                                                        tb_tc_f_id_os__tb_os_p_num=Os) else 0,

                                           False, '-', obj_tag.tb_plano_corte_cabos_rev)
                                          for index, tag in df_plano_corte[['CIRCUITO', 'ID_BOBINA_PLAN']].iterrows()
                                          for obj_tag in TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_desc=tag['CIRCUITO'], tb_plano_corte_cabos_id_bobina=tag['ID_BOBINA_PLAN'])
                                          for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=obj_tag.tb_plano_corte_cabos_desc)
                                          for obj_list_cabos in TbListaCabos.objects.filter(tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
                                          ], columns=['ID_BOBINA_PLAN', 'CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC',
                                                      'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

            # Converte as colunas 'CIRCUITO' e 'ID_BOBINA_PLAN' para strings
            df_plano_corte['CIRCUITO'] = df_plano_corte['CIRCUITO'].astype(str)
            df_plano_corte['ID_BOBINA_PLAN'] = df_plano_corte['ID_BOBINA_PLAN'].astype(str)

            df_aux_bobina['CIRCUITO'] = df_aux_bobina['CIRCUITO'].astype(str)
            df_aux_bobina['ID_BOBINA_PLAN'] = df_aux_bobina['ID_BOBINA_PLAN'].astype(str)

            # Junta os dois DataFrames(plano atual com info auxiliar)
            # através das colunas correspondentes (tag do cabo)
            df_plano_corte = pd.merge(df_plano_corte, df_aux_bobina, on=['CIRCUITO', 'ID_BOBINA_PLAN'], how='left')

            # Concatena os dataframes exibindo o histórico de exclusão
            # df_plano_corte = pd.concat([df_plano_corte, df_aux_bobina_exclude], ignore_index=True)

            # Identifica as linhas com valores NaN em "CIRCUITO"
            nan_rows = df_plano_corte[df_plano_corte.isna().any(axis=1)]

            # Preenche os valores NaN em "CIRCUITO" com o valor correspondente
            for idx in nan_rows.index:
                obj_bobina = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id=df_plano_corte.loc[idx, 'ID_BOBINA_PLAN'])[0]
                df_plano_corte.loc[
                    idx, ["TIPO", "TIPO_DESC", "CL. ISOLAÇÃO", "CL_ISOL_DESC", "FORMAÇÃO", "SEÇÃO (mm²)", "ID_SECAO",
                          # "TACHADO", "CONTROLE"]] = [obj_bobina.tb_plano_corte_id_isol.tb_isol_id,
                          "TACHADO"]] = [obj_bobina.tb_plano_corte_id_isol.tb_isol_id,
                                                                        obj_bobina.tb_plano_corte_id_isol.tb_isol_material,
                                                                        obj_bobina.tb_plano_corte_id_class_isol.pk,
                                                                        obj_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc,
                                                                        obj_bobina.tb_plano_corte_formacao,
                                                                        obj_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                                                                        obj_bobina.tb_plano_corte_id_sec.pk,
                                                                        False]
                                                                        # False, True]

            # if 'CONTROLE' in df_plano_corte.columns:
            #     # Remove as linhas onde 'CONTROLE' é True
            #     df_plano_corte = df_plano_corte.drop(df_plano_corte[df_plano_corte['CONTROLE'] == True].index)
            #
            #     # Remove a coluna 'CONTROLE'
            #     df_plano_corte = df_plano_corte.drop('CONTROLE', axis=1)

        ################################ Fim preenchimento do plano de corte ################################

        # Percorre o Dataframe buscando as Bobinas compativeis
        df_plano_corte, list_error_ = adiciona_bobina_compativel(df_plano_corte, list_error, Os)
        if list_error_:
            return list_error_
        # Ordena o dataframe com base nas colunas ['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)']
        if not obj_area_plan.exists():
            df_plano_corte = df_plano_corte.sort_values(by=['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_BOBINA'])
        else:
            # Busca e cadastra cabos da lista de cabos primeiramente e após
            # ordena para continuar o cadastro caso haja alterações manuais no front
            busca_novos_cabos_nao_configurados(tb_area, df_plano_corte, list_tags, list_error)
            df_plano_corte = df_plano_corte.sort_values(by=['NAME_FRONT_BOBINA', 'TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)'])

        # Remove linhas com valores NaN
        df_plano_corte = df_plano_corte.dropna()

        # Redefine os índices do DataFrame após a remoção
        df_plano_corte.reset_index(drop=True, inplace=True)

        # Função para percorrer tratar e dimensionar cabos e folga
        df_aux = dimensiona_bobinas_e_folga(df_plano_corte, list_error, dict_errors, obj_area_plan, area)

        # Verifica se foram encontrados erros de tipagem
        if bool(dict_errors):
            return dict_errors

        # Iterar pelas linhas do dataframe para salvar os dados tratados
        for index, row in df_aux.iterrows():
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(3 + (index / len(df_aux.index)), 5,
                                  'Salvando cadastros - ' + str(index) + ' de ' + str(
                                      len(df_aux.index)))

            # Pega o maior valor para o agrupamento com base no nome da bobina
            name_bobina = row['NAME_BOBINA']
            group_df = df_aux[df_aux['NAME_BOBINA'] == name_bobina]
            max_value = group_df['TOTAL'].max()

            # Registra os dados no banco
            register_datas_plano_de_corte_in_db(row, max_value, name_bobina, tb_area)

        # Por precaução e verificação de erros
        # a tabela de cabos e lixeira do plano de corte são comparadas
        # para caso o cabo exista nos dois lugares com as mesmas informações, estas serão deletadas
        registros_a_remover = TbPlanoDeCorteCabos.objects.filter(
            tb_plano_corte_cabos_id_bobina__in=TbPlanoDeCorteCabosLixeira.objects.values(
                'tb_plano_corte_cabos_id_bobina'),
            tb_plano_corte_cabos_desc__in=TbPlanoDeCorteCabosLixeira.objects.values('tb_plano_corte_cabos_desc'),
            tb_plano_corte_cabos_rev__in=TbPlanoDeCorteCabosLixeira.objects.values('tb_plano_corte_cabos_rev')
        )

        # Caso exista deleta os registros
        if registros_a_remover.exists():
            # Remova os registros encontrados
            registros_a_remover.delete()

        # Cria pasta temporária e adiciona aqruivo excel de acordo com os estilos do template
        temp = create_path()

        # Cria arquivo txt de erros
        name_file = os.path.join(temp, 'Lista de errros encontrados.txt')

        for erro in list_error:
            with open(name_file, "a") as arquivo:
                arquivo.write(erro + '\n')

        # Zipa a pasta de arquivos resultantes
        zip_file = zip_path(temp)

        return {'success': [zip_file, 'Êxito na geração de cabos. Verificando erros...']}

    except Exception as e:
        return {'error': f"Falha na geração do plano de corte. Erro: {str(e)}"}


def get_distance_for_use_parameter(ObjLig: TbLigacao):
    """
    Retorna a distancia que vai ser usada para puxar a seção e a quantidade da tbr
    param ObjLig: Objeto de TbLigacao
    return distancia_return -> Distancia que foi descoberta dentro da função
    """
    ObjOs = ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_id_os_p
    ObjEquipSA = TbEquipSubArea.objects.filter(tb_eq_sub_area_tag= ObjLig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=ObjOs)
    if ObjEquipSA.exists():
        ObjEquipSA = ObjEquipSA[first_element_queryset]
    else:
        raise "Ouve um problema para se achar A TAG do equipamento na Area"
    ObjArea = ObjEquipSA.tb_eq_sub_area_id_sub_area.tb_sub_area_id_area
    distancia_media = 100 if not TbDistMedia.objects.filter(tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea) else TbDistMedia.objects.get(tb_dm_id_os=ObjOs, tb_dm_id_area=ObjArea).tb_mc_dist
    search_rota_pdms = TbRotaPdms.objects.filter(tb_r_pdms_id_lig=ObjLig)
    if search_rota_pdms:
        ObjRotaPdms = search_rota_pdms[first_element_queryset]
        if ObjRotaPdms.tb_r_pdms_dist_manual_checked == 1:
            if ObjRotaPdms.tb_r_pdms_dist_manual:
                distancia_return = ObjRotaPdms.tb_r_pdms_dist_manual
            else:
                distancia_return = distancia_media
        else:
            if ObjRotaPdms.tb_r_pdms_dist_rota:
                distancia_return = ObjRotaPdms.tb_r_pdms_dist_rota
            else:
                distancia_return = distancia_media
    else:
        distancia_return = distancia_media
    return distancia_return


def busca_ultima_revisao_do_plano(tb_area):
    plano_current = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area.first().pk)
    obj_rev_plan = plano_current.values('tb_plano_corte_rev').distinct().order_by('-tb_plano_corte_rev')[:2]
    status_current = 'Rev 0 - LIVRE'

    # Verifica se há pelo menos duas rev
    if len(obj_rev_plan) >= 2:
        ultima_rev = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__in=plano_current,
                                                        tb_plano_corte_cabos_id_bobina__tb_plano_corte_rev=obj_rev_plan[0]['tb_plano_corte_rev'])
        penultima_rev = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__in=plano_current,
                                                           tb_plano_corte_cabos_id_bobina__tb_plano_corte_rev=obj_rev_plan[1]['tb_plano_corte_rev'])
        revisao = ultima_rev.first().tb_plano_corte_cabos_id_bobina.tb_plano_corte_rev

        # Removendo a coluna da chave primária
        # Converte queryset1 e queryset2 em listas de dicionários
        ultima_rev = [{key: value if key != 'tb_plano_corte_cabos_id_bobina_id' else TbPlanoDeCorteArea.objects.filter(pk=value).first().tb_plano_corte_bobina_name
                          for key, value in item.items()
                          if key not in ['tb_plano_corte_cabos_id', 'tb_plano_corte_cabos_status', 'tb_plano_corte_cabos_rev']} for item in
                         ultima_rev.values()]
        penultima_rev = [{key: value if key != 'tb_plano_corte_cabos_id_bobina_id' else TbPlanoDeCorteArea.objects.filter(pk=value).first().tb_plano_corte_bobina_name
                          for key, value in item.items()
                          if key not in ['tb_plano_corte_cabos_id', 'tb_plano_corte_cabos_status', 'tb_plano_corte_cabos_rev']} for item in
                         penultima_rev.values()]

        # Caso as versões estem iguais significa que nada foi alterado
        status_current = f'Rev {revisao-1} - CONSOLIDADO' if ultima_rev == penultima_rev else f'Rev {revisao} - LIVRE'

    return status_current


@shared_task(bind=True, name='eletrica.utils.consolida_revisao_plano_de_corte')
def consolida_ou_restaura_revisao_plano_de_corte(self, action, tb_area, rev_plan_corte, debug=False):
    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(consolida_revisao_plano_de_corte)
        if action == 'consolidar':
            progress.set_progress(1, 5, 'Iniciando consolidação da revisão...')
        elif action == 'restaurar':
            progress.set_progress(1, 5, 'Iniciando restauração das alterações...')
        sleep(1)

    # Verifica se o plano de corte e cabos existem
    lista_plano_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area,
                                                          tb_plano_corte_rev=max(rev_plan_corte, default=None))
    lista_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__in=lista_plano_corte)
    lista_cabos_lixeira = TbPlanoDeCorteCabosLixeira.objects.filter(tb_plano_corte_cabos_id_bobina__in=lista_plano_corte)

    # Atualiza a última revisão de LIVRE para CONSOLIDADO
    if lista_cabos.exists():
        if action == 'consolidar':
            lista_cabos.filter(tb_plano_corte_cabos_status='LIVRE').update(tb_plano_corte_cabos_status='CONSOLIDADO')
        elif action == 'restaurar':
            # Primeiramente deleta os objetos livres alterados
            lista_cabos.filter(tb_plano_corte_cabos_status='LIVRE').delete()

    # Atualiza a última revisão de LIVRE para CONSOLIDADO
    if lista_plano_corte.exists():
        if action == 'consolidar':
            lista_plano_corte.filter(tb_plano_corte_status='LIVRE').update(tb_plano_corte_status='CONSOLIDADO')
        elif action == 'restaurar':
            lista_plano_corte.filter(tb_plano_corte_status='LIVRE').delete()

    # Se for restaurar busca os cabos novamente
    if action == 'restaurar':
        # Após atualiza a lista de cabos com base na última revisão consolidada
        lista_plano_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area,
                                                              tb_plano_corte_rev=max(rev_plan_corte,
                                                                                     default=None) - 1,
                                                              tb_plano_corte_status='CONSOLIDADO')
        lista_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__in=lista_plano_corte)
        lista_cabos_lixeira = TbPlanoDeCorteCabosLixeira.objects.filter(
            tb_plano_corte_cabos_id_bobina__in=lista_plano_corte)

    # Atualiza o status do celery
    if not debug:

        if action == 'consolidar':
            progress.set_progress(2, 5, 'Revisão encontrado, consolidação em andamento...')
        elif action == 'restaurar':
            progress.set_progress(2, 5, 'Revisão encontrado, restauração em andamento...')
        sleep(1)

    # Itera sobre os objetos originais e cria e salve novos objetos
    for index, objeto_original in enumerate(lista_cabos):
        # Atualiza o status do celery
        if not debug:
            if action == 'consolidar':
                progress.set_progress(3 + (index / len(lista_cabos)), 5,
                                      'Consolidando cabos - ' + str(index) + ' de ' + str(
                                          len(lista_cabos)))
            elif action == 'restaurar':
                progress.set_progress(3 + (index / len(lista_cabos)), 5,
                                      'Restaurando cabos - ' + str(index) + ' de ' + str(
                                          len(lista_cabos)))

        # Verifica se o plano de corte existe
        novo_obj_bobina, created = TbPlanoDeCorteArea.objects.get_or_create(
            tb_plano_corte_id_area=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_area,
            tb_plano_corte_id_class_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol,
            tb_plano_corte_id_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol,
            tb_plano_corte_id_sec=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec,
            tb_plano_corte_bobina_name=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name,
            tb_plano_corte_comprimento=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
            tb_plano_corte_formacao=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            tb_plano_corte_id_bobina=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_bobina,
            tb_plano_corte_rev=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_rev + 1,
            tb_plano_corte_status='LIVRE'
        )

        # Verifica se o cabo existe na bobina
        novo_obj_cabo, created = TbPlanoDeCorteCabos.objects.get_or_create(
            tb_plano_corte_cabos_id_bobina=novo_obj_bobina,
            tb_plano_corte_cabos_desc=objeto_original.tb_plano_corte_cabos_desc,
            tb_plano_corte_cabos_comp=objeto_original.tb_plano_corte_cabos_comp,
            tb_plano_corte_cabos_status='LIVRE',
            tb_plano_corte_cabos_rev=objeto_original.tb_plano_corte_cabos_rev
        )

    # Itera sobre os objetos originais e cria e salve novos objetos
    for index, objeto_original in enumerate(lista_cabos_lixeira):
        # Verifica se o plano de corte existe
        novo_obj_bobina = TbPlanoDeCorteArea.objects.get(
            tb_plano_corte_id_area=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_area,
            tb_plano_corte_id_class_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol,
            tb_plano_corte_id_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol,
            tb_plano_corte_id_sec=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec,
            tb_plano_corte_bobina_name=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name,
            tb_plano_corte_comprimento=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
            tb_plano_corte_formacao=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            tb_plano_corte_id_bobina=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_bobina,
            tb_plano_corte_rev=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_rev + 1,
            tb_plano_corte_status='LIVRE'
        )

        # Verifica se o cabo existe na lixeira
        novo_obj_lixeira, created = TbPlanoDeCorteCabosLixeira.objects.get_or_create(
            tb_plano_corte_cabos_id_bobina=novo_obj_bobina,
            tb_plano_corte_cabos_desc=objeto_original.tb_plano_corte_cabos_desc,
            tb_plano_corte_cabos_comp=objeto_original.tb_plano_corte_cabos_comp,
            tb_plano_corte_cabos_status='LIVRE',
            tb_plano_corte_cabos_rev=objeto_original.tb_plano_corte_cabos_rev
        )

    # Atualiza o status do celery
    if not debug:
        if action == 'consolidar':
            progress.set_progress(4, 5, 'Revisão consolidada!')
        elif action == 'restaurar':
            progress.set_progress(4, 5, 'Revisão restaurada!')


@shared_task(bind=True, name='eletrica.utils.consolida_revisao_plano_de_corte')
def consolida_revisao_plano_de_corte(self, tb_area, rev_plan_corte, debug=False):
    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(consolida_revisao_plano_de_corte)
        progress.set_progress(1, 5, 'Iniciando consolidação da revisão...')
        sleep(1)

    # Verifica se o plano de corte e cabos existem
    lista_plano_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area,
                                                          tb_plano_corte_rev=max(rev_plan_corte, default=None))
    lista_cabos = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__in=lista_plano_corte)

    # Atualiza a última revisão de LIVRE para CONSOLIDADO
    if lista_plano_corte.exists():
        lista_plano_corte.filter(tb_plano_corte_status='LIVRE').update(tb_plano_corte_status='CONSOLIDADO')

    # Atualiza a última revisão de LIVRE para CONSOLIDADO
    if lista_cabos.exists():
        lista_cabos.filter(tb_plano_corte_cabos_status='LIVRE').update(tb_plano_corte_cabos_status='CONSOLIDADO')

    # Atualiza o status do celery
    if not debug:
        progress.set_progress(2, 5, 'Revisão encontrado, consolidação em andamento...')
        sleep(1)

    # Itera sobre os objetos originais e cria e salve novos objetos
    for index, objeto_original in enumerate(lista_cabos):
        # Atualiza o status do celery
        if not debug:
            progress.set_progress(3 + (index / len(lista_cabos)), 5,
                                  'Consolidando cabos - ' + str(index) + ' de ' + str(
                                      len(lista_cabos)))

        # Verifica se o plano de corte existe
        novo_obj_bobina, created = TbPlanoDeCorteArea.objects.get_or_create(
            tb_plano_corte_id_area=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_area,
            tb_plano_corte_id_class_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol,
            tb_plano_corte_id_isol=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol,
            tb_plano_corte_id_sec=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec,
            tb_plano_corte_bobina_name=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name,
            tb_plano_corte_comprimento=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
            tb_plano_corte_formacao=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            tb_plano_corte_id_bobina=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_bobina,
            tb_plano_corte_rev=objeto_original.tb_plano_corte_cabos_id_bobina.tb_plano_corte_rev + 1,
            tb_plano_corte_status='LIVRE'
        )

        # Verifica se o cabo existe na bobina
        novo_obj_cabo, created = TbPlanoDeCorteCabos.objects.get_or_create(
            tb_plano_corte_cabos_id_bobina=novo_obj_bobina,
            tb_plano_corte_cabos_desc=objeto_original.tb_plano_corte_cabos_desc,
            tb_plano_corte_cabos_comp=objeto_original.tb_plano_corte_cabos_comp,
            tb_plano_corte_cabos_status='LIVRE',
            tb_plano_corte_cabos_rev=objeto_original.tb_plano_corte_cabos_rev
        )

    # Atualiza o status do celery
    if not debug:
        progress.set_progress(4, 5, 'Revisão consolidada!')


def obter_chave_por_valor(dicionario, valor_procurado):
    for chave, valor in dicionario.items():
        if valor == valor_procurado:
            return chave
    return None


def format_code_terminal_a1mat(os_numero, secao):
    try:
        # Faz a consulta no modelo para definir o tipo do terminal
        obj_tipo_term = TbImportacaoTerminais.objects.filter(tb_imp_term_id_os__tb_os_p_num=os_numero,
                                                             tb_imp_term_sec__gte=secao).first()

        # Busca o último caracter
        section_filtered = obter_chave_por_valor(dict_secao_cod_a1mat, secao)

        # Pega tipo de terminal
        if obj_tipo_term:
            terminal = obj_tipo_term.tb_imp_term_tipo_curto[0:9] + section_filtered
        else:
            obj_tipo_term = TbImportacaoTerminais.objects.filter(tb_imp_term_id_os__tb_os_p_num=os_numero,
                                                                 tb_imp_term_sec__lt=secao).first()
            terminal = obj_tipo_term.tb_imp_term_tipo_longo[0:9] + section_filtered if obj_tipo_term else '-'

        if not len(terminal) == 10:
            return '-'

        # Busca materiais com base no código
        list_material = TbMaterial.objects.filter(material_code__icontains=terminal)

        # Cria dicionário de materiais vazio
        dict_furos = {}

        for material in list_material:
            match = re.search(r'FURO (\d+,\d+)MM', material.material_dimension)
            if match:
                valor_furo = float(match.group(1).replace(',', '.'))
                dict_furos[material.material_code] = valor_furo

        if dict_furos:
            code = max(dict_furos, key=dict_furos.get)
            return code

    except Exception as e:
        print(f"Erro ao buscar terminal: {str(e)}")
        return '-'


def find_code_a1mat_registered(Os, obj_list_cabos: TbListaCabosTags, obj_tag, type_sec):
    # Busca objeto OS, Objeto Função e a string Tipo do cabo
    tb_os = TbOsProjeto.objects.get(tb_os_p_num=Os)
    funcao_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos
    func_geral = funcao_os.tb_fos_id_fg
    tipo_cabo = obj_list_cabos.tb_lc_tags_nivel_tensao
    sig_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_sos
    acess_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_acess_os
    list_form = ['1 x 1', '1 x 2', '1 x 3', '1 x 3 + sh', '1 x 4', '1 x 5']
    name_col_tb_import = ['tb_imp_cod_unipolar', 'tb_imp_cod_bipolar', 'tb_imp_cod_tripolar',
                          'tb_imp_cod_shield', 'tb_imp_cod_tetrapolar', 'tb_imp_cod_pentapolar']
    form_cabo = obj_list_cabos.tb_lc_tags_form_cabo
    sec_nc_mm2 = obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2 if type_sec == 'PLANO CORTE' else obj_tag
    dict_filtered = obter_chave_por_valor(dict_secao_cod_a1mat, sec_nc_mm2)
    code = '-'
    try:
        # Verifica se o tipo do cabo é terra e se o código possui 10 caracteres.
        if tipo_cabo == 'TERRA':
            cabos_terra = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=tb_os.pk).first().tb_imp_cabos_cod_terra
            if len(cabos_terra) == 10:
                code = cabos_terra + dict_filtered
                return code
            else:
                return '-'

        # Verifica se o tipo do cabo é neutro e se o código possui 10 caracteres.
        elif tipo_cabo == 'NEUTRO':
            cabos_neutro = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=tb_os.pk).first().tb_imp_cabos_cod_neutro
            if len(cabos_neutro) == 10:
                code = cabos_neutro + dict_filtered
                return code
            else:
                return '-'

        # Se diferente de terra e neutro resta apenas cabos de alimentação.
        else:
            # Verifica se a formação do cabo esta no padrão correto
            if form_cabo in list_form and (func_geral.tb_fg_tipo == 'ALIMENTACAO'):
                # Obtém o índice da formação que atende ao filtro
                index_filtered = next((i for i, item in enumerate(list_form) if item == form_cabo), None)

                # Se encontrar o índice filtrado
                if index_filtered is not None:
                    col_formacao = name_col_tb_import[index_filtered]
                else:
                    return '-'

            code = '-'
            if func_geral.tb_fg_tipo == 'ALIMENTACAO':
                for cabos_alim in TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=funcao_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = getattr(cabos_alim, col_formacao, None)
                        if len(code) == 10:
                            code = code + dict_filtered
                            return code
                        else:
                            continue
                    else:
                        continue

            elif func_geral.tb_fg_tipo == 'SINAL':
                for cabos_alim in TbImportacaoSinais.objects.filter(tb_imp_sin_id_os=sig_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = cabos_alim.tb_imp_cod_sinais
                        if len(code) == 11:
                            return code
                        else:
                            continue
                    else:
                        continue
                return code
            else:
                for cabos_alim in TbImportacaoAcessorios.objects.filter(tb_imp_acess_id_os=acess_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = cabos_alim.tb_imp_cod_acess
                        if len(code) == 11:
                            return code
                        else:
                            continue
                    else:
                        continue
                return code

    except Exception as e:
        print(f"Erro ao buscar código: {str(e)}")
        return '-'
    return code


# Função para aplicar as condições de multiplicação
def multiplicar_contagem_por_formacao(formacao):
    if '1 x 1' in formacao:
        return 2 * 1
    elif '1 x 2' in formacao:
        return 2 * 2
    elif '1 x 3' in formacao:
        return 2 * 3
    elif '1 x 3 + sh' in formacao:
        return 2 * 4
    elif '1 x 4' in formacao:
        return 2 * 4
    elif '1 x 5' in formacao:
        return 2 * 5
    else:
        return 1  # Valor padrão se a formação não corresponder a nenhuma condição


@shared_task(bind=True, name='eletrica.plano_de_corte.export_list_material_plano_de_corte')
def export_list_material_plano_de_corte(self, num_os, area, debug=False):
    """
    Esta função percorre o modelo Excel de Plano de corte
    e cadastra os valores conforme a validação do preenchimento
    """
    # Cria dicionário e lista de erros vazio
    dict_errors = {}
    list_error = []

    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(export_list_material_plano_de_corte)
        progress.set_progress(1, 5, 'Buscando dados...')
        sleep(1)

    try:
        # Busca a area e a última revisão consolidada do plano de corte
        tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=num_os)
        plano_current = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area[0].pk, tb_plano_corte_status='CONSOLIDADO')

        if not plano_current.exists():
            return {'error': f"Plano de corte não encontrado, não é possivel gerar a lista!"}
        else:
            obj_rev_plan = plano_current.values('tb_plano_corte_rev').distinct().order_by('-tb_plano_corte_rev')[:1]
            plano_de_corte = TbPlanoDeCorteArea.objects.filter(
                tb_plano_corte_id_area=tb_area[0].pk,
                tb_plano_corte_rev=obj_rev_plan[0]['tb_plano_corte_rev'])

            # Atualiza o status do celery
            if not debug:
                progress.set_progress(2, 5, 'Verificando plano de corte...')
                sleep(1)

            # Cria dataframe dos cabos CONSOLIDADOS no plano
            df_plano_corte = pd.DataFrame([(
                find_code_a1mat_registered(num_os, obj_list_cabos_tag, obj_tag, 'PLANO CORTE'),
                obj_tag.tb_plano_corte_cabos_comp,
                obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id)
                for obj_tag in TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina__tb_plano_corte_id__in=[i.pk for i in plano_de_corte])
                for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=obj_tag.tb_plano_corte_cabos_desc)
                ], columns=['CODE', 'COMP', 'ID_PLANO'])

            # Itera sobre as linhas do DataFrame verificando códigos não encontrados
            list_code_not_found = list({row['ID_PLANO'] for index, row in df_plano_corte.iterrows() if '-' in row['CODE']})

            # Verifica se houve cabos não encontrados
            if list_code_not_found:
                # Remove as linhas onde a coluna 'CODE' contém '-'
                df_plano_corte = df_plano_corte.loc[df_plano_corte['CODE'] != '-']

                # Itera sobre cabos não encontrados
                for i in list_code_not_found:
                    # Busca a configuração não encontrada e adiciona a lista de erros
                    code_not_found = TbPlanoDeCorteArea.objects.filter(pk=i).first()
                    isol = code_not_found.tb_plano_corte_id_isol.tb_isol_material
                    class_isol = code_not_found.tb_plano_corte_id_class_isol.tb_list_ci_desc
                    form = code_not_found.tb_plano_corte_formacao
                    secao = code_not_found.tb_plano_corte_id_sec.tb_sec_nc_mm2
                    code = code_not_found.tb_plano_corte_bobina_name
                    list_error.append(f"Configuração de cabo (Isol.: '{isol}' | Cl. Isol.:'{class_isol}' | Form.:'{form}' | Seção:'{secao}') para a bobina ('{code}') não encontrada.")

            # Verifica se o plano não esta vazio
            if df_plano_corte.empty:
                return dict_errors
            else:
                # Atualiza o status do celery
                if not debug:
                    progress.set_progress(3, 5, 'Tratando dados antes de preencher o arquivo...')
                    sleep(1)

                # Cria dataframe dos terminais filtrado pelos cabos encontrados
                df_terminais = pd.DataFrame([(
                    obj_tag.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                    obj_tag.tb_plano_corte_formacao)
                    for obj_tag in plano_de_corte
                    if obj_tag.tb_plano_corte_id in list(set(df_plano_corte['ID_PLANO'].tolist()))
                ], columns=['SECAO', 'FORMACAO'])

                # Agrupa pelo valor da soma da coluna 'COMP'
                df_terminais = df_terminais.groupby(['SECAO', 'FORMACAO']).size().reset_index(name='CONTAGEM')

                # Adiciona a coluna código do terminal
                df_terminais['CODE'] = [format_code_terminal_a1mat(num_os, secao) for secao in df_terminais['SECAO']]

                # Aplica a função à coluna 'FORMACAO' e cria uma nova coluna 'QTD_TERMINAIS'
                df_terminais['QTD_TERMINAIS'] = df_terminais['FORMACAO'].apply(multiplicar_contagem_por_formacao)

                # Remove as colunas 'SECAO' e 'FORMACAO' do dataframe de terminais
                df_terminais = df_terminais.drop(['SECAO', 'FORMACAO', 'CONTAGEM'], axis=1)

                # Remove a coluna 'ID_PLANO' do plano de corte
                df_plano_corte = df_plano_corte.drop(['ID_PLANO'], axis=1)

                # Renomear dataframe de cabos e terminais
                df_plano_corte = df_plano_corte.rename(columns={'COMP': 'UNIDADE'})
                df_terminais = df_terminais.rename(columns={'QTD_TERMINAIS': 'UNIDADE'})

                # Unir dataframes de ambos e terminais
                df_plano_corte = pd.concat([df_plano_corte, df_terminais], ignore_index=True)

                # Agrupar por la columna 'code' y sumar las unidades para cada código
                df_plano_corte = df_plano_corte.groupby('CODE')['UNIDADE'].sum().reset_index()

                # Cria dataframe de materiais
                df_plano_corte = pd.DataFrame([(
                    i.material_code,
                    '-',
                    i.material_long_desc,
                    i.material_unit,
                    row['UNIDADE'],
                    '-',
                    '-',
                    '-',
                    '-',
                    row['UNIDADE'])
                    for index, row in df_plano_corte.iterrows()
                    for i in TbMaterial.objects.filter(material_code=row['CODE'])])

                # Adiciona coluna index
                df_plano_corte.insert(0, 'INDEX', df_plano_corte.index + 1)


                # Cria pasta temporária
                temp = create_path()

                # Caminho do template excel
                pasta_atual = r'C:\A1fer\htdocs\a1ferramentas\templates\eletrica\template_lista_materiais.xlsx'

                # Copia o arquivo template para a nova pasta
                excel_new_file = os.path.join(temp, 'template_lista_materiais.xlsx')
                shutil.copy(pasta_atual, excel_new_file)

                # Carrega o arquivo Excel com o openpyxl
                wb = openpyxl.load_workbook(excel_new_file)

                # Define o nome da folha
                sheet_name = 'Lista Materiais'

                # Seleciona a planilha para escrever os dados
                sheet = wb[sheet_name]

                # Escreve o DataFrame no Excel a partir da célula B12
                start_row = 10
                start_col = 1
                for r_idx, row in enumerate(df_plano_corte.values):
                    # Atualiza o status do celery
                    if not debug:
                        progress.set_progress(4 + (r_idx / len(df_plano_corte.index)), 5,
                                              'Preenchendo linhas - ' + str(r_idx) + ' de ' + str(len(df_plano_corte.index)))
                        sleep(100 / 1000)
                    for c_idx, value in enumerate(row):
                        cell = sheet.cell(row=r_idx + start_row, column=c_idx + start_col, value=value)

                        # Identifica se é a primeira célula na linha
                        if c_idx == 3:
                            # Centraliza o texto nas células
                            cell.alignment = Alignment(horizontal='left', vertical='center', wrapText=True)
                        else:
                            # Centraliza o texto nas células
                            cell.alignment = Alignment(horizontal='center', vertical='center', wrapText=True)

                        # Adiciona bordas às células
                        cell.border = Border(left=Side(style='thin'),
                                             right=Side(style='thin'),
                                             top=Side(style='thin'),
                                             bottom=Side(style='thin'))

                        # Define a fonte para Arial tamanho 8
                        cell.font = Font(name='Arial', size=8, bold=False)

                        # Quebra de linha automática para conteúdo longo
                        # cell.alignment.wrap_text = True

                # Salva as alterações no arquivo
                wb.save(excel_new_file)

                name_file = os.path.join(temp, 'Lista de erros encontrados.txt')

                for erro in list_error:
                    with open(name_file, "a") as arquivo:
                        arquivo.write(erro + '\n')

                zip_file = zip_path(temp)

                return {'info': [zip_file, 'Êxito na exportação de materiais. Fazendo download do arquivo...']}

    except Exception as e:
        return {'error': f"Falha na geração da lista de materiais. Erro: {str(e)}"}


def busca_tags_lista_cabos(tb_ligacao, list_tags):
    # Busca rotas com base na ligação
    tb_rota = TbRotaPdms.objects.filter(tb_r_pdms_id_lig__in=tb_ligacao)

    # Verifica se não existe a Rota
    if tb_rota.exists():
        tb_lista_tag = TbListaCabos.objects.filter(
            tb_lista_cabos_id_lig__in=[i.tb_r_pdms_id_lig for i in tb_rota])

        # Busca as Tag's com base na rota
        tb_lista_tag = [obj_tag.tb_lc_tags_tag_cabo
                        for obj_tag in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=tb_lista_tag)
                        if obj_tag.tb_lc_tags_tag_cabo not in list_tags]

        # Junta as duas listas de TAG's de rotas e ligação sem rotas
        tb_lista_tag = tb_lista_tag + list_tags
    else:
        tb_lista_tag = list_tags

    return tb_lista_tag


def busca_novos_cabos_nao_configurados(tb_area, df_plano_corte, list_tags, list_error):
    """
    Função para buscar e adicionar novos cabos ao plano de corte
    exceto os cabos ja existentes no plano.
    """
    filtered_tags = [value for value in list_tags if value not in df_plano_corte['CIRCUITO'].tolist()]
    if len(filtered_tags) == 0:
        return False

    # Cria dataframe do plano de corte com cabos da lista de cabos
    df_plano_corte = pd.DataFrame([(obj_tag.tb_lc_tags_tag_cabo,
                                    TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[
                                        0].tb_isol_id,
                                    TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[
                                        0].tb_isol_material,
                                    TbListClasseIsol.objects.filter(
                                        tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0',
                                                                                              '').replace(
                                            ' KV', '') + ' KV')[0].tb_list_ci_id,
                                    TbListClasseIsol.objects.filter(
                                        tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0',
                                                                                              '').replace(
                                            ' KV', '') + ' KV')[0].tb_list_ci_desc,
                                    obj_tag.tb_lc_tags_form_cabo,
                                    obj_tag.tb_lc_tags_sec_calc,
                                    TbSecaoNominalCabos.objects.filter(
                                        tb_sec_nc_mm2=obj_tag.tb_lc_tags_sec_calc)[
                                        0].pk,
                                    obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                    get_distance_for_use_parameter(obj_list_cabos.tb_lista_cabos_id_lig),
                                    TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                   obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                   tb_tc_f_id_os__tb_os_p_num=tb_area[0].tb_area_id_os_p.pk)[
                                        0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(
                                        tb_tc_f_id_tc=
                                        obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                        tb_tc_f_id_os__tb_os_p_num=tb_area[0].tb_area_id_os_p.pk).exists() else 0,
                                    False, '-', 0)
                                   for obj_tag in
                                   TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo__in=filtered_tags)
                                   for obj_list_cabos in TbListaCabos.objects.filter(
            tb_lista_cabos_id=obj_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)], columns = ['CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC', 'FORMAÇÃO',
                                      'SEÇÃO (mm²)', 'ID_SECAO', 'ORIGEM', 'COMP', 'FOLGA',
                                      'TACHADO', 'NOTAS', 'REV'])

    # Percorre o Dataframe buscando as Bobinas compativeis
    df_plano_corte, list_error_ = adiciona_bobina_compativel(df_plano_corte, list_error, tb_area[0].tb_area_id_os_p.tb_os_p_num)

    if not df_plano_corte['ID_BOBINA'].isna().all():
        # Remove as linhas com nan
        df_plano_corte = df_plano_corte.dropna()

        # Ordena cabos do plano de corte
        df_plano_corte = df_plano_corte.sort_values(by=['ID_BOBINA', 'ID_SECAO', 'FORMAÇÃO', 'CIRCUITO'])

        # Primeiramente percorre plano de corte buscando bobinas compativeis,
        # caso não encontre cria uma nova e sobe o sequencial
        df_plano_corte = dimensiona_bobinas_lista_cabos(df_plano_corte, tb_area)

        # Por último cadastra os cabos em novas bobinas
        # Iterar pelas linhas do dataframe para salvar os dados tratados
        for index, row in df_plano_corte.iterrows():
            # Pega o maior valor para o agrupamento com base no nome da bobina
            name_bobina = row['NAME_BOBINA']
            group_df = df_plano_corte[df_plano_corte['NAME_BOBINA'] == name_bobina]
            max_value = group_df['TOTAL'].max()

            # Registra os dados no banco
            register_datas_plano_de_corte_in_db(row, max_value, name_bobina, tb_area)

        return True

    else:
        return False


def compare_info_plan_corte_with_list_cable(tb_area, status, list_error):
    try:
        tb_cabos_utilizados = TbPlanoDeCorteCabos.objects.filter(
                tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=tb_area[0].pk)

        # Cria dataframe do plano de corte
        df_plano_corte = pd.DataFrame([(
            obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
            obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
            obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
            obj_tag.tb_plano_corte_cabos_desc,
            obj_tag.tb_plano_corte_cabos_comp
            )
            for obj_tag in tb_cabos_utilizados
        ], columns=['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'ID_SECAO', 'TAG', 'COMP'])

        # Cria dataframe da lista de cabos
        df_lista_cabos = pd.DataFrame([(
            TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[0].tb_isol_id,
            TbListClasseIsol.objects.filter(tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0', '').replace(
                                                ' KV', '') + ' KV')[0].tb_list_ci_id,
            obj_tag.tb_lc_tags_form_cabo,
            TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2=obj_tag.tb_lc_tags_sec_calc)[0].pk,
            obj_tag.tb_lc_tags_tag_cabo,
            get_distance_for_use_parameter(obj_list_cabos.tb_lista_cabos_id_lig)
            )
            for obj_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo__in=[i.tb_plano_corte_cabos_desc for i in tb_cabos_utilizados])
            for obj_list_cabos in TbListaCabos.objects.filter(
                tb_lista_cabos_id=obj_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
        ], columns=['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'ID_SECAO', 'TAG', 'COMP'])

        # Ordena cabos do plano de corte
        df_plano_corte = df_plano_corte.sort_values(by=['ID_SECAO', 'FORMAÇÃO', 'TAG'])

        # Ordena cabos da lista de cabos
        df_lista_cabos = df_lista_cabos.sort_values(by=['ID_SECAO', 'FORMAÇÃO', 'TAG'])

        # Mescla os DataFrames com base na coluna 'TAG'
        merged_df = pd.merge(df_plano_corte, df_lista_cabos, on='TAG', suffixes=('_df_plano_corte', '_df_lista_cabos'), how='inner')

        # Comparar as colunas e cria um novo DataFrame com as linhas diferentes
        diference_df = merged_df[
            (merged_df['TIPO_df_plano_corte'] != merged_df['TIPO_df_lista_cabos']) |
            (merged_df['CL. ISOLAÇÃO_df_plano_corte'] != merged_df['CL. ISOLAÇÃO_df_lista_cabos']) |
            (merged_df['FORMAÇÃO_df_plano_corte'] != merged_df['FORMAÇÃO_df_lista_cabos']) |
            (merged_df['ID_SECAO_df_plano_corte'] != merged_df['ID_SECAO_df_lista_cabos']) |
            (merged_df['COMP_df_plano_corte'] != merged_df['COMP_df_lista_cabos'])
            ]

        if not diference_df.empty:
            # Seleciona as colunas necessárias do DataFrame
            diference_df = diference_df[['TAG', 'TIPO_df_lista_cabos', 'CL. ISOLAÇÃO_df_lista_cabos',
            'FORMAÇÃO_df_lista_cabos', 'ID_SECAO_df_lista_cabos', 'COMP_df_lista_cabos']]

            # Renomeia colunas
            diference_df.rename(columns={'TAG': 'CIRCUITO',
                                         'TIPO_df_lista_cabos': 'TIPO',
                                         'CL. ISOLAÇÃO_df_lista_cabos': 'CL. ISOLAÇÃO',
                                         'FORMAÇÃO_df_lista_cabos': 'FORMAÇÃO',
                                         'ID_SECAO_df_lista_cabos': 'ID_SECAO',
                                         'COMP_df_lista_cabos': 'COMP'
                                         }, inplace=True)

            # Busca Folga conforme o cabo
            diference_df['FOLGA'] = [
                TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                               obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                               tb_tc_f_id_os=tb_area[0].tb_area_id_os_p.pk)[
                    0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                             obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                             tb_tc_f_id_os=tb_area[
                                                                                 0].tb_area_id_os_p.pk).exists() else 0
                for index, row in diference_df.iterrows()
                for obj_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=row['CIRCUITO'],
                                                               tb_lc_tags_isol=TbIsol.objects.get(pk=row['TIPO']).tb_isol_material,
                                                               tb_lc_tags_class_isol=TbListClasseIsol.objects.filter(tb_list_ci_id=row['CL. ISOLAÇÃO'])[0].tb_list_ci_desc,
                                                               tb_lc_tags_form_cabo=row['FORMAÇÃO'],
                                                               tb_lc_tags_sec_calc=TbSecaoNominalCabos.objects.get(
                                                                   pk=row['ID_SECAO']).tb_sec_nc_mm2)
                for obj_list_cabos in
                TbListaCabos.objects.filter(tb_lista_cabos_id=obj_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
            ]

            # Percorre o dataframe e adiciona as bobinas compativeis
            df_plano_corte, list_error_ = adiciona_bobina_compativel(diference_df, list_error, tb_area[0].tb_area_id_os_p.tb_os_p_num)
            list_error.extend(list_error_)
            if len(list_error) != 0:
                return False, list_error

            # Primeiramente percorre plano de corte buscando bobinas compativeis,
            # caso não encontre cria uma nova e sobe o sequencial
            df_plano_corte = dimensiona_bobinas_lista_cabos(df_plano_corte, tb_area)

            # Em segundo lugar registra o histórico de exclusão do cabo
            for circuito in diference_df['CIRCUITO'].tolist():

                seach_items_delete = TbPlanoDeCorteCabos.objects.filter(
                    tb_plano_corte_cabos_desc__in=circuito)

                # Se o cabo não existe mais na bobina, registra o histórico e deleta
                if seach_items_delete.exists():
                    for i in seach_items_delete:
                        obj_lixeira = TbPlanoDeCorteCabosLixeira.objects.filter(
                            tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                            tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc)
                        if not obj_lixeira.exists():
                            # Registra o histórico de exclusão do cabo
                            obj_lixeira = TbPlanoDeCorteCabosLixeira(
                                tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                                tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc,
                                tb_plano_corte_cabos_comp=i.tb_plano_corte_cabos_comp,
                                tb_plano_corte_cabos_status=i.tb_plano_corte_cabos_status,
                                tb_plano_corte_cabos_rev=i.tb_plano_corte_cabos_rev)
                            obj_lixeira.save()

                    seach_items_delete.delete()

            # Por último cadastra os cabos em novas bobinas
            # Iterar pelas linhas do dataframe para salvar os dados tratados
            for index, row in df_plano_corte.iterrows():

                # Pega o maior valor para o agrupamento com base no nome da bobina
                name_bobina = row['NAME_BOBINA']
                group_df = df_plano_corte[df_plano_corte['NAME_BOBINA'] == name_bobina]
                max_value = group_df['TOTAL'].max()

                # Registra os dados no banco
                register_datas_plano_de_corte_in_db(row, max_value, name_bobina, tb_area)

            return True, list_error
        return False, list_error
    except Exception as e:
        list_error.append(f"Falha na verificação de informações de cabos alterados. Erro: {str(e)}")
        return False, list_error


def verifica_se_bobina_e_compativel(os_obj: TbOsProjeto, tag_lista_cabo):

    list_error = list()
    obj_lista_cabos_tag = TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=tag_lista_cabo,
                                                          tb_lc_tags_id_lc__tb_lista_cabos_id_lig__tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=os_obj)
    if not obj_lista_cabos_tag.exists():
        return False, f'Não foi encontrado TAG para o cabo {tag_lista_cabo}'
    else:
        obj_lista_cabos_tag = obj_lista_cabos_tag.first()

    func_os = obj_lista_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos
    tipo_alim = func_os.tb_fos_id_fg.tb_fg_tipo
    class_isolacao = obj_lista_cabos_tag.tb_lc_tags_isol
    formacao_cabo = obj_lista_cabos_tag.tb_lc_tags_form_cabo
    isolacao = obj_lista_cabos_tag.tb_lc_tags_class_isol
    signal_obj = obj_lista_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_sos
    acces_obj = obj_lista_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_acess_os
    seccao_cabo = obj_lista_cabos_tag.tb_lc_tags_sec_calc
    folga_cabo = get_folga_cabo(obj_lista_cabos_tag.tb_lc_tags_id_lc, os_obj)
    dist_ligacao_rota = get_distance_for_use_parameter(obj_lista_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig)
    sig_name = ''
    acces_name = ''
    if signal_obj:
        sig_name = f' Nome Sinal: {signal_obj.tb_sos_id_sinais.tb_sinais_nome} | '
    if acces_obj:
        acces_name = f' Nome Acessório: {acces_obj.tb_acess_os_id_acess.tb_acess_nome} | '

    # Busca código do material com base na OS, objeto_cabo, seção e tipo da pesquisa
    code_material = find_code_a1mat_registered(os_obj.tb_os_p_num, obj_lista_cabos_tag, seccao_cabo, 'BOBINA')
    if code_material == '-':
        erro = f"Código da bobina para configuração (Nome Func: {func_os.tb_fos_id_fg.tb_fg_nome} | {sig_name}{acces_name} | Isol.: '{isolacao}' | Cl. Isol.:'{class_isolacao}' | Form.:'{formacao_cabo}' | Tipo ALIM/SINAL -> {tipo_alim} | Seção:'{seccao_cabo}') no cabo ('{tag_lista_cabo}') não encontrado. \n"
        return True, erro

    # Filtra bobina pelas características elétricas e fabricante na OS
    list_fabricantes_os = TbFabricantesOs.objects.filter(tb_fab_os_id_os=os_obj)
    list_fab_in_os = [fab.tb_fab_os_id_fabg for fab in list_fabricantes_os]
    td_bobina = TbBobinas.objects.filter(tb_bobinas_coda1=code_material, tb_bobinas_id_fabg__in=list_fab_in_os)

    if not td_bobina.exists():
        erro = f"Configuração de bobina (Isol.: '{isolacao}' | Cl. Isol.:'{class_isolacao}' | Form.:'{formacao_cabo}' | Seção:'{seccao_cabo}') para o cabo ('{tag_lista_cabo}') não encontrada. \n"
        return True, erro
    else:
        td_bobina = td_bobina.first()

    if (dist_ligacao_rota + (dist_ligacao_rota * folga_cabo)) > td_bobina.tb_bobinas_comprimento:
        erro = f"Comprimento do cabo ('{tag_lista_cabo} - {dist_ligacao_rota}'m) maior que o máximo da bobina ({td_bobina.tb_bobinas_comprimento}m). \n"
        return True, erro

    return False, ''


def get_folga_cabo(obj_lista_cabos: TbListaCabos, os_obj: TbOsProjeto):
    obj_folga = TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=obj_lista_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                   tb_tc_f_id_os=os_obj)
    if obj_folga.exists():
        obj_folga = obj_folga.first()
        folga_cabo = obj_folga.tb_tc_f_folga / 100
    else:
        folga_cabo = 0

    return folga_cabo


def adiciona_bobina_compativel(df_plano_corte, list_error, Os):
    for index, row in df_plano_corte.iterrows():
        # Busca objeto cabo com base na tag
        obj_list_cabos_tag = TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=row['CIRCUITO']).first()
        func_os = obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos
        tipo_alim = func_os.tb_fos_id_fg.tb_fg_tipo
        signal_obj = obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_sos
        acces_obj = obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_acess_os
        sig_name = ''
        acces_name = ''
        if signal_obj:
            sig_name = f' Nome Sinal: {signal_obj.tb_sos_id_sinais.tb_sinais_nome} | '
        if acces_obj:
            acces_name = f' Nome Acessório: {acces_obj.tb_acess_os_id_acess.tb_acess_nome} | '

        # Busca código do material com base na OS, objeto_cabo, seção e tipo da pesquisa
        code_material = find_code_a1mat_registered(Os, obj_list_cabos_tag, row['SEÇÃO (mm²)'], 'BOBINA')
        if code_material == '-':

            erro = f"Código da bobina para configuração (Nome Func: {func_os.tb_fos_id_fg.tb_fg_nome} | {sig_name}{acces_name}Isol.: '{row['TIPO_DESC']}' | Cl. Isol.:'{row['CL_ISOL_DESC']}' | Form.:'{row['FORMAÇÃO']}' | Tipo ALIM/SINAL -> {tipo_alim} | Seção:'{row['SEÇÃO (mm²)']}') no cabo ('{row['CIRCUITO']}') não encontrado. \n"
            list_error.append(erro)
        else:
            # Filtra bobina pelas características elétricas e fabricante na OS
            list_fabricantes_os = TbFabricantesOs.objects.filter(tb_fab_os_id_os__tb_os_p_num=Os)
            list_fab_in_os = [fab.tb_fab_os_id_fabg for fab in list_fabricantes_os]
            td_bobina = TbBobinas.objects.filter(tb_bobinas_coda1=code_material, tb_bobinas_id_fabg__in=list_fab_in_os)

            # Verifica se a bobina não existe
            if not td_bobina.exists():
                erro = f"Configuração de bobina (Isol.: '{row['TIPO_DESC']}' | Cl. Isol.:'{row['CL_ISOL_DESC']}' | Form.:'{row['FORMAÇÃO']}' | Seção:'{row['SEÇÃO (mm²)']}') para o cabo ('{row['CIRCUITO']}') não encontrada. \n"
                list_error.append(erro)
                df_plano_corte.at[index, 'ID_BOBINA'] = None
                df_plano_corte.at[index, 'COMP_BOBINA'] = None
            else:
                # Verifica se o tamanho do cabo não é maior que a bobina
                if (row['COMP'] + (row['COMP'] * row['FOLGA'])) > td_bobina.first().tb_bobinas_comprimento:
                    erro = f"Comprimento do cabo ('{row['CIRCUITO']} - {row['COMP']}'m) maior que o máximo da bobina ({td_bobina.first().tb_bobinas_comprimento}m). \n"
                    list_error.append(erro)

                else:
                    # Cria lista de códigos caso encontre mais de uma bobina e string de erros
                    list_codea1 = [i.tb_bobinas_coda1 for i in td_bobina]
                    list_codea1_error = ", ".join(list_codea1)

                    # Compara código da bobina com o cadastro de códigos A1mat
                    if not code_material in list_codea1:
                        erro = f"Código da bobina cadastrada ({list_codea1_error}), diferente do cadastro de importação ({code_material}). \n"
                        list_error.append(erro)

                    else:
                        # Filtra a bobina compatível
                        td_bobina = [i for i in td_bobina if i.tb_bobinas_coda1 in list_codea1][0]

                        # Adiciona bobinas compativeis com base na OS
                        df_plano_corte.at[index, 'ID_BOBINA'] = td_bobina.tb_bobinas_id
                        df_plano_corte.at[index, 'COMP_BOBINA'] = td_bobina.tb_bobinas_comprimento
                        df_plano_corte.at[index, 'VEIAS'] = get_colors_cables_a1mat(td_bobina.tb_bobinas_coda1)

    return df_plano_corte, list_error


def return_veia_in_cabo(ObjArea, tag_cabo_gerado):
    plan_cortes_cabo = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_desc=tag_cabo_gerado, tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=ObjArea)
    if plan_cortes_cabo.exists():
        plan_cortes_cabo = plan_cortes_cabo[first_element_queryset]
        veias_plan_cortes = get_colors_cables_a1mat(plan_cortes_cabo.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_bobina.tb_bobinas_coda1)
        return veias_plan_cortes
    return '-'



def download_plano_de_corte(Os, tb_area, revision):
    """
    Função para buscar o plano de corte, tratar e fazer o download.
    - Parâmetros: OS e Area.
    - Retorno: Arquivo Microsoft excel e txt de erros para Download.
    """

    # Cria lista de erros vazia
    list_error = []
    obj_area_plan = TbPlanoDeCorteCabos.objects.filter(
        tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=tb_area[0].pk,
        tb_plano_corte_cabos_id_bobina__tb_plano_corte_rev=int(revision),
    )

    # Cria dataframe auxiliar com base na tag do cabo
    df_plano_corte = pd.DataFrame([(
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name,
        obj_tag.tb_plano_corte_cabos_comp,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
        obj_tag.tb_plano_corte_cabos_desc,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
        obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
        get_colors_cables_a1mat(find_code_a1mat_registered(Os, obj_list_cabos_tag, obj_tag, 'PLANO CORTE')),
        find_code_a1mat_registered(Os, obj_list_cabos_tag, obj_tag, 'PLANO CORTE'),
        obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
        TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                      obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                      tb_tc_f_id_os__tb_os_p_num=Os)[
           0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                    obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                    tb_tc_f_id_os__tb_os_p_num=Os) else 0,

        False, '-', obj_tag.tb_plano_corte_cabos_rev)
        for obj_tag in obj_area_plan
        for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=obj_tag.tb_plano_corte_cabos_desc)
        for obj_list_cabos in TbListaCabos.objects.filter(
            tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
                                  ], columns=['NAME_BOBINA', 'COMP', 'TOTAL',
                                              'CIRCUITO', 'TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO',
                                              'VEIAS', 'CÓDIGO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

    # Verifica se existe cabos na lixeira e mergea
    if TbPlanoDeCorteCabosLixeira.objects.all().exists():
        # Cria dataframe auxiliar com base na tag da lixeira
        df_aux_bobina_exclude = pd.DataFrame([(
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name,
            tag.tb_plano_corte_cabos_comp,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
            tag.tb_plano_corte_cabos_desc,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
            tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
            get_colors_cables_a1mat(find_code_a1mat_registered(Os, obj_list_cabos_tag, tag, 'PLANO CORTE')),
            find_code_a1mat_registered(Os, obj_list_cabos_tag, tag, 'PLANO CORTE'),
            obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
            TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                           obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                           tb_tc_f_id_os__tb_os_p_num=Os)[
                0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                         obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                         tb_tc_f_id_os__tb_os_p_num=Os) else 0,

            True, '-', tag.tb_plano_corte_cabos_rev)
            for tag in
            TbPlanoDeCorteCabosLixeira.objects.filter(tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=tb_area[0].pk)
            for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=tag.tb_plano_corte_cabos_desc)
            for obj_list_cabos in
            TbListaCabos.objects.filter(tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
        ], columns=['NAME_BOBINA', 'COMP', 'TOTAL',
                    'CIRCUITO', 'TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO',
                    'VEIAS', 'CÓDIGO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

        # Junta os dois DataFrames(Plano de corte consolidado e excluído)
        df_plano_corte = pd.concat([df_plano_corte, df_aux_bobina_exclude])

    # Variáveis de tratamento e exceções
    current_bobina = None
    soma_total = 0
    folga_total = 0
    df_aux = pd.DataFrame()

    # Substitua os valores iguais a '' por '-'
    df_plano_corte['VEIAS'] = df_plano_corte['VEIAS'].replace('', '-')

    # Iterar pelas linhas do dataframe dimensionando os cabos conforme a bobina
    for index, row in df_plano_corte.iterrows():

        # Incrementa o index da bobina
        if current_bobina != row['NAME_BOBINA']:
            # Inicia nova bobina
            current_bobina = row['NAME_BOBINA']
            soma_total = 0
            folga_total = 0

        # Verifica se a soma é menor ou igual a COMP_BOBINA
        if soma_total + (row['TOTAL'] * row['FOLGA']):
            if not row['TACHADO']:
                soma_total += row['COMP']
                folga_total += row['COMP'] * row['FOLGA']
        else:
            # Se a soma for maior que COMP_BOBINA, vai para próxima bobina
            current_bobina = row['NAME_BOBINA']
            soma_total = row['COMP']
            folga_total = row['COMP'] * row['FOLGA']

        # Atualiza a folga
        row['FOLGA'] = folga_total
        df_aux = df_aux.append(row)

    # Ordena bobinas e cabos
    df_plano_corte = df_aux.sort_values(by=['NAME_BOBINA', 'TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)'])

    # Formata dataframe e valores de acordo com o template
    df_format = formatar_dataframe_plano_de_corte(df_plano_corte)

    # Cria pasta temporária e adiciona aqruivo excel de acordo com os estilos do template
    temp = cria_e_formata_arquivo_excel(df_format, True, True)

    # Cria arquivo txt de erros
    name_file = os.path.join(temp, 'Lista de errros encontrados.txt')

    for erro in list_error:
        with open(name_file, "a") as arquivo:
            arquivo.write(erro + '\n')

    # Zipa a pasta de arquivos resultantes
    zip_file = zip_path(temp)

    return os.path.basename(zip_file)


def dimensiona_bobinas_e_folga(df_plano_corte, list_error, dict_errors, obj_area_plan, area):

    # Variáveis de tratamento e exceções
    index_bobina = 0
    current_bobina = None
    soma_total = 0
    folga_total = 0
    df_aux = pd.DataFrame()

    # Iterar pelas linhas do dataframe dimensionando os cabos conforme a bobina
    for index, row in df_plano_corte.iterrows():
        if row['COMP'] > (row['COMP_BOBINA'] + (row['COMP_BOBINA'] * row['FOLGA'])):
            erro = f'Limite da bobina ({row["COMP_BOBINA"]} m) excedido para o cabo - ({row["CIRCUITO"]} | {row["COMP"]} m)'
            list_error.append(erro)
            dict_errors['error'] = list_error
        else:
            control_compare = row['ID_BOBINA_PLAN'] if obj_area_plan.exists() else row['ID_BOBINA']
            # Incrementa o index da bobina
            if current_bobina != control_compare:
                # Inicia nova bobina
                index_bobina += 1
                current_bobina = row['ID_BOBINA_PLAN'] if obj_area_plan.exists() else row['ID_BOBINA']
                soma_total = 0
                folga_total = 0
            # Verifica se a soma é menor ou igual a COMP_BOBINA
            if soma_total + row['COMP'] <= (row['COMP_BOBINA'] + (row['COMP_BOBINA'] * row['FOLGA'])):
                if not row['TACHADO']:
                    soma_total += row['COMP']
                    folga_total += row['COMP'] * row['FOLGA']
            else:
                # Se a soma for maior que COMP_BOBINA, cria um novo NAME_BOBINA
                index_bobina += 1
                current_bobina = row['NAME_FRONT_BOBINA'] if obj_area_plan.exists() else row['ID_BOBINA']
                soma_total = row['COMP']
                folga_total = row['COMP'] * row['FOLGA']
            # Define o novo 'NAME_BOBINA' e a soma_total na nova coluna 'TOTAL'
            name = f'{area}-{str(index_bobina).zfill(3)}'
            row['FOLGA'] = folga_total
            row['TOTAL'] = soma_total
            row['NAME_BOBINA'] = row['NAME_FRONT_BOBINA'].split('BOBINA: ')[1] if obj_area_plan.exists() else name
            df_aux = df_aux.append(row)

    return df_aux


def dimensiona_bobinas_lista_cabos(df_plano_corte, tb_area):
    comprimento_atual_bobina = 0
    ctrl_bobina = 0
    folga_total = 0
    current_bobina = None
    last_bobina = TbPlanoDeCorteArea.objects.all().order_by(
        '-tb_plano_corte_bobina_name').first().tb_plano_corte_bobina_name
    number_bobina = int(last_bobina.split('-')[1])

    for index, row in df_plano_corte.iterrows():
        # Busca plano de corte e ultima bobina cadastrada
        tb_bobinas_area_plano_corte = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_bobina=row['ID_BOBINA'])

        # Varivel de controle caso mude a bobinas
        if current_bobina != row['ID_BOBINA']:
            # Inicia nova bobina
            number_bobina += 1
            current_bobina = row['ID_BOBINA']
            comprimento_atual_bobina = 0
            ctrl_bobina = 0
            folga_total = 0

        # Verifica se existem bobinas compatíveis no plano de corte
        if tb_bobinas_area_plano_corte.exists():
            # Percorre as bobinas compativeis no plano de corte
            for bobina in tb_bobinas_area_plano_corte:
                comp_new_cable = row['COMP'] + (row['COMP'] * row['FOLGA'])
                comp_bobina_plano = bobina.tb_plano_corte_comprimento
                max_bobina_geral = bobina.tb_plano_corte_id_bobina.tb_bobinas_comprimento

                if (comp_bobina_plano + comp_new_cable) < max_bobina_geral:
                    if not np.isnan(comprimento_atual_bobina):
                        ctrl_bobina = 1
                        comprimento_atual_bobina += comp_new_cable
                        df_plano_corte.at[index, 'TOTAL'] = comprimento_atual_bobina
                        df_plano_corte.at[index, 'NAME_BOBINA'] = bobina.tb_plano_corte_bobina_name
                    break

        # Caso nenhuma bobinas possua folga, cria-se uma nova
        if ctrl_bobina == 0:
            if comprimento_atual_bobina + row['COMP'] <= (row['COMP_BOBINA'] + (row['COMP_BOBINA'] * row['FOLGA'])):
                comprimento_atual_bobina += row['COMP']
                folga_total += row['COMP'] * row['FOLGA']
            else:
                number_bobina += 1
                current_bobina = row['ID_BOBINA']
                folga_total = row['COMP'] * row['FOLGA']
                comprimento_atual_bobina = row['COMP'] + (row['COMP'] * row['FOLGA'])

            # Define o novo 'NAME_BOBINA'
            if not np.isnan(comprimento_atual_bobina):
                df_plano_corte.at[index, 'FOLGA'] = folga_total
                df_plano_corte.at[index, 'TOTAL'] = comprimento_atual_bobina
                df_plano_corte.at[index, 'NAME_BOBINA'] = f'{tb_area[0].tb_area_nome}-{str(number_bobina).zfill(3)}'
    return df_plano_corte


def cria_e_formata_arquivo_excel(df_format, debug, progress):
    """
    Cria arquivo excel conforme o padrão do plano de corte do a1pro
    """

    # Cria pasta temporária
    temp = create_path()

    # Caminho do template excel
    pasta_atual = r'C:\A1fer\htdocs\a1ferramentas\templates\eletrica\template_plano_de_corte.xlsx'

    # Copia o arquivo template para a nova pasta
    excel_new_file = os.path.join(temp, f'plano_de_corte_{os.path.basename(temp)}.xlsx')
    shutil.copy(pasta_atual, excel_new_file)

    # Carrega o arquivo Excel com o openpyxl
    wb = openpyxl.load_workbook(excel_new_file)

    # Escolhe a planilha 'BOBINA' ou criar uma nova se não existir
    sheet_name = 'BOBINAS'

    # Seleciona a planilha para escrever os dados
    sheet = wb[sheet_name]

    # Escreve o DataFrame no Excel a partir da célula B12
    start_row = 12
    start_col = 2
    for r_idx, row in enumerate(df_format.values):
        # Atualiza o status do celery
        if not debug:
            progress.set_progress(4 + (r_idx / len(df_format.index)), 5,
                                  'Preenchendo linhas - ' + str(r_idx) + ' de ' + str(len(df_format.index)))
        for c_idx, value in enumerate(row[:-1]):
            cell = sheet.cell(row=r_idx + start_row, column=c_idx + start_col, value=value)

            # Centralizar o texto nas células
            cell.alignment = Alignment(horizontal='center', vertical='center')

            # Definir a altura de todas as linhas para 16,5
            sheet.row_dimensions[cell.row].height = 16.5

            if 'True' in str(row):  # Verifica se o valor da coluna 'TACHADO' é True
                # Adicionar bordas às células
                cell.border = Border(left=Side(style='thin'),
                                     right=Side(style='thin'),
                                     top=Side(style='thin'),
                                     bottom=Side(style='thin'))

                # Define a fonte para Arial tamanho 8 e tacha a célula
                cell.font = Font(name='Arial', size=8, bold=False, strikethrough=True)
            else:
                # Verifica e pinta a linha de amarelo
                if "BOBINA" in str(row):
                    yellow_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
                    cell.fill = yellow_fill

                    # Define a fonte para Arial tamanho 12 e em negrito
                    cell.font = Font(name='Arial', size=12, bold=True)

                    # Adiciona as bordas apropriadas
                    border_style = "thin"
                    left_border = Side(border_style=border_style)
                    right_border = Side(border_style=border_style)
                    top_border = Side(border_style=border_style)
                    bottom_border = Side(border_style=border_style)

                    # Identifica se é a primeira célula na linha
                    if c_idx == 0:
                        cell.border = Border(left=left_border, top=top_border, bottom=bottom_border)

                    # Identifica se é a última na linha
                    elif c_idx == 10:
                        cell.border = Border(right=right_border, top=top_border, bottom=bottom_border)

                    # Célula intermediária na linha
                    elif 1 <= c_idx <= 9:
                        cell.border = Border(top=top_border, bottom=bottom_border)

                elif "TOTAL" in str(row) or "FOLGA" in str(row):
                    # Definir a fonte para Arial tamanho 8
                    cell.font = Font(name='Arial', size=8, bold=True)

                    # Identifica se é a penúltima ou última célula da linha
                    if c_idx in [7, 8, 9, 10, 11]:
                        # Adicionar bordas às células
                        cell.border = Border(left=Side(style='thin'),
                                             right=Side(style='thin'),
                                             top=Side(style='thin'),
                                             bottom=Side(style='thin'))
                    else:
                        cell.border = None

                # Verifica se a célula está vazia e adicionar bordas em todos os cantos
                elif not all(elem == '' for elem in row):
                    # Adicionar bordas às células
                    cell.border = Border(left=Side(style='thin'),
                                         right=Side(style='thin'),
                                         top=Side(style='thin'),
                                         bottom=Side(style='thin'))

                    # Definir a fonte para Arial tamanho 8
                    cell.font = Font(name='Arial', size=8, bold=False)

                else:
                    cell.border = None

    # Seleciona onde a area de exibição termina
    sheet.print_area = "A1:M" + str(sheet.max_row)

    # Salva as alterações no arquivo
    wb.save()

    return temp


def formatar_dataframe_plano_de_corte(df):
    """
    Funcão percorre o dataframe passado como parametro e deixa o dataframe no padrão
    do template excel
    """
    df_resultado = pd.DataFrame()
    current_bobina = None
    soma_total = 0
    comp_folga = 0

    # Percorre cada linha do DataFrame
    for index, row in df.iterrows():
        if current_bobina != row['NAME_BOBINA']:
            # Adiciona linha de total da bobina anterior (se existir)
            if current_bobina is not None:
                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'CÓDIGO': '',
                    'ORIGEM': 'FOLGA',
                    'COMP': comp_folga,
                    'NOTAS': row['NOTAS'],
                    'REV.': row['REV'],
                    'TACHADO': '',
                }, ignore_index=True)

                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'CÓDIGO': '',
                    'ORIGEM': 'TOTAL',
                    'COMP': soma_total + comp_folga,
                    'NOTAS': row['NOTAS'],
                    'REV.': row['REV'],
                    'TACHADO': '',
                }, ignore_index=True)

                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'CÓDIGO': '',
                    'ORIGEM': '',
                    'COMP': '',
                    'NOTAS': '',
                    'REV.': '',
                    'TACHADO': '',
                }, ignore_index=True)

            # Iniciar nova bobina
            current_bobina = row['NAME_BOBINA']
            comp_folga = 0

            df_resultado = df_resultado.append({
                'CIRCUITO': f'BOBINA: {row["NAME_BOBINA"]}',
                'TIPO': '',
                'CL. ISOLAÇÃO': '',
                'FORMAÇÃO': '',
                'SEÇÃO (mm²)': '',
                'VEIAS': '',
                'CÓDIGO': '',
                'ORIGEM': '',
                'COMP': '',
                'NOTAS': '',
                'REV.': '',
                'TACHADO': row['TACHADO'],
            }, ignore_index=True)

        current_bobina = row['NAME_BOBINA']
        name_bobina = row['NAME_BOBINA']
        group_df = df[df['NAME_BOBINA'] == name_bobina]
        soma_total = group_df['TOTAL'].max() if group_df['TACHADO'].any() else row['TOTAL']

        if row['TACHADO']:
            comp_folga += row['COMP']
            row['COMP'] = 0
        else:
            comp_folga = row['FOLGA']

        # Adiciona a cabo a bobina
        df_resultado = df_resultado.append({
            'CIRCUITO': row['CIRCUITO'],
            'TIPO': row['TIPO'],
            'CL. ISOLAÇÃO': row['CL. ISOLAÇÃO'],
            'FORMAÇÃO': row['FORMAÇÃO'],
            'SEÇÃO (mm²)': row['SEÇÃO (mm²)'],
            'VEIAS': row['VEIAS'],
            'CÓDIGO': row['CÓDIGO'],
            'ORIGEM': row['ORIGEM'],
            'COMP': row['COMP'],
            'NOTAS': row['NOTAS'],
            'REV.': row['REV'],
            'TACHADO': row['TACHADO'],
        }, ignore_index=True)

    # Adiciona linha de flga da última bobina
    df_resultado = df_resultado.append({
        'CIRCUITO': '',
        'TIPO': '',
        'CL. ISOLAÇÃO': '',
        'FORMAÇÃO': '',
        'SEÇÃO (mm²)': '',
        'VEIAS': '',
        'CÓDIGO': '',
        'ORIGEM': 'FOLGA',
        'COMP': comp_folga,
        'NOTAS': row['NOTAS'],
        'REV.': row['REV'],
        'TACHADO': '',
    }, ignore_index=True)

    # Adiciona linha de total da última bobina
    df_resultado = df_resultado.append({
        'CIRCUITO': '',
        'TIPO': '',
        'CL. ISOLAÇÃO': '',
        'FORMAÇÃO': '',
        'SEÇÃO (mm²)': '',
        'VEIAS': '',
        'CÓDIGO': '',
        'ORIGEM': 'TOTAL',
        'COMP': soma_total + comp_folga,
        'NOTAS': row['NOTAS'],
        'REV.': row['REV'],
        'TACHADO': '',
    }, ignore_index=True)

    # Preenche tipo de isolação
    df_resultado['TIPO'] = [TbIsol.objects.filter(tb_isol_id=i)[0].tb_isol_material if i != '' else ''
                            for i in df_resultado['TIPO']]

    # Preenche classe de isolação
    df_resultado['CL. ISOLAÇÃO'] = [TbListClasseIsol.objects.filter(tb_list_ci_id=i)[0].tb_list_ci_desc if i != '' else ''
                                    for i in df_resultado['CL. ISOLAÇÃO']]

    return df_resultado


def register_datas_plano_de_corte_in_db(row, soma_total, name, tb_area):
    try:
        ObjClassIsol = TbListClasseIsol.objects.get(pk=row['CL. ISOLAÇÃO'])
        ObjIsol = TbIsol.objects.get(pk=row['TIPO'])
        ObjSecao = TbSecaoNominalCabos.objects.get(pk=row['ID_SECAO'])
        ObjTbBobina = TbBobinas.objects.get(pk=row['ID_BOBINA'])

        # Verifica se o plano de corte existe
        search_if_plan_corte_exists = TbPlanoDeCorteArea.objects.filter(
            tb_plano_corte_id_area=tb_area[0].pk,
            tb_plano_corte_id_class_isol=ObjClassIsol,
            tb_plano_corte_id_isol=ObjIsol,
            tb_plano_corte_id_sec=ObjSecao,
            tb_plano_corte_bobina_name=name,
            tb_plano_corte_formacao=row['FORMAÇÃO'],
            tb_plano_corte_id_bobina=ObjTbBobina)

        if search_if_plan_corte_exists.exists():
            ObjPlanoDeCorte = search_if_plan_corte_exists.order_by('-tb_plano_corte_rev').first()

            # Verifica o último status
            if ObjPlanoDeCorte.tb_plano_corte_status == 'LIVRE':
                ObjPlanoDeCorte.tb_plano_corte_id_area = tb_area[0]
                ObjPlanoDeCorte.tb_plano_corte_id_class_isol = ObjClassIsol
                ObjPlanoDeCorte.tb_plano_corte_id_isol = ObjIsol
                ObjPlanoDeCorte.tb_plano_corte_id_sec = ObjSecao
                ObjPlanoDeCorte.tb_plano_corte_bobina_name = name
                ObjPlanoDeCorte.tb_plano_corte_formacao = row['FORMAÇÃO']
                ObjPlanoDeCorte.tb_plano_corte_comprimento = soma_total
                ObjPlanoDeCorte.tb_plano_corte_id_bobina = ObjTbBobina
                ObjPlanoDeCorte.tb_plano_corte_rev = ObjPlanoDeCorte.tb_plano_corte_rev
                ObjPlanoDeCorte.tb_plano_corte_status = 'LIVRE'

            else:
                ObjPlanoDeCorte = TbPlanoDeCorteArea(tb_plano_corte_id_area=tb_area[0],
                                                     tb_plano_corte_id_class_isol=ObjClassIsol,
                                                     tb_plano_corte_id_isol=ObjIsol,
                                                     tb_plano_corte_id_sec=ObjSecao,
                                                     tb_plano_corte_bobina_name=name,
                                                     tb_plano_corte_formacao=row['FORMAÇÃO'],
                                                     tb_plano_corte_comprimento=soma_total,
                                                     tb_plano_corte_id_bobina=ObjTbBobina,
                                                     tb_plano_corte_rev=ObjPlanoDeCorte.tb_plano_corte_rev + 1,
                                                     tb_plano_corte_status='LIVRE')


            ObjPlanoDeCorte.save()

        else:
            ObjPlanoDeCorte = TbPlanoDeCorteArea(tb_plano_corte_id_area=tb_area[0],
                                                 tb_plano_corte_id_class_isol=ObjClassIsol,
                                                 tb_plano_corte_id_isol=ObjIsol,
                                                 tb_plano_corte_id_sec=ObjSecao,
                                                 tb_plano_corte_bobina_name=name,
                                                 tb_plano_corte_formacao=row['FORMAÇÃO'],
                                                 tb_plano_corte_comprimento=soma_total,
                                                 tb_plano_corte_id_bobina=ObjTbBobina,
                                                 tb_plano_corte_rev=0,
                                                 tb_plano_corte_status='LIVRE')

            ObjPlanoDeCorte.save()

        # Verifica se o cabo existe na bobina
        search_if_cabo_exists = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte.pk,
                                                                   tb_plano_corte_cabos_desc=row['CIRCUITO'])

        # Caso o cabo exista atualiza o plano de corte, se não cadastra
        if search_if_cabo_exists.exists():
            obj_cabo = search_if_cabo_exists.order_by('-tb_plano_corte_cabos_rev').first()

            # Verifica o último status
            if obj_cabo.tb_plano_corte_cabos_status == 'LIVRE':
                obj_cabo.tb_plano_corte_cabos_id_bobina = ObjPlanoDeCorte
                obj_cabo.tb_plano_corte_cabos_desc = row['CIRCUITO']
                obj_cabo.tb_plano_corte_cabos_comp = row['COMP']
                obj_cabo.tb_plano_corte_cabos_status = 'LIVRE'
                obj_cabo.tb_plano_corte_cabos_rev = obj_cabo.tb_plano_corte_cabos_rev

            else:
                obj_cabo = TbPlanoDeCorteCabos(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte,
                                               tb_plano_corte_cabos_desc=row['CIRCUITO'],
                                               tb_plano_corte_cabos_comp=row['COMP'],
                                               tb_plano_corte_cabos_status='LIVRE',
                                               tb_plano_corte_cabos_rev=obj_cabo.tb_plano_corte_cabos_rev + 1)
            obj_cabo.save()

        else:
            obj_cabo = TbPlanoDeCorteCabos(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte,
                                           tb_plano_corte_cabos_desc=row['CIRCUITO'],
                                           tb_plano_corte_cabos_comp=row['COMP'],
                                           tb_plano_corte_cabos_status='LIVRE',
                                           tb_plano_corte_cabos_rev=0)
            obj_cabo.save()

    except Exception as e:
        print(e)



