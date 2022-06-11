from os import path as ospath
import celery
from celery import Celery
from celery_progress.backend import ProgressRecorder
from openpyxl import load_workbook
from .a1flex_vaso_pressao_externa import PressaoExterna
app = Celery()


@celery.task(bind=True)
def CalcularTabelaPressaoExt(self, caminho, teste):
    progress_recorder = ProgressRecorder(self)
    wb = load_workbook(caminho, data_only=True)
    sheet_ranges = wb[wb.sheetnames[0]]
    linhas_preenchidas = []
    numero_linha = 4

    for col in ['G', 'H', 'I', 'J', 'K', 'L']:
        # Reexibe as colunas de resultados
        sheet_ranges.column_dimensions[col].hidden = False 

    # TODO: VERIFICAR SE O MATERIAL DA COLUNA C É O MESMO DO BANCO DE DADOS (FUTURO)

    for n in range(numero_linha, len(sheet_ranges['A']) + 1):
        if sheet_ranges['A' + str(n)].value is not None and sheet_ranges['B' + str(n)].value is not None and sheet_ranges['C' + str(n)].value is not None and sheet_ranges['E' + str(n)].value is not None and sheet_ranges['F' + str(n)].value is not None:
            # Se a linha está completamente preenchida
            linhas_preenchidas.append(n)
    
    progress_recorder.set_progress(0, len(linhas_preenchidas), 'Calculando linha {} de {} linha(s).'.format(0, len(linhas_preenchidas)))
    cont = 0
    for n in linhas_preenchidas:
        progress_recorder.set_progress(cont, len(linhas_preenchidas), 'Calculando linha {} de {} linha(s).'.format(cont, len(linhas_preenchidas)))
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
        cont += 1

    return 