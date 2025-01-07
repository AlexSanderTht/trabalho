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
from math import ceil

@shared_task(bind=True, name='materiais_elet.create_list_materials')
def create_list_materials(self, list_files_com_tampa, list_files_sem_tampa, list_files_perfil, list_files_dwg, num_os, num_area, id_tipo_tampa_elet, id_tipo_tampa_band, num_doc, filtro_trecho_reto_6m, check_sapino=False, check_fabricante=False, debug=False):
    """
    Função que recebe varias arquivos para listas de materiais ja separados para calcular materiais de tampa ou não, depois disso
    encontra a partir dos filtros cadastrados as grapas e cria a lista de materiais.
    :param self: paramentro da shared task
    :param list_files_com_tampa: list() lista com todos os arquivos com tampa
    :param list_files_sem_tampa:  list() lista com todos os arquivos sem tampa
    :param list_files_perfil: list() lista com todos os arquivos de perfis
    :param list_files_dwg:  list() lista com todos os arquivos dwgs
    :param num_os: str() número da os
    :param num_area: str() número da area
    :param check_sapino: bool() True para contabilizar o sapno na descrição do material
    :param check_fabricante: bool() True para contabilizar o fabricante na descrição do material
    :param debug: bool() Booleano para debugar a função quando for necessário
    :return: str() caminho do zip em que será gerado o excel de materiais e o arquivo de log
    """
    total_list_files = list()
    if list_files_com_tampa:
        total_list_files.extend([(tampa, file) for file in list_files_com_tampa])
    if list_files_sem_tampa:
        total_list_files.extend([(sem_tampa, file) for file in list_files_sem_tampa])
    if list_files_perfil:
        total_list_files.extend([(perfis, file) for file in list_files_perfil])
    if list_files_dwg:
        total_list_files.extend([(dwgs, file) for file in list_files_dwg])
        acad_obj = CadControl()
    else:
        acad_obj = None
    path_to_save = create_path()
    dict_materiais = dict() # dicionário composto por {'codigo_material': {'PC': 0.0, 'QUANT': 0.0}}
    dict_materiais_tampas = dict()  # dicionário composto por {'codigo_material': {'PC': 0.0, 'QUANT': 0.0, 'LEN_BAN_ELET': (3 OU 6)}} apenas para contabilizar tampas
    dict_total_materiais = dict()
    dict_materiais_dwgs = dict()
    dict_materiais_perfis = dict()
    file_error_com_sem_tampa = open(path_to_save + '\\' + arquivos_com_ou_sem_tampa_log_txt, 'w+')
    file_error_perfis = open(path_to_save + '\\' + perfis_log_txt, 'w+')
    file_error_dwg = open(path_to_save + '\\' + dwgs_log_txt, 'w+')
    obj_os = TbOsProjeto.objects.get(tb_os_p_num=num_os)
    obj_area = TbArea.objects.get(tb_area_id_os_p=obj_os, tb_area_nome=num_area)

    if not debug:
        progress = ProgressRecorder(create_list_materials)
        progress.set_progress(0, 3, 'Iniciando a tarefa')

    total_arquivos = len(total_list_files)
    # for que percorre todos os arquivos e guarda 2 dicionários principais 'dict_materiais' que salva a quantidade
    # inteira das peças na chave 'PC'
    # e guarga também a quantidade em 'QUANT' em milimetro da peça caso haja valores quebrados para peça E além disso
    # guarda 'dict_total_materiais' que o dicionário que vai armazenar todos os materiais
    index_tamanho_trecho_reto = 0
    index_file = 1
    for index_files, tuple_total_list in enumerate(total_list_files):

        file_type, path_file = tuple_total_list

        if file_type == tampa or file_type == sem_tampa:
            try:
                len_trecho_reto = convert_to_float(path_file[index_tamanho_trecho_reto])
                path_file = path_file[index_file]
                extention = find_extention_file(path_file)
                name_file = str(path_file).split('\\')[-1]
                if extention == 'CSV':
                    df_com_tampa = pd.read_csv(path_file, index_col=None, header=0, usecols=[column_material_qtd,
                                                                                               column_material_compr,
                                                                                               column_material_compr_total,
                                                                                               column_material_matcode],
                                                encoding='unicode_escape', delimiter=';')
                else:
                    df_com_tampa = pd.read_excel(path_file, index_col=None, header=0, usecols=[column_material_qtd,
                                                                                                column_material_compr,
                                                                                                column_material_compr_total,
                                                                                                column_material_matcode])

                len_file = len(df_com_tampa)
                for index, row in df_com_tampa.iterrows():
                    if not debug:
                        progress.set_progress(round((index_files * index), 2), round((total_arquivos * len_file), 2), f'Coletando materiais do arquivo {name_file}, {index} de  {len_file}')
                    dict_material_aux = count_quant_material(row[column_material_qtd], row[column_material_compr], row[column_material_compr_total])
                    dict_material_aux[dict_calc_materiais_len_band_eletro] = len_trecho_reto
                    material_code = row[column_material_matcode]
                    if filtro_trecho_reto_6m and int(len_trecho_reto) == 6:
                        for filt_trecho_6m in str(filtro_trecho_reto_6m).split('|'):
                            if str(material_code).startswith(filt_trecho_6m):
                                material_code = material_code[:-1] + '6'
                                break
                    if file_type == sem_tampa:
                        if material_code in dict_materiais: # adicionando materiais da lista
                            didc_map_aux = dict_materiais[material_code]
                            didc_map_aux[dict_calc_materiais_pc] += dict_material_aux[dict_calc_materiais_pc]
                            didc_map_aux[dict_calc_materiais_quant] += convert_to_float(dict_material_aux[dict_calc_materiais_quant])
                        else:
                            dict_materiais[material_code] = dict_material_aux
                    else:

                        material_tampa, material_presilha, quant_presilha = find_de_para_tampa(id_tipo_tampa_elet, id_tipo_tampa_band, material_code)
                        if not material_tampa:
                            file_error_com_sem_tampa.write(f'Arquivo: {name_file}, com o código {material_code} Não possui uma tampa cadastrada \n')
                            continue
                        else:
                            if material_code in dict_materiais_tampas: # adicionando materiais da lista
                                didc_map_aux = dict_materiais_tampas[material_code]
                                didc_map_aux[dict_calc_materiais_pc] += dict_material_aux[dict_calc_materiais_pc]
                                didc_map_aux[dict_calc_materiais_quant] += convert_to_float(dict_material_aux[dict_calc_materiais_quant])
                                didc_map_aux[dict_calc_materiais_len_band_eletro] = len_trecho_reto
                            else:
                                dict_materiais_tampas[material_code] = dict_material_aux
            except:
                file_name = str(path_file).split('\\')[-1]
                file_error_com_sem_tampa.write(f'Houve um problema ao abrir o arquivo {file_name}\n')
                continue
        elif file_type == perfis:
            file_name = str(path_file).split('\\')[-1]
            if not debug:
                progress.set_progress(round(index_files, 2), round(total_arquivos, 2),
                                      f'Coletando materiais do arquivo {file_name}')
            try:
                extention = find_extention_file(path_file)
                if extention == 'CSV':
                    df_com_tampa = pd.read_csv(path_file, index_col=None, header=0, usecols=[column_perfil_coda1, column_perfil_comprimento_total, column_perfil_quantidade_total], encoding='unicode_escape', delimiter=';')
                else:
                    df_com_tampa = pd.read_excel(path_file, index_col=None, header=0, usecols=[column_perfil_coda1, column_perfil_comprimento_total, column_perfil_quantidade_total])

                for index, row in df_com_tampa.iterrows():
                    material = return_data_field_in_tb_material('material_code', row[column_perfil_coda1])
                    material_unit = return_data_field_in_tb_material('material_unit', row[column_perfil_coda1])
                    material_descricao = return_data_field_in_tb_material('material_long_desc', row[column_perfil_coda1])
                    if material == '-':
                        file_error_perfis.write(f"{str(row)} -> não há um código de material para essa linha\n")
                    else:
                        if material_unit == 'PÇ':
                            if ('3000MM' in str(material_descricao).upper()) or ('3000 MM' in str(material_descricao).upper()):
                                mult_factor = 2
                            else:
                                mult_factor = 1
                            quant_perfil = ceil(convert_to_float(row[column_perfil_comprimento_total]) / 6) * mult_factor
                        else:
                            quant_perfil = ceil(convert_to_float(row[column_perfil_comprimento_total]) / 6) * 6
                        add_value_into_dict(dict_materiais_perfis, material, quant_perfil)
            except:
                file_error_perfis.write(f'Houve um problema ao processar o arquivo {file_name}\n')
                continue
        elif file_type == dwgs:
            file_name = str(path_file).split('\\')[-1]
            if not debug:
                progress.set_progress(round(index_files, 2), round(total_arquivos, 2),
                                      f'Coletando materiais do arquivo {file_name}')
            try:
                result, dict_or_string_error = meterials_from_dwg(acad_obj, path_file)
                if result:
                    for key, value in dict_or_string_error.items():
                        add_value_into_dict(dict_materiais_dwgs, key, value)
                else:
                    file_error_dwg.write(dict_or_string_error)
            except Exception as e:
                file_name = str(path_file).split('\\')[-1]
                file_error_dwg.write(f'Houve um problema ao processar o arquivo {file_name}, {e}\n')
                continue

    #for para calcular os materiais de todas as tampas
    for key, value in dict_materiais_tampas.items():
        if value[dict_calc_materiais_quant] > 0:
            value[dict_calc_materiais_pc] += ceil(value[dict_calc_materiais_quant] / 3000)
        if value[dict_calc_materiais_len_band_eletro] > 3:
            quant_aux = ceil(value[dict_calc_materiais_pc] / 2)
        else:
            quant_aux = value[dict_calc_materiais_pc]
        material_tampa, material_presilha, quant_presilha = find_de_para_tampa(id_tipo_tampa_elet, id_tipo_tampa_band, key)
        add_value_into_dict(dict_total_materiais, material_tampa, quant_aux)
        if material_presilha != '-':
            add_value_into_dict(dict_total_materiais, material_presilha, quant_aux * quant_presilha)

    #salva em 'dict_total_materiais' calculando no processo todas as peças em 'dict_materiais'
    for key, value in dict_materiais.items():

        if value[dict_calc_materiais_quant] > 0:
            value[dict_calc_materiais_pc] += round(value[dict_calc_materiais_quant] / 3000, 0)
        if value[dict_calc_materiais_len_band_eletro] > 3:
            quant_aux = ceil(value[dict_calc_materiais_pc] / 2)
        else:
            quant_aux = value[dict_calc_materiais_pc]
        add_value_into_dict(dict_total_materiais, key, quant_aux)

        dict_total_materiais_aux = find_tala_from_matcode(key, num_os)
        if dict_total_materiais_aux:
            for key_, value_ in dict_total_materiais_aux.items():
                add_value_into_dict(dict_total_materiais, key_, value_ * quant_aux)
        else:
            file_error_com_sem_tampa.write(f'O código {key} não possui um filtro compativel \n')

    for key, value in dict_materiais_dwgs.items():
        add_value_into_dict(dict_total_materiais, key, convert_to_float(value))

    for key, value in dict_materiais_perfis.items():
        add_value_into_dict(dict_total_materiais, key, value)
    estrutura_df = deepcopy(df_lista_materiais)

    file_error_com_sem_tampa.close()
    file_error_perfis.close()
    file_error_dwg.close()
    if list_files_dwg:
        acad_obj.quit()

    len_codigos = len(dict_total_materiais)
    df = pd.DataFrame({})

    # Remove os valores caso a chave seja 'null' ou ''
    keys_to_remove = [k for k in dict_total_materiais if k in ['', 'null']]
    for key in keys_to_remove:
        dict_total_materiais.pop(key)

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
        estrutura_df[key_quant_estrutura_df].append(f'{ceil(quantidade)}')
        estrutura_df[key_total_estrutura_df].append(f'{ceil(quantidade)}')

    df = pd.DataFrame(estrutura_df)
    df.drop([key_item_estrutura_df, key_quant_estrutura_df], axis=1, inplace=True)
    info_docs = get_info_docs_lista_material(obj_area, num_doc)
    create_excel_rev0_lst_mat(df, info_docs, path_to_save)
    if not debug:
        progress.set_progress(1, 1, f'Salvando Arquivos')
    zip_path_file = zip_path(path_to_save)
    return zip_path_file


