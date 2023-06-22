import win32com.client
from time import sleep
from django.db.models import Q
from materials.models import TbMaterial
from .models import *
from .defines import *
import pythoncom
from a1hub.utils import create_path, zip_path, save_task_user_id
import shutil
import pandas as pd
from .tipicos import insert_datas_doc_in_dwgs
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .tipicos import CadControl
from copy import deepcopy
from .tipicos import *


@shared_task(bind=True, name='materiais_elet.create_list_materials')
def create_list_materials(self, list_files_com_tampa, list_files_sem_tampa, num_os, tipo_material, band_ele, len_trecho_reto, check_sapino=False, check_fabricante=False, debug=False):
    """
    Função que recebe varias arquivos para listas de materiais ja separados para calcular materiais de tampa ou não, depois disso
    encontra a partir dos filtros cadastrados as grapas e cria a lista de materiais.
    :param self: paramentro da shared task
    :param list_files_com_tampa: list() lista com todos os arquivos com tampa
    :param list_files_sem_tampa:  list() lista com todos os arquivos sem tampa
    :param num_os: str() número da os
    :param tipo_material: str() tipo de material cadastrado no front para diferenciar os vários cadastramentos das talas
    :param band_ele: str() 'ELETROCALHA' OU 'BANDEJA'
    :param len_trecho_reto: float() valores padrões '3' ou '6'
    :param check_sapino: bool() True para contabilizar o sapno na descrição do material
    :param check_fabricante: bool() True para contabilizar o fabricante na descrição do material
    :param debug: bool() Booleano para debugar a função quando for necessário
    :return: str() caminho do zip em que será gerado o excel de materiais e o arquivo de log
    """
    list_files_com_tampa = path_or_file_to_list_of_files(list_files_com_tampa)
    list_files_sem_tampa = path_or_file_to_list_of_files(list_files_sem_tampa)
    total_list_files = list()
    if list_files_com_tampa:
        total_list_files.extend([(tampa, file) for file in list_files_com_tampa])
    if list_files_sem_tampa:
        total_list_files.extend([(sem_tampa, file) for file in list_files_sem_tampa])

    path_to_save = create_path()
    dict_materiais = dict() # dicionário composto por {'codigo_material': {'PC': 0.0, 'QUANT': 0.0}}
    dict_total_materiais = dict()

    file_error = open(path_to_save + '\\' + nome_arquivo_material_log_txt, 'w+')

    if not debug:
        progress = ProgressRecorder(create_list_materials)
        progress.set_progress(0, 3, 'Iniciando a tarefa')

    total_arquivos = len(total_list_files)
    # for que percorre todos os arquivos e guarda 2 dicionários principais 'dict_materiais' que salva a quantidade
    # inteira das peças na chave 'PC'
    # e guarga também a quantidade em 'QUANT' em milimetro da peça caso haja valores quebrados para peça E além disso
    # guarda 'dict_total_materiais' que o dicionário que vai armazenar todos os materiais
    for index_files, tuple_total_list in enumerate(total_list_files):
        check_tampa, file_tampa = tuple_total_list
        name_file = str(file_tampa).split('\\')[-1]
        df_com_tampa = pd.read_excel(file_tampa, index_col=None, header=0, usecols=[column_material_qtd,
                                                                                    column_material_compr,
                                                                                    column_material_compr_total,
                                                                                    column_material_matcode])
        len_file = len(df_com_tampa)
        for index, row in df_com_tampa.iterrows():
            if not debug:
                progress.set_progress(round((index_files * index), 2), round((total_arquivos * len_file), 2), f'Coletando materiais do arquivo {name_file}, {index} de  {len_file}')
            dict_material_aux = count_quant_material(row[column_material_qtd], row[column_material_compr], row[column_material_compr_total])

            if row[column_material_matcode] in dict_materiais: # adicionando materiais da lista
                didc_map_aux = dict_materiais[row[column_material_matcode]]
                didc_map_aux[dict_calc_materiais_pc] += dict_material_aux[dict_calc_materiais_pc]
                didc_map_aux[dict_calc_materiais_quant] += dict_material_aux[dict_calc_materiais_quant]
            else:
                dict_materiais[row[column_material_matcode]] = dict_material_aux

            dict_total_materiais_aux = find_tala_from_matcode(row[column_material_matcode], tipo_material, band_ele, num_os)
            if dict_total_materiais_aux:
                for key, value in dict_total_materiais_aux.items():
                    if key in dict_total_materiais:
                        dict_total_materiais[key] += value
                    else:
                        dict_total_materiais[key] = value
            else:
                file_error.write(f'Arquivo: {name_file}, com o código {row[column_material_matcode]} não possui um filtro compativel \n')

            if check_tampa == tampa:
                codigo_tampa = find_de_para_tampa(num_os, tipo_material, band_ele, row[column_material_matcode])
                if not codigo_tampa:
                    file_error.write(f'Arquivo: {name_file}, com o código {row[column_material_matcode]} Não possui uma tampa cadastrada \n')
                else:

                    if codigo_tampa in dict_materiais:  # faz a mesma coisa com o trecho reto para contabilizar igual
                        didc_map_aux = dict_materiais[codigo_tampa]
                        didc_map_aux[dict_calc_materiais_pc] += dict_material_aux[dict_calc_materiais_pc]
                        didc_map_aux[dict_calc_materiais_quant] += dict_material_aux[dict_calc_materiais_quant]
                    else:
                        dict_materiais[codigo_tampa] = deepcopy(dict_material_aux)

    file_error.close()
    #salva em 'dict_total_materiais' calculando no processo todas as peças em 'dict_materiais'
    for key, value in dict_materiais.items():
        if value[dict_calc_materiais_quant] > 0:
            value[dict_calc_materiais_pc] += round(value[dict_calc_materiais_quant] / (len_trecho_reto * 1000), 0)
        if key in dict_total_materiais:
            dict_total_materiais[key] += value[dict_calc_materiais_pc]
        else:
            dict_total_materiais[key] = value[dict_calc_materiais_pc]
    estrutura_df = deepcopy(df_lista_materiais)

    len_codigos = len(dict_total_materiais)
    df = pd.DataFrame({})

    #transforma a lista de materiais de uma forma a colocar no arquivo
    for index, dict_mat in enumerate(dict_total_materiais.items()):
        material_code, quantidade = dict_mat

        if not debug:
            progress.set_progress(index, len_codigos, f'Calculando a quantidade de peças para cada material {material_code}, {index} de {len_codigos}')

        value_cod_cliente = return_data_field_in_tb_material('material_extra_1', material_code) if check_sapino else '-'
        desc = return_data_field_in_tb_material('material_long_desc', material_code)
        if check_fabricante:
            desc += f" {return_data_field_in_tb_material('material_supplier', material_code)}"
        unidade = return_data_field_in_tb_material('material_unit', material_code)

        return_data_field_in_tb_material('material_extra_1', material_code)
        estrutura_df[key_item_estrutura_df].append(f'{index}')
        estrutura_df[key_coda1_estrutura_df].append(f'{material_code}')
        estrutura_df[key_desc_estrutura_df].append(desc)
        estrutura_df[key_unid_estrutura_df].append(unidade)
        estrutura_df[key_cod_cliente_estrutura_df].append(value_cod_cliente)
        estrutura_df[key_quant_estrutura_df].append(f'{quantidade}')
        estrutura_df[key_total_estrutura_df].append(f'{quantidade}')

    df = pd.DataFrame(estrutura_df)
    df.drop([key_item_estrutura_df, key_quant_estrutura_df], axis=1, inplace=True)
    create_excel_rev0_lst_mat(df, dir_template_tipicos, path_to_save)
    if not debug:
        progress.set_progress(1, 1, f'Salvando Arquivos')
    zip_path_file = zip_path(path_to_save)
    return zip_path_file


