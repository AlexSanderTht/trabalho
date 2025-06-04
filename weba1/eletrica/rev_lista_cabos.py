from .utils import *
from datetime import datetime
from a1hub.utils import create_path, zip_path
import openpyxl
from openpyxl.utils import get_column_letter, column_index_from_string
from openpyxl.styles import Border, Side, Font, Alignment, PatternFill
from openpyxl import load_workbook
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from openpyxl.worksheet.copier import WorksheetCopy
import re
from math import ceil

@shared_task(bind=True, name='weba1.eletrica.create_ponto_consolidado_lista_cabos')
def create_ponto_consolidado_lista_cabos(self, osnum, area, debug=False):
    """
    Função para criar um ponto de consolidação da lista de cabos
    :param self: paramentro de shared task
    :param osnum: str() -> número da OS
    :param area: str() -> número da area
    :param debug: bool() -> booleano para debugar a função
    :return: str() -> resultado da task
    """

    status_duplicados, path_zip_txt = verify_duplicated_cable(osnum, area)

    if status_duplicados:
        return path_zip_txt

    if not debug:
        progress = ProgressRecorder(create_ponto_consolidado_lista_cabos)
        progress.set_progress(1, 3, 'Coletando informações')
    zip_file_path = export_lista_cabos_rev(osnum, area, [], generate_all_origens=False, debug=True)

    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    actual_rev = select_last_rev_lista_cabos(ObjOs, ObjArea)
    all_datas = get_datas_for_export_lc(ObjArea, ObjOs)
    for key, info_cabos in all_datas.items():
        for tag_equip, list_info_cabo_equip in info_cabos.items():
            for info_cabo in list_info_cabo_equip:
                obj = TbRevListaCabos(
                    tb_rev_lc_id_lig=info_cabo[key_id_ligacao_lc],
                    tb_rev_lc_id_equip_orig=info_cabo[key_id_equip_orig_lc],
                    tb_rev_lc_id_equip_dest=info_cabo[key_id_equip_dest_lc],
                    tb_rev_lc_id_area=ObjArea,
                    tb_rev_lc_id_os=ObjOs,
                    tb_rev_lc_circuito=info_cabo[key_circuito_export_lc],
                    tb_rev_lc_circuito_alt=info_cabo[key_circuito_alt_export_lc],
                    tb_rev_lc_potencia=info_cabo[key_potencia_export_lc],
                    tb_rev_lc_tensao=info_cabo[key_tensao_export_lc],
                    tb_rev_lc_bobina=info_cabo[key_bobina_export_lc],
                    tb_rev_lc_classe_isolacao=info_cabo[key_tipo_export_lc],
                    tb_rev_lc_tipo_isolacao_cabo=info_cabo[key_class_isol_export_lc],
                    tb_rev_lc_formacao=info_cabo[key_formacao_export_lc],
                    tb_rev_lc_secao=info_cabo[key_sec_export_lc],
                    tb_rev_lc_veia=info_cabo[key_veia_export_lc],
                    tb_rev_lc_origem=info_cabo[key_origem_export_lc],
                    tb_rev_lc_destino=info_cabo[key_destino_export_lc],
                    tb_rev_lc_cub_gav_orig=info_cabo[key_gav_origem_export_lc],
                    tb_rev_lc_cub_gav_dest=info_cabo[key_gav_dest_export_lc],
                    tb_rev_lc_distancia=info_cabo[key_dist_export_lc],
                    tb_rev_lc_regua_origem=info_cabo[key_regua_orig],
                    tb_rev_lc_regua_destino=info_cabo[key_regua_dest],
                    tb_rev_lc_borne_origem=info_cabo[key_borne_orig],
                    tb_rev_lc_borne_destino=info_cabo[key_borne_dest],
                    tb_rev_lc_rota=info_cabo[key_percurso_export_lc],
                    tb_rev_lc_notas=info_cabo[key_notas_export_lc],
                    tb_rev_lc_rev_consolidado=actual_rev,
                    tb_rev_lc_nome_aba=key,
                    tb_rev_lc_datetime=datetime.now())
                rev_cabo = actual_rev
                # Esse if só serve para verificar se houve mudanças no cabo anterior para o atual
                if actual_rev != 0:
                    obj_rev_lc = TbRevListaCabos.objects.filter(tb_rev_lc_id_area=ObjArea,
                                                                tb_rev_lc_id_lig=info_cabo[key_id_ligacao_lc],
                                                                tb_rev_lc_circuito_alt=info_cabo[
                                                                    key_circuito_alt_export_lc],
                                                                tb_rev_lc_rev_consolidado=actual_rev - 1)
                    if obj_rev_lc.exists():
                        obj_rev_lc = obj_rev_lc.first()

                        if obj == obj_rev_lc:
                            rev_cabo = obj_rev_lc.tb_rev_lc_rev_lista
                obj.tb_rev_lc_rev_lista = rev_cabo
                obj.save()

    path_to_consolidate_file = create_path_new_new_consolidacao_lista_cabos(osnum, area, str(actual_rev), zip_file_path)
    obj_ponto_consoidacao = TbArquivosPontoConsolidacaoListaCabos(tb_arq_con_lc_id_os=ObjOs,
                                                                  tb_arq_con_lc_id_area=ObjArea,
                                                                  tb_arq_con_lc_rev_consolidacao=actual_rev,
                                                                  tb_arq_con_lc_path_file=path_to_consolidate_file)
    obj_ponto_consoidacao.save()

    return "Revisão criada conforme solicitação"


