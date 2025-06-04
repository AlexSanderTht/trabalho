from ast import Try
from os import path as ospath
import celery
from celery import Celery, Task, shared_task
from celery_progress.backend import ProgressRecorder
from numpy import isin, mat
from openpyxl import load_workbook, styles
from openpyxl.comments import Comment
from .a1flex_vaso_pressao_externa import PressaoExterna
from flexibilidade.models import TbVpeS
app = Celery()


# TODO: VERIFICAR SE OS MATERIAIS NA ABA OCULTA DO EXCEL PADRÃO SÃO OS MESMOS DO BANCO, CASO CONTRÁRIO ATUALIZAR TABELA PADRÃO
# TODO: Se há na planilha algum comentário antigo da ferramenta: verificar se já foi solucionado, se sim retirar o comentário. (Verificar pelo autor do comentário para não apagar possíveis comentários do usuário)

@shared_task(bind=True)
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
    materiais = TbVpeS.objects.values('material').distinct()
    list_mat = []
    for material in materiais:
        list_mat.append(material['material'])

    for n in range(numero_linha, len(sheet_ranges['A']) + 1):
        if sheet_ranges['A' + str(n)].value is not None and sheet_ranges['B' + str(n)].value is not None and sheet_ranges['C' + str(n)].value is not None and sheet_ranges['E' + str(n)].value is not None and sheet_ranges['F' + str(n)].value is not None:
            # Se a linha está completamente preenchida
            linhas_preenchidas.append(n)
    
    progress_recorder.set_progress(0, len(linhas_preenchidas), 'Calculando linha {} de {} linha(s).'.format(0, len(linhas_preenchidas)))
    cont = 0
    for n in linhas_preenchidas:
        cond = True
        progress_recorder.set_progress(cont, len(linhas_preenchidas), 'Calculando linha {} de {} linha(s).'.format(cont, len(linhas_preenchidas)))
        temperatura = sheet_ranges['A' + str(n)].value
        cond = check_cell_value(sheet_ranges['A' + str(n)], cond)
        do = sheet_ranges['B' + str(n)].value
        cond = check_cell_value(sheet_ranges['B' + str(n)], cond)
        pressao = sheet_ranges['C' + str(n)].value
        cond = check_cell_value(sheet_ranges['C' + str(n)], cond)
        material = sheet_ranges['D' + str(n)].value.strip()
        if not(material in list_mat):
            comment = Comment("Esse material não está no banco de dados. Escolha um material da lista suspensa da planilha padrão.", "Calculadora Pressão Externa")
            sheet_ranges['D' + str(n)].comment = comment
            amarelo = styles.fills.PatternFill(fill_type='solid', start_color='FFFF00', end_color='FFFF00')
            sheet_ranges['D' + str(n)].fill = amarelo
            cond = False

        t = sheet_ranges['E' + str(n)].value
        cond = check_cell_value(sheet_ranges['E' + str(n)], cond)
        l = sheet_ranges['F' + str(n)].value
        cond = check_cell_value(sheet_ranges['F' + str(n)], cond)
        try:
            if do/t > 1000: 
                comment = Comment("A razão Do/t deve ser menor ou igual a 1000.", "Calculadora Pressão Externa")
                sheet_ranges['B' + str(n)].comment = comment
                sheet_ranges['E' + str(n)].comment = comment
                amarelo = styles.fills.PatternFill(fill_type='solid', start_color='FFFF00', end_color='FFFF00')
                sheet_ranges['B' + str(n)].fill = amarelo
                sheet_ranges['E' + str(n)].fill = amarelo
                cond = False

        except:
            cond: False

        if cond: 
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

def check_cell_value(range, cond):

    if isinstance(range.value, int) or isinstance(range.value, float): 
        return True if cond else False

    else:
        # Se não é um número
        comment = Comment("Não é um dado numérico", "Calculadora Pressão Externa")
        range.comment = comment
        amarelo = styles.fills.PatternFill(fill_type='solid', start_color='FFFF00', end_color='FFFF00')
        range.fill = amarelo
        return False
        