def copy_talas_from_os(os_atual, copy_os):
    """
    Função para copiar as talas de uma determinada Os selecionada
    :param os_atual: TbOsProjeto() os atual
    :param copy_os: TbOsProjeto() os que se deseja copiar os dados
    :return: None
    """

    list_talas_atual = TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=os_atual) # essa deleção é para deletar todos os filhos por causa do cascade
    for tala in list_talas_atual:
        tala.delete()

    list_talas_os_copy = TbLstMatTalas.objects.filter(tb_lst_mat_t_id_os=copy_os)

    for tala in list_talas_os_copy:

        filtros_talas = TbLstMatTalasFiltros.objects.filter(tb_lst_mat_tf_id_tala=tala)

        materiais_adicionais = TbLstMatTalasMatsAdc.objects.filter(tb_lst_mat_talas_mats_adc_id_tala=tala)

        filtros_talas_simples = TbLstMatGMatFiltros.objects.filter(tb_lst_mat_g_mat_ft_id_tala=tala)

        tala.pk = None
        tala.tb_lst_mat_t_id_os = os_atual
        tala.save()

        for filtro_tala in filtros_talas:
            filtro_tala.pk = None
            filtro_tala.tb_lst_mat_tf_id_tala = tala
            filtro_tala.save()

        for mat_adc in materiais_adicionais:
            mat_adc.pk = None
            mat_adc.tb_lst_mat_talas_mats_adc_id_tala = tala
            mat_adc.save()

        for filtro_tala_smp in filtros_talas_simples:

            filhos_filtros = TbLstMatGMatFilhosFiltros.objects.filter(tb_lst_mat_g_mat_ff_id_ft=filtro_tala_smp)

            filtro_tala_smp.pk = None
            filtro_tala_smp.tb_lst_mat_g_mat_ft_id_tala = tala
            filtro_tala_smp.save()

            for filho_filtro in filhos_filtros:
                filho_filtro.pk = None
                filho_filtro.tb_lst_mat_g_mat_ff_id_ft = filtro_tala_smp
                filho_filtro.save()