def verify_duplicated_cable(num_os: str, area: str):
    """
    Função que verifica se há cabos duplicados, retorna tupla de verificação
    :param num_os: str() -> numero da os
    :param area: str() -> numero da area
    :return: tuple() (bool_verificador, path_txt)
    """
    ObjOs = return_tb_os(num_os)
    ObjArea = return_tb_area(ObjOs, area)
    TagsInArea = [ObjEqpSubArea.tb_eq_sub_area_tag for ObjEqpSubArea in
                  TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area=ObjArea)]
    queryset_ligs = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=ObjOs,
                                             tb_lig_id_orig_eq_ele__tb_eq_ele_tag__in=TagsInArea)
    revs_list_cabos = [obj_rev.tb_lc_tags_tag_cabo for obj_rev in
                       TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__tb_lista_cabos_id_lig__in=queryset_ligs)]

    set_rev_list_cabos = set(revs_list_cabos)
    path_file = ''
    dict_cabo_count = dict()
    temp_path = create_path()
    file_txt = temp_path + r'\log_txt_tags_duplicadas.txt'
    list_of_duplicated = list()
    if len(revs_list_cabos) != len(set_rev_list_cabos):
        dict_cabo_count = get_stats(revs_list_cabos)
        for key, value in dict_cabo_count.items():
            if value > 1:
                list_of_duplicated.append(key)
        with open(file_txt, 'w+') as file:
            s = "\n".join(list_of_duplicated)
            file.write(s)
        path_file = zip_path(temp_path)
        return True, path_file
    else:
        return False, ''


def get_stats(list_of_ids: list):
    """
    Dada uma lista de tag de cabos, retona um dicionário que conta as aparições
    :param list_of_ids: list() -> lista com a tag dos cabos
    :return: dict()-> dicionário com contágens
    Example: [1, 2, 3, 1, 2] -> {1: 2, 2: 1, 3: 1}
    Optionally allows to update an existing dictionary of counts
    """
    counts = {}
    for tag_cabo in list_of_ids:
        counts[tag_cabo] = counts.get(tag_cabo, 0) + 1
    return counts


def create_path_new_new_consolidacao_lista_cabos(num_os, num_area, num_rev, temp_path):
    path_for_file = path_geracao_cabos_consolidado % (num_os, num_area, num_rev)
    os.makedirs(path_for_file, exist_ok=True)
    shutil.copy2(temp_path, path_for_file)
    direc = os.listdir(path_for_file)
    for file in direc:
        if os.path.isfile(path_for_file + '\\' + file):
            return path_for_file + '\\' + file
    return ''


