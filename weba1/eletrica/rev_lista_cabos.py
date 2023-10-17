from .utils import *
from datetime import datetime
from a1hub.utils import create_path, zip_path
import openpyxl
from openpyxl.utils import get_column_letter, column_index_from_string
from openpyxl.styles import Border, Side, Font, Alignment, PatternFill
from openpyxl import load_workbook


@shared_task(bind=True, name='weba1.eletrica.create_ponto_consolidado_lista_cabos')
def create_ponto_consolidado_lista_cabos(self, osnum, area, debug=False):
    if not debug:
        progress = ProgressRecorder(create_ponto_consolidado_lista_cabos)
        progress.set_progress(1, 2, 'Coletando informações')

    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    actual_rev = select_last_rev_lista_cabos(ObjArea, ObjOs)
    all_datas = get_datas_for_export_lc(ObjArea, ObjOs)
    for key, info_cabos in all_datas.items():
        for tag_equip, list_info_cabo_equip in info_cabos.items():
            for info_cabo in list_info_cabo_equip:
                obj, created = TbRevisaoListaCabos.objects.update_or_create(tb_rev_lc_id_area=ObjArea,
                                                                         tb_rev_lc_id_os=ObjOs,
                                                                         tb_rev_lc_circuito=info_cabo[key_circuito_export_lc],
                                                                         tb_rev_lc_potencia=info_cabo[key_potencia_export_lc],
                                                                         tb_rev_lc_bobina=info_cabo[key_bobina_export_lc],
                                                                         tb_rev_lc_tipo_isolcao_cabo=info_cabo[key_class_isol_export_lc],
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


def select_last_rev_lista_cabos(obj_area, obj_os):

    actual_rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_area=obj_area, tb_rev_lc_id_os=obj_os)

    if actual_rev.exists():
        actual_rev = actual_rev.order_by("-tb_rev_lc_rev")[first_element_queryset].tb_rev_lc_rev + 1
    else:
        actual_rev = 0

    return actual_rev



@shared_task(bind=True, name='weba1.eletrica.export_lista_cabos')
def export_lista_cabos(self, os_num, area, cols_selected, debug=False):
    """
    Exporta a lista de cabos para um excel
    Parameters
    ----------
    os_num: Numero da os selecionada no front
    area: Area selecionada no front

    Returns
    -------
    Diretório do arquivo que a função gerou
    """
    pythoncom.CoInitialize()
    if not debug:
        progress = ProgressRecorder(export_lista_cabos)
        progress.set_progress(1, 3, 'Gerando os cabos para iniciar a exportação')
    # create_cabos_in_os(os_num, area, debug=True)
    app = xw.App(visible=True, add_book=True)
    ObjOs = return_tb_os(os_num)
    ObjArea = return_tb_area(ObjOs, area)
    if not debug:
        progress.set_progress(2, 3, 'Organizando os dados para preencher o arquivo')
    datas_for_excel_export = get_datas_for_export_lc(ObjArea, ObjOs)
    wb_base = xw.books.open(dir_template_export_lc)

    dir_new_xlsx_abas = os.path.join(create_path(), 'lc_separeted_abas.xlsx')
    new_wb = xw.books.open(dir_template_empty_file)

    for sheet_name in datas_for_excel_export:
        wb_base.sheets[0].name = sheet_name
        wb_base.sheets[sheet_name].api.Copy(After=new_wb.sheets[0].api)
    new_wb.save(dir_new_xlsx_abas)
    new_wb.close()
    wb_base.close()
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
    cols_remove = [col for col in cols_lc_verify if not col in cols_selected]
    file_xlsx = openpyxl.load_workbook(dir_new_xlsx_abas)
    actual_rev = select_last_rev_lista_cabos(ObjArea, ObjOs)
    if not debug:
        progress.set_progress(3, 3, 'Preenchendo o arquivo')
    for sheet_names in datas_for_excel_export:
        sheet_working = file_xlsx[sheet_names]
        line_insert_values = line_start_fill_excel_export_lc - 2
        for origem in datas_for_excel_export[sheet_names]:
            line_insert_values += 2
            cell_origem = sheet_working.cell(column=map_index_cols_export_lc[key_circuito_export_lc],
                                             row=line_insert_values)
            cell_origem.value = f'ORIGEM: {origem}'
            cell_origem.border = format_border
            cell_origem.fill = bg_color_origem
            cell_origem.font = format_str_origem
            cell_origem.alignment = align_cells_origem
            sheet_working.merge_cells(f'A{line_insert_values}:Q{line_insert_values}')
            TbRevisaoListaCabos.objects.filter()
            for dict_datas_cabo in datas_for_excel_export[sheet_names][origem]:
                line_insert_values += 1
                for col in dict_datas_cabo:
                    cell_content = sheet_working.cell(column=map_index_cols_export_lc[col], row=line_insert_values)
                    cell_content.value = dict_datas_cabo[col]
                    cell_content.border = format_border
                    cell_content.font = format_str_content
                    cell_content.alignment = align_cells
                    if dict_datas_cabo[key_circuito_export_lc] == '-':
                        cell_content.fill = bg_color_not_cabo
        for col in cols_remove:
            sheet_working.column_dimensions[get_column_letter(map_index_cols_export_lc[col])].hidden = True
        sheet_working.print_area = "A1:R" + str(sheet_working.max_row)
    file_xlsx.remove(file_xlsx['Planilha1'])
    dir_file_export_lc = os.path.join(create_path(), f'lc_{os_num}_{area}.xlsx')
    file_xlsx.save(dir_file_export_lc)
    app.quit()
    return dir_file_export_lc


def get_datas_for_export_lc_rev(area, osnum):
    ObjOs = return_tb_os(osnum)
    ObjArea = return_tb_area(ObjOs, area)
    TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_area=ObjArea, tb_rev_lc_id_os=ObjOs).distinct("tb_rev_lc_circuito", "tb_rev_lc_origem", "tb_rev_lc_destino")