def add_value_into_dict(dict_to_add: dict, key, value):
    """
    função adicionar um valor em um dicionário ou somar a um valor já existente
    :param dict_to_add: dict() dicionário para soma
    :param key: str() chave
    :param value: float() valor
    :return: None
    """
    if key in dict_to_add:
        dict_to_add[key] += value
    else:
        dict_to_add[key] = value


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
        return {dict_calc_materiais_pc: float(str(quant).upper().replace('MM', '')), dict_calc_materiais_quant: 0.0}


def find_tala_from_matcode(matcode, num_os):
    """
    Função que é responsável por encontrar a tala para o tipo de material a partir de um filtro que foi cadastrado
    essas talas possuem materiais adicionais que são contabilizados na lista de materiais e que também estão no banco
    :param matcode: str() código do a1mat
    :param num_os: str() número da os
    :param tipo_material: str() tipo de material cadastrado no front para diferenciar os vários cadastramentos das talas
    :param band_ele: str() 'ELETROCALHA' OU 'BANDEJA'
    :return: dict() {'codigo_material': valor} Ex -> {'MMAVPI00100': '2', 'MVE0NE5000O': '3' ...}
    """
    tipos_materiais = [tipo_material.pk for tipo_material in TbLstMatTipoMateriais.objects.all()]
    for tipo_material in tipos_materiais:
        for band_eletro in (bloco_bandeja, bloco_eletrocalha):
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
                                matcode_aux = matcode
                                filter_valid = True
                                for part_code in split_percent:
                                    if part_code in matcode_aux:
                                        matcode_aux.replace(part_code, '')
                                    else:
                                        filter_valid = False
                                        break
                                if filter_valid:
                                    return return_list_material_talas(obj_tala)
                                #matcode_filter = split_percent[first_element_list]
                            else:
                                if matcode_filter in matcode:
                                    return return_list_material_talas(obj_tala)

                if obj_tala.tb_lst_mat_t_tala == tala_simples: # quando for tala simples é necessário pegar o grupo que que está naquela OS
                    qset_filtros = TbLstMatGMatFilhosFiltros.objects.filter(tb_lst_mat_g_mat_ff_id_ft__tb_lst_mat_g_mat_ft_id_tala=obj_tala)

                    for filtro in qset_filtros:
                        matcode_filtro = filtro.tb_lst_mat_g_mat_ff_nome
                        if '%' in matcode_filtro:
                            split_percent = str(matcode_filtro).split('%')
                            matcode_aux = matcode
                            filter_valid = True
                            for part_code in split_percent:
                                if part_code in matcode_aux:
                                    matcode_aux.replace(part_code, '')
                                else:
                                    filter_valid = False
                                    break
                            if filter_valid:
                                return return_list_material_talas(obj_tala, quant=filtro.tb_lst_mat_g_mat_ff_id_ft.tb_lst_mat_g_mat_ft_qnt_talas)
                            # matcode_filter = split_percent[first_element_list]
                        else:
                            if matcode_filtro in matcode:
                                return return_list_material_talas(obj_tala, quant=filtro.tb_lst_mat_g_mat_ff_id_ft.tb_lst_mat_g_mat_ft_qnt_talas)
    return None