@shared_task(bind=True, name='weba1.eletrica.gerar_ponto_consolidacao_lista_cabos')
def gerar_ponto_consolidacao_lista_cabos(self, osnum, area, debug=False):
    """
    Função para criar um ponto de consolidação da lista de cabos
    :param self: paramentro de shared task
    :param osnum: str() -> número da OS
    :param area: str() -> número da area
    :param debug: bool() -> booleano para debugar a função
    :return: str() -> resultado da task
    """

    if not debug:
        progress = ProgressRecorder(gerar_ponto_consolidacao_lista_cabos)
        progress.set_progress(1, 3, 'Coletando informações')

    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    actual_rev = select_last_rev_lista_cabos(ObjOs, ObjArea)
    all_datas = get_datas_for_export_lc(ObjArea, ObjOs)
    for key, info_cabos in all_datas.items():
        for tag_equip, list_info_cabo_equip in info_cabos.items():
            for info_cabo in list_info_cabo_equip:
                obj, created = TbRevisaoListaCabos.objects.update_or_create(tb_rev_lc_id_area=ObjArea,
                                                                            tb_rev_lc_id_os=ObjOs,
                                                                            tb_rev_lc_circuito=info_cabo[key_circuito_export_lc],
                                                                            tb_rev_lc_potencia=info_cabo[key_potencia_export_lc],
                                                                            tb_rev_lc_tensao=info_cabo[key_tensao_export_lc],
                                                                            tb_rev_lc_bobina=info_cabo[key_bobina_export_lc],
                                                                            tb_rev_lc_classe_isolacao=info_cabo[key_tipo_export_lc],
                                                                            tb_rev_lc_tipo_isolacao_cabo=info_cabo[key_class_isol_export_lc],
                                                                            tb_rev_lc_formacao=info_cabo[key_formacao_export_lc],
                                                                            tb_rev_lc_secao=info_cabo[key_sec_export_lc],
                                                                            tb_rev_lc_veia=info_cabo[key_veia_export_lc],
                                                                            tb_rev_lc_origem=info_cabo[key_origem_export_lc],
                                                                            tb_rev_lc_destino=info_cabo[key_destino_export_lc],
                                                                            tb_rev_lc_cub_gav_orig=info_cabo[key_gav_origem_export_lc],
                                                                            tb_rev_lc_cub_gav_dest=info_cabo[key_gav_dest_export_lc],
                                                                            tb_rev_lc_cub_distancia=info_cabo[key_dist_export_lc],
                                                                            tb_rev_lc_cub_rota=info_cabo[key_percurso_export_lc],
                                                                            tb_rev_lc_notas=info_cabo[key_notas_export_lc],
                                                                            tb_rev_lc_rev=actual_rev,
                                                                            tb_rev_lc_nome_aba=key,
                                                                            tb_rev_lc_datetime=datetime.now())
    return "Revisão criada conforme solicitação"


@shared_task(bind=True, name='weba1.eletrica.export_rotas_padrao_a1pro')
def export_rotas_padrao_a1pro(self, os_num, area, debug=False):
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)
    temp_path = create_path()
    shutil.copy2(dir_template_rotas_padrao_a1pro, temp_path)
    direc = os.listdir(temp_path)
    list_of_insert_rotas_arq_padrao_a1pro = list()  # lista que terá padrão para preenchimento no excel
    # (ID:, Nome do Cabo:, Tipo Isol:, Class Isol.:, Forma:, Seção:, Origem:, Destino:,
    # Comp.Elet.:, Folga:, Comprimento Total c/ Folga:, Rota)
    if not debug:
        progress = ProgressRecorder(export_rotas_padrao_a1pro)
        progress.set_progress(1, 3, 'Iniciando geração')
    for file in direc:
        if os.path.isfile(temp_path + '\\' + file):
            complete_path_excel = temp_path + '\\' + file
            all_datas = get_datas_for_export_lc(ObjArea, ObjOs)
            for key, info_cabos in all_datas.items():
                for tag_equip, list_info_cabo_equip in info_cabos.items():
                    if not debug:
                        progress.set_progress(2, 3, f'Inserindo no arquivo equipamento: {tag_equip}')
                    for info_cabo in list_info_cabo_equip:
                        id_ligacao = info_cabo[key_id_ligacao_lc]
                        nome_do_cabo = info_cabo[key_circuito_export_lc]
                        tipo_isol = info_cabo[key_class_isol_export_lc]
                        class_isol = info_cabo[key_tipo_export_lc]
                        formacao = info_cabo[key_formacao_export_lc]
                        sessao_cabo = info_cabo[key_sec_export_lc]
                        origem = info_cabo[key_origem_export_lc]
                        destino = info_cabo[key_destino_export_lc]
                        comp_elet = ''  # valor a ser preenchido pelo usuário
                        folga = ''  # valor a ser preenchido pelo usuário
                        comp_total = ''  # valor a ser preenchido pelo usuário
                        rota = ''  # valor a ser preenchido pelo usuário
                        list_of_insert_rotas_arq_padrao_a1pro.append((id_ligacao, nome_do_cabo, tipo_isol, class_isol,
                                                                      formacao, sessao_cabo, origem, destino, comp_elet,
                                                                      folga, comp_total, rota))

            wb = openpyxl.load_workbook(complete_path_excel)
            ws = wb.active
            num_colunas = ws.max_column
            primeira_linha_vazia = ws.max_row + 1

            # Preencher os dados no Excel linha a linha
            for linha, tupla in enumerate(list_of_insert_rotas_arq_padrao_a1pro, start=primeira_linha_vazia):
                if len(tupla) != num_colunas:
                    raise ValueError(f"Cada tupla deve ter exatamente {num_colunas} valores, mas recebeu {len(tupla)}")
                for col, valor in enumerate(tupla, start=1):
                    ws.cell(row=linha, column=col, value=valor)

            # Salvar o arquivo
            wb.save(complete_path_excel)

            pythoncom.CoInitialize()
            app = xw.App(visible=True, add_book=True)
            app.quit()
            break

    zip_path_ = zip_path(temp_path)
    return zip_path_