def count_quant_material(quant, cmpr, cmpr_total):
    """
    Função que retorna o dicionário ou com uma fração das bandejas/eletrocalhas ou com a peça inteira
    :param quant: str() informação da quantidade total das peças
    :param cmpr: str() é um valor da peça que é preenchido e é valido sempre que a bandeja está 56% quebrada e deve ser
    considerada como uma peça inteira
    :param cmpr_total: str() quantidade de peças inteiras de um determinado tipo
    :return: dict() '{'PC': float(), 'QUANT': float()}'
    """

    if cmpr_total > 0:
        return {dict_calc_materiais_pc: 0.0, dict_calc_materiais_quant: float(cmpr_total)}
    else:
        return {dict_calc_materiais_pc: float(quant), dict_calc_materiais_quant: 0.0}


def find_tala_from_matcode(matcode, tipo_material, band_eletro, num_os):
    """
    Função que é responsável por encontrar a tala para o tipo de material a partir de um filtro que foi cadastrado
    essas talas possuem materiais adicionais que são contabilizados na lista de materiais e que também estão no banco
    :param matcode: str() código do a1mat
    :param num_os: str() número da os
    :param tipo_material: str() tipo de material cadastrado no front para diferenciar os vários cadastramentos das talas
    :param band_ele: str() 'ELETROCALHA' OU 'BANDEJA'
    :return: dict() {'codigo_material': valor} Ex -> {'MMAVPI00100': '2', 'MVE0NE5000O': '3' ...}
    """
    obj_tipo_material = TbLstMatTipoMateriais.objects.get(tb_lst_mat_tipo_mater_id=tipo_material)

    obj_os = TbOsProjeto.objects.get(tb_os_p_num=num_os)

    objs_tala_articulada = TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=obj_os,
                                                       tb_lst_mat_t_id_tipo_material=obj_tipo_material,
                                                       tb_lst_mat_t_band_ele=band_eletro)

    for obj_tala in objs_tala_articulada: # aqui em todas as talas para verificar se possui alguma delas cadastradas para aquela OS
        if obj_tala.tb_lst_mat_t_tala == tala_articulada or obj_tala.tb_lst_mat_t_tala == tala_reta:
            filtros_tala_reta_articulada = TbLstMatTalasFiltros.objects.filter(tb_lst_mat_tf_id_tala=obj_tala)
            if filtros_tala_reta_articulada.exists():
                for filtro_tala_reta_articulada in filtros_tala_reta_articulada:
                    matcode_filter = filtro_tala_reta_articulada.tb_lst_mat_tf_code
                    if '%' in matcode_filter:
                        split_percent = str(matcode_filter).split('%')
                        matcode_filter = split_percent[first_element_list]

                    if matcode_filter in matcode:
                        return return_list_material_talas(obj_tala)

        if obj_tala.tb_lst_mat_t_tala == tala_simples: # quando for tala simples é necessário pegar o grupo que que está naquela OS
            qset_filtros = TbLstMatGMatFilhosFiltros.objects.filter(tb_lst_mat_g_mat_ff_id_ft__tb_lst_mat_g_mat_ft_id_tala=obj_tala)

            for filtro in qset_filtros:
                matcode_filtro = filtro.tb_lst_mat_g_mat_ff_nome
                if '%' in matcode_filtro:
                    matcode_filtro = str(matcode_filtro).split('%')[first_element_list]

                if matcode_filtro in matcode:
                    return return_list_material_talas(obj_tala, quant=filtro.tb_lst_mat_g_mat_ff_id_ft.tb_lst_mat_g_mat_ft_qnt_talas)
    return None