def find_extention_file(path_file: str):
    max_len_caracters_of_extetion_file = 4
    extention = path_file.split('.')[-1]
    if len(extention) > max_len_caracters_of_extetion_file:
        extention = ''
    return extention.upper()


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


def find_de_para_tampa(id_tipo_tampa_elet, id_tipo_tampa_band, matcode):
    """
    Função para encontrar o matcode da tampa que foi cadastrado
    :param id_tipo_tampa_elet: int() tipo de material cadastrado no front para diferenciar os vários cadastramentos das tampas
    :param id_tipo_tampa_band: int() tipo de material cadastrado no front para diferenciar os vários cadastramentos das tampas
    :param matcode: str() código do a1mat
    :return: tuple() (código da tampa, código presilha, quantidade presilha)
    """
    if str(matcode).startswith('JD'):
        tipo_bloco = bloco_eletrocalha
        id_tipo_tampa = id_tipo_tampa_elet
    else:
        tipo_bloco = bloco_bandeja
        id_tipo_tampa = id_tipo_tampa_band

    obj_depara_tampa = TbLstMatDeParaTampas.objects.filter(
        tb_lst_mat_dpt_id_tipo_tamp__tb_lst_mat_tipo_tamp_id=id_tipo_tampa,
        tb_lst_mat_dpt_band_ele=tipo_bloco,
        tb_lst_mat_dpt_cod=matcode)

    if obj_depara_tampa.exists():
        obj_depara_tampa = obj_depara_tampa[first_element_queryset]
        return obj_depara_tampa.tb_lst_mat_dpt_cod_tampa, obj_depara_tampa.tb_lst_mat_dpt_presilha, obj_depara_tampa.tb_lst_mat_dpt_quant
    return None, None, None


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