@shared_task(bind=True, name='weba1.eletrica.export_rotas_padrao_e3d')
def export_rotas_padrao_e3d(self, os_num, area, debug=False):
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)
    temp_path = create_path()
    shutil.copy2(dir_template_rotas_padrao_a1pro, temp_path)
    zip_path_ = zip_path(temp_path)
    return zip_path_


@shared_task(bind=True, name='weba1.eletrica.export_lista_cabos_rev')
def export_lista_cabos_rev(self, os_num, area, cols_selected, generate_all_origens=True, debug=False):
    """
    Função para exportar a lista de cabos com revisão
    :param os_num: str() -> numero da os
    :param area: str() -> numero da area
    :param cols_selected: dict() -> informação das colunas selecionada
    :param generate_all_origens: bool() -> Booleano para gerar planilha excel com todas as origens
    :param debug: bool() -> variavel para debugar a função
    :return: None
    """

    if not debug:
        progress = ProgressRecorder(export_lista_cabos_rev)
        progress.set_progress(1, 3, 'Gerando os cabos para iniciar a exportação')

    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)
    revs_list_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_id_area=ObjArea, tb_rev_lc_id_os=ObjOs)
    obj_dados = TbDadosDocumentosListaCabos.objects.filter(tb_ddlc_id_area=ObjArea)
    time_now = datetime.now().strftime('%H-%M-%S')
    info_doc_num_a1 = None
    info_doc_rev_a1 = None
    info_doc_num_clt = None
    info_doc_rev_clt = None
    dados_doc_path_template = None
    dados_doc_path_capa = None
    actual_rev = select_last_rev_lista_cabos(ObjOs, ObjArea)
    if obj_dados.exists():
        obj_dados = obj_dados.first()
        info_doc_num_a1 = obj_dados.tb_ddlc_n_doc_a1
        info_doc_rev_a1 = obj_dados.tb_ddlc_n_rev_a1
        info_doc_num_clt = obj_dados.tb_ddlc_n_doc_cliente
        info_doc_rev_clt = obj_dados.tb_ddlc_n_rev_cliente
        dados_doc_path_template = obj_dados.tb_ddlc_path_templates if obj_dados.tb_ddlc_path_templates else dir_template_export_lc_abas
        dados_doc_path_capa = obj_dados.tb_ddlc_path_capa
    else:

        dados_doc_path_template = dir_template_export_lc_abas
    temp_path = create_path()
    dir_template_empty_abas = os.path.join(temp_path, f'dir_template_export_lc_abas{time_now}.xlsx')
    shutil.copy(dados_doc_path_template, dir_template_empty_abas)

    columns_to_hide = find_columns_to_hide(cols_selected)
    dict_itens_exists = dict()
    datas_for_excel_export = get_datas_for_export_lc(ObjArea, ObjOs)
    for sheet_names in datas_for_excel_export:
        for origem in datas_for_excel_export[sheet_names]:
            for dict_datas_cabo in datas_for_excel_export[sheet_names][origem]:
                new_tag_reg = replace_all_special_caracteres_for_underscor(dict_datas_cabo[key_circuito_export_lc])
                if sheet_names in dict_itens_exists:
                    internal_dict = dict_itens_exists[sheet_names]
                    origem_tag = dict_datas_cabo[key_origem_export_lc]
                    if origem_tag in internal_dict:
                        internal_dict[origem_tag].append(f"{dict_datas_cabo[key_destino_export_lc]}%%{new_tag_reg}")
                    else:
                        internal_dict[origem_tag] = [f"{dict_datas_cabo[key_destino_export_lc]}%%{new_tag_reg}"]
                else:
                    origem_tag = dict_datas_cabo[key_origem_export_lc]
                    dict_itens_exists[sheet_names] = {
                        origem_tag: [f"{dict_datas_cabo[key_destino_export_lc]}%%{new_tag_reg}"]}

    for revi in revs_list_cabos:
        sheet_names = revi.tb_rev_lc_nome_aba
        new_tag_reg = replace_all_special_caracteres_for_underscor(revi.tb_rev_lc_circuito)
        if sheet_names in dict_itens_exists:
            internal_dict = dict_itens_exists[sheet_names]
            origem_tag = revi.tb_rev_lc_origem
            if origem_tag in internal_dict:
                cabo_exists_in_actual_rev = False
                for tag_cabo_destino in internal_dict[origem_tag]:
                    if f"{revi.tb_rev_lc_destino}%%{new_tag_reg}" in tag_cabo_destino:
                        cabo_exists_in_actual_rev = True
                if not cabo_exists_in_actual_rev:
                    internal_dict[origem_tag].append(
                        f"{revi.tb_rev_lc_destino}%%{new_tag_reg}")
            else:
                internal_dict[origem_tag] = [
                    f"{revi.tb_rev_lc_destino}%%{new_tag_reg}"]
        else:
            origem_tag = revi.tb_rev_lc_origem
            dict_itens_exists[sheet_names] = {origem_tag: [f"{revi.tb_rev_lc_destino}%%{new_tag_reg}"]}

    if dados_doc_path_capa:
        try:
            append_capa_to_template(dir_template_empty_abas, dados_doc_path_capa)
        except Exception as e:
            print(f'{e}')

    pythoncom.CoInitialize()
    app = xw.App(visible=True, add_book=True)
    sleep(2)
    wb_base = xw.books.open(dir_template_empty_abas)

    # criar uma lista com o nome das planilhas que não são a CAPA
    list_name_sheets_not_capa = [sheet.name for sheet in wb_base.sheets if sheet.name != 'CAPA']
    list_sheets_delete = list()
    list_sheets_exists_a1_pro = list(datas_for_excel_export.keys())
    list_sheets_exists_a1_pro.append('CAPA')

    for sheet in wb_base.sheets:
        if sheet.name not in list_sheets_exists_a1_pro:
            sheet.delete()

    for name_sheet in list_name_sheets_not_capa:
        if name_sheet not in datas_for_excel_export:
            list_sheets_delete.append(name_sheet)

    if not debug:
        progress.set_progress(2, 3, 'Organizando os dados para preencher o arquivo')
    wb_base.save(dir_template_empty_abas)
    wb_base.close()
    format_str_origem = openpyxl.styles.Font(name="Tahoma", sz=12, bold=True)
    format_str_content = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False)
    format_str_cancel = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False, strikethrough=True)
    # align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
    align_cells_origem = openpyxl.styles.Alignment(horizontal="left", vertical="center")
    format_border = openpyxl.styles.Border(left=openpyxl.styles.Side(style='thin', color='000000'),
                                           right=openpyxl.styles.Side(style='thin', color='000000'),
                                           top=openpyxl.styles.Side(style='thin', color='000000'),
                                           bottom=openpyxl.styles.Side(style='thin', color='000000'))
    bg_color_origem = openpyxl.styles.PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type='solid')
    bg_color_rev = openpyxl.styles.PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type='solid')
    bg_color_not_cabo = openpyxl.styles.PatternFill(start_color="FF9900", end_color="FF9900", fill_type='solid')
    file_xlsx = openpyxl.load_workbook(dir_template_empty_abas)
    align_cells = openpyxl.styles.Alignment(horizontal="center", vertical="center")
    align_cells_with_wrap = openpyxl.styles.Alignment(wrap_text=True)
    if not debug:
        progress.set_progress(3, 3, 'Preenchendo o arquivo')
    for sheet_name, internal_dict in dict_itens_exists.items():
        line_insert_values = line_start_fill_excel_export_lc - 2
        sheet_working = file_xlsx[sheet_name]
        sheet_working["S2"] = info_doc_num_a1
        sheet_working["S4"] = info_doc_num_clt
        sheet_working["T2"] = info_doc_rev_a1
        sheet_working["T4"] = info_doc_rev_clt
        for tag_origem, list_str_destino_circuito in internal_dict.items():
            if not generate_all_origens:  # se estiver setado para não gerar as origens que não tem cabo entra no if
                if len(list_str_destino_circuito) == 1:  # se caso só tiver 1 circuito dentro da list_str_destino_circuito
                    content_list = list_str_destino_circuito[0].split("%%")[
                        1]  # pega o campo relacionado ao nome do circuito
                    if content_list == '_':
                        continue
            # print(tag_origem)
            line_insert_values += 2
            cell_origem = sheet_working.cell(column=map_index_cols_export_lc[key_circuito_export_lc],
                                             row=line_insert_values)
            cell_origem.value = f'ORIGEM: {tag_origem}'
            cell_origem.border = format_border
            cell_origem.fill = bg_color_origem
            cell_origem.font = format_str_origem
            cell_origem.alignment = align_cells_origem

            sheet_working.merge_cells(f'A{line_insert_values}:T{line_insert_values}')
            for str_destino_circuito in list_str_destino_circuito:
                # print(str_destino_circuito)
                # variavel utilizada para não pintar cabos cancelados quando a diferença da revisão é maior do que 1
                cabo_cancelado_rev_atual = True
                line_insert_values += 1
                tag_destino, tag_cabo = str(str_destino_circuito).split("%%")
                dict_actual_cabo = None
                if sheet_name in datas_for_excel_export:
                    if tag_origem in datas_for_excel_export[sheet_name]:
                        for cabos in datas_for_excel_export[sheet_name][tag_origem]:
                            if key_circuito_alt_export_lc in cabos:
                                if tag_cabo == cabos[key_circuito_alt_export_lc]:
                                    dict_actual_cabo = cabos
                            else:
                                if tag_cabo == '_':
                                    dict_actual_cabo = cabos

                obj_rev_cabo = TbRevListaCabos.objects.filter(tb_rev_lc_id_area=ObjArea, tb_rev_lc_id_os=ObjOs,
                                                              tb_rev_lc_circuito_alt=tag_cabo,
                                                              tb_rev_lc_origem=tag_origem,
                                                              tb_rev_lc_destino=tag_destino).order_by(
                    "-tb_rev_lc_rev_consolidado")
                dict_rev_cabo = dict()
                if obj_rev_cabo.exists():
                    obj_rev_cabo = obj_rev_cabo[first_element_queryset]
                    dict_rev_cabo = transform_obj_rev_lista_cabos_in_dict(obj_rev_cabo)
                else:
                    dict_rev_cabo = None
                # se entrar dentro desse if eu não sei o que aconteceu então só continua
                if not dict_actual_cabo and not dict_rev_cabo:
                    line_insert_values += -1
                    continue

                # esse caso aqui é quando ha cabos que foram gerados mas não ha revisão o que geraria linhas de cancelamento
                if not dict_actual_cabo and dict_rev_cabo:
                    id_lig = TbRevListaCabos.objects.get(pk=dict_rev_cabo[key_id_ligacao_lc]).tb_rev_lc_id_lig
                    obj_equip = TbLigacao.objects.filter(tb_lig_id=id_lig)
                    if obj_equip.exists():
                        obj_ligacao = obj_equip[first_element_queryset]
                        if obj_ligacao.tb_lig_gera_cabos == 1:
                            line_insert_values += -1
                            continue
                    dif_rev_cabo_cancelado = actual_rev - int(dict_rev_cabo[key_rev_consol_export_lc])
                    if dif_rev_cabo_cancelado > 1:
                        cabo_cancelado_rev_atual = False

                cabo_alterado = False
                # loop para ir coluna a coluna, verificando se houve alguma modificação e preenche o valor da celula do
                # Excel
                for col in map_index_cols_export_lc:

                    # Condição 1: cabo existe na revisão atual mas não está contido em nenhuma revisão passada
                    if dict_actual_cabo and not dict_rev_cabo:
                        cell_content = sheet_working.cell(column=map_index_cols_export_lc[col], row=line_insert_values)
                        # sheet_working.row_dimensions[line_insert_values].height = base_height_for_excel
                        cell_content.value = dict_actual_cabo[col] if col in map_index_cols_export_lc.keys() else '-'
                        cell_content.border = format_border
                        cell_content.font = format_str_content

                        if col == key_percurso_export_lc:
                            cell_content.alignment = align_cells_with_wrap
                        else:
                            cell_content.alignment = align_cells

                        # se caso a revisão que esteja gerando seja a primeira então não pinta de amarelo
                        if actual_rev != 0:
                            cell_content.fill = bg_color_rev

                    # Condição 2: Cabo não existe na revisão atual, pórem houve em algum momento uma revisão desse cabo
                    if not dict_actual_cabo and dict_rev_cabo:
                        cell_content = sheet_working.cell(column=map_index_cols_export_lc[col], row=line_insert_values)

                        if col in map_index_cols_export_lc.keys():
                            if col == key_dist_export_lc: #if para zerar a revisão de cabos cancelados
                                cell_content.value = '0'
                            else:
                                cell_content.value = dict_rev_cabo[col]
                        else:
                            cell_content.value = '-'
                        if cabo_cancelado_rev_atual:
                            cell_content.fill = bg_color_rev
                        cell_content.border = format_border
                        cell_content.font = format_str_cancel

                        if col == key_percurso_export_lc:
                            cell_content.alignment = align_cells_with_wrap
                        else:
                            cell_content.alignment = align_cells
                        if dict_rev_cabo[key_circuito_export_lc] == '-':
                            cell_content.fill = bg_color_not_cabo

                    # Condição 3: Cabo possui uma revisão, e nesse loop entra para verificar se algum campo mudou
                    if dict_actual_cabo and dict_rev_cabo:
                        cell_content = sheet_working.cell(column=map_index_cols_export_lc[col], row=line_insert_values)
                        # Verifica campo a campo se os valores estão diferentes
                        if dict_actual_cabo[col] != dict_rev_cabo[col]:
                            if col != key_rev_export_lc:
                                cabo_alterado = True
                                cell_content.fill = bg_color_rev

                        # condição especial para cabos que estão sofrendo revisão
                        cell_content.value = str(
                            dict_actual_cabo[col]) if col in map_index_cols_export_lc.keys() else '-'
                        # Condição para alterar só a coluna de revisão
                        if col == key_rev_export_lc:
                            # Caso esteja na coluna de revisão e caso foi constatado que houve alteração atraves da
                            # da variavel cabo_alterado então modifica a coluna e o valor
                            if cabo_alterado:
                                cell_content.value = str(dict_actual_cabo[col])
                                cell_content.fill = bg_color_rev
                            else:
                                cell_content.value = str(dict_rev_cabo[col])
                        cell_content.border = format_border
                        cell_content.font = format_str_content
                        if col == key_percurso_export_lc:
                            cell_content.alignment = align_cells_with_wrap
                        else:
                            cell_content.alignment = align_cells
                        if dict_actual_cabo[key_circuito_export_lc] == '-':
                            cell_content.fill = bg_color_not_cabo

            sheet_working.print_area = "A1:T" + str(sheet_working.max_row)
        for col in columns_to_hide:
            sheet_working.column_dimensions[col].hidden = True
    tmp_path = create_path()

    dir_file_export_lc = os.path.join(tmp_path, f'lc_{os_num}_{area}.xlsx')
    file_xlsx.save(dir_file_export_lc)
    app.quit()
    path_file_status_geracao = get_file_status_geracao(ObjOs, ObjArea)
    try:
        shutil.copy2(path_file_status_geracao, tmp_path)
    except Exception as e:
        print()
    zip_path_ = zip_path(tmp_path)
    return zip_path_