def return_list_material_talas(obj_talas: TbLstMatTalas, quant=1):
    """
    Função que recebe o grupo de talas  e sua respectiva quantidade total para gerar a lista adicional de materiais que
    não são contabilizados na lista de materiais da eletrica principal
    :param obj_talas: obj() TbLstMatTalas
    :param quant: float() quantidade por tala
    :return: dict() {'codigo_material': valor} Ex -> {'MMAVPI00100': '2', 'MVE0NE5000O': '3' ...}
    """
    list_materials_talas = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=obj_talas)
    dict_material = dict()
    for material in list_materials_talas:
        dict_material[material.tb_lst_mat_talas_mats_adc_code] = material.tb_lst_mat_talas_mats_adc_quant * quant

    return dict_material


def find_de_para_tampa(num_os, tipo_material, band_elet, matcode):
    """
    Função para encontrar o matcode da tampa que foi cadastrado
    :param num_os: str() número da os
    :param tipo_material: str() tipo de material cadastrado no front para diferenciar os vários cadastramentos das talas
    :param band_elet: str() 'ELETROCALHA' OU 'BANDEJA'
    :param matcode: str() código do a1mat
    :return: str() código do material
    """

    obj_depara_tampa = TbLstMatDeParaTampas.objects.filter(
        tb_lst_mat_dpt_id_tipo_mat__tb_lst_mat_tipo_mater_id=tipo_material,
        tb_lst_mat_dpt_id_os__tb_os_p_num=num_os,
        tb_lst_mat_dpt_band_ele=band_elet,
        tb_lst_mat_dpt_cod=matcode)

    if obj_depara_tampa.exists():
        obj_depara_tampa = obj_depara_tampa[first_element_queryset]
        return obj_depara_tampa.tb_lst_mat_dpt_cod_tampa
    return None


def path_or_file_to_list_of_files(path):
    """
    Função para retornar a lista de arquivos em um determinado caminho
    :param path: str() caminho dos arquivos ou caminho do arquvo
    :return: list() lista com todos os arquivos
    """
    if not path:
        return None
    if os.path.isfile(path):
        list_dir = [path]
    elif os.path.isdir(path):
        list_dir = [f'{path}\\{file}' for file in os.listdir(path)]
    else:
        list_dir = None
    return list_dir
