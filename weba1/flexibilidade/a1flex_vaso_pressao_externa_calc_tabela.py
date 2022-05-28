from os import path as ospath
from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency
from a1hub.utils import Query, return_regex, regex_to_area
from django.db import IntegrityError
from openpyxl import Workbook, load_workbook
from .a1flex_vaso_pressao_externa import PressaoExterna


def CalcularTabelaPressaoExt(tabela):
    caminho = "//carvalho/eng/APL/FLEX/PRESSAO_EXTERNA/Tabela_Padrão_Pressão_Externa_Calculada.xlsx"
    wb = load_workbook(tabela, data_only=True)
    sheet_ranges = wb[wb.sheetnames[0]]
    numero_linha = 4

    for col in ['G', 'H', 'I', 'J', 'K', 'L']:
        # Reexibe as colunas de resultados
        sheet_ranges.column_dimensions[col].hidden = False 

    # VERIFICAR SE O MATERIAL DA COLUNA C É O MESMO DO BANCO DE DADOS (FUTURO)

    for n in range(numero_linha, len(sheet_ranges['A']) + 1):
        if sheet_ranges['A' + str(n)].value is not None and sheet_ranges['B' + str(n)].value is not None and sheet_ranges['C' + str(n)].value is not None and sheet_ranges['E' + str(n)].value is not None and sheet_ranges['F' + str(n)].value is not None:
            # Se a linha está completamente preenchida
            temperatura = sheet_ranges['A' + str(n)].value
            do = sheet_ranges['B' + str(n)].value
            pressao = sheet_ranges['C' + str(n)].value
            material = sheet_ranges['D' + str(n)].value.strip()
            t = sheet_ranges['E' + str(n)].value
            l = sheet_ranges['F' + str(n)].value
            calc = PressaoExterna(do, t, material, temperatura, l, pressao)
            pa = calc.pa
            espess_otima = calc.totimo
            comp_otimo = calc.lotimo
            fator_a = calc.a
            fator_b = calc.b
            tabela_material = calc.tabela

            sheet_ranges['G' + str(n)].value = pa
            sheet_ranges['H' + str(n)].value = espess_otima
            sheet_ranges['I' + str(n)].value = comp_otimo
            sheet_ranges['J' + str(n)].value = fator_a
            sheet_ranges['K' + str(n)].value = fator_b
            sheet_ranges['L' + str(n)].value = tabela_material
            wb.save(caminho)
    
    return caminho
    
def DownloadTabelaCalculada():
    caminho = "//carvalho/eng/APL/FLEX/PRESSAO_EXTERNA/Tabela_Padrão_Pressão_Externa_Calculada.xlsx"
    return caminho