def multi_split(tag: str):
    # separate on non-alphanumeric
    parts = tag.split('_')
    return [p for p in parts if p]


def build_tag_regex(tag):
    tag_parts = multi_split(tag)
    pattern = '^' + r'\W*'.join(tag_parts) + '$'
    return pattern


def append_capa_to_template(path_file_template, path_file_capa):
    # Load workbooks
    source_workbook = xw.Book(path_file_capa)  # Open the source workbook
    destination_workbook = xw.Book(path_file_template)  # Open the destination workbook

    # Access the 'CAPA' sheet in the source workbook
    capa_sheet = source_workbook.sheets['CAPA']

    # Copy the 'CAPA' sheet to the destination workbook
    capa_sheet.api.Copy(Before=destination_workbook.sheets[0].api)  # Copy after the last sheet

    # Save and close the workbooks
    destination_workbook.save(path_file_template)
    source_workbook.close()
    destination_workbook.close()


def transform_obj_rev_lista_cabos_in_dict(obj_rev_list_cabos: TbRevListaCabos):
    """
    Função para transformar um objeto de revisão da lista de cabos em um dicionários que é igual ao dicionário
    map_index_cols_export_lc
    :param obj_rev_list_cabos: TbRevisaoLista() -> objeto de revisão
    :return: dict() -> retorna dicionário semelhante a map_index_cols_export_lc
    """
    new_dict = dict()
    new_dict[key_id_ligacao_lc] = obj_rev_list_cabos.pk
    new_dict[key_id_equip_orig_lc] = obj_rev_list_cabos.tb_rev_lc_id_equip_orig
    new_dict[key_id_equip_dest_lc] = obj_rev_list_cabos.tb_rev_lc_id_equip_dest
    new_dict[key_circuito_export_lc] = obj_rev_list_cabos.tb_rev_lc_circuito
    new_dict[key_circuito_alt_export_lc] = obj_rev_list_cabos.tb_rev_lc_circuito_alt
    new_dict[key_nome_aba] = obj_rev_list_cabos.tb_rev_lc_nome_aba
    new_dict[key_tipo_export_lc] = obj_rev_list_cabos.tb_rev_lc_classe_isolacao
    new_dict[key_class_isol_export_lc] = obj_rev_list_cabos.tb_rev_lc_tipo_isolacao_cabo
    new_dict[key_formacao_export_lc] = obj_rev_list_cabos.tb_rev_lc_formacao
    new_dict[key_sec_export_lc] = str(obj_rev_list_cabos.tb_rev_lc_secao).replace('.', ",")
    new_dict[key_origem_export_lc] = obj_rev_list_cabos.tb_rev_lc_origem
    new_dict[key_destino_export_lc] = obj_rev_list_cabos.tb_rev_lc_destino
    new_dict[key_dist_export_lc] = ceil(convert_to_float(obj_rev_list_cabos.tb_rev_lc_distancia))
    new_dict[key_percurso_export_lc] = obj_rev_list_cabos.tb_rev_lc_rota
    new_dict[key_notas_export_lc] = obj_rev_list_cabos.tb_rev_lc_notas
    new_dict[key_rev_export_lc] = str(obj_rev_list_cabos.tb_rev_lc_rev_lista)
    new_dict[key_rev_consol_export_lc] = str(obj_rev_list_cabos.tb_rev_lc_rev_consolidado)
    new_dict[key_funcao_export_lc] = ''
    new_dict[key_gav_origem_export_lc] = obj_rev_list_cabos.tb_rev_lc_cub_gav_orig
    new_dict[key_gav_dest_export_lc] = obj_rev_list_cabos.tb_rev_lc_cub_gav_dest
    new_dict[key_tensao_export_lc] = obj_rev_list_cabos.tb_rev_lc_tensao
    new_dict[key_potencia_export_lc] = obj_rev_list_cabos.tb_rev_lc_potencia
    new_dict[key_bobina_export_lc] = obj_rev_list_cabos.tb_rev_lc_bobina
    new_dict[key_veia_export_lc] = obj_rev_list_cabos.tb_rev_lc_veia

    new_dict[key_regua_orig] = '-'
    new_dict[key_regua_dest] = '-'
    new_dict[key_borne_orig] = '-'
    new_dict[key_borne_dest] = '-'

    return new_dict


def find_columns_to_hide(columns_hide: list):
    """
    Função que, a partir dos dados do front, seleciona qual a coluna que oculta dentro do excel de lista de cabos
    :param columns_hide: lista com colunas do front
    'B' -> tensao
    'H' -> veia
    'K' -> regua_origem
    'L' -> borne_origem
    'O' -> regua_dest
    'P' -> borne_dest
    :return:
    """
    list_column_hide = ['B', 'H', 'K', 'L', 'O', 'P']
    for col in columns_hide:
        if col == 'tensao':
            list_column_hide.remove('B')
        elif col == 'veia':
            list_column_hide.remove('H')
        elif col == 'regua_origem':
            list_column_hide.remove('K')
        elif col == 'borne_origem':
            list_column_hide.remove('L')
        elif col == 'regua_dest':
            list_column_hide.remove('O')
        elif col == 'borne_dest':
            list_column_hide.remove('P')

    return list_column_hide
