from .models import *
import pandas as pd
from time import sleep
import win32com.client
import pythoncom
import os
import shutil
from eletrica.tipicos import CadControl, copy_block

#############CONFIGURAÇÕES#########################

# --------CAD (APENAS TESTADO 2008) ---------------
ver_cad_2012 = 'AutoCAD.Application.18.2'
ver_cad_2008 = 'AutoCAD.Application.17.1'
ver_cad_2023 = 'AutoCAD.Application.24'

# -------------------------------------------------


# -----------VARIAVEIS GLOBAIS ------------
endereco_blocos = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS'  ##ENDEREÇO DE COMPONENTES DE DETALHES TÍPICOS  ###EXEMPLOS: tarja CANCELADO, linha MATERIAIS, LOGO, ...
endereco_chumbadores = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\CHUMBADORES'  ##ENDEREÇO PARA ARMAZENAR TEMPLATES DE CHUMBADORES EM "GERENCIAR TÍPICOS"
endereco_caderno = 'U:\\GERAR TIPICOS\\CADERNO'  ##ENDEREÇO PARA ARMEZENAR CADERNO DE TÍPICO QUE ESTÁ SENDO GERADO
endereco_relatorioPDMS = 'U:\\FWS\\teste\\teste.xlsx' ####ENDEREÇO PARA ARMEZENAR RELATORIO PDMS
# ------------------------------------------------

# PARTE DE TIPICOS
ver_cad_2024 = 'AutoCAD.Application.24.3'
ver_cad_2023 = 'AutoCAD.Application.24'
ver_cad_2022 = 'AutoCAD.Application.24.1'
ver_cad_2021 = 'AutoCAD.Application.24.0'
ver_cad_2020 = 'AutoCAD.Application.23.1'
ver_cad_2016 = 'AutoCAD.Application.20.1'
ver_cad_2012 = 'AutoCAD.Application.18.2'
ver_cad_2008 = 'AutoCAD.Application.17.1'

####################################################



def atualiza_endereco_relatorioPDMS(valor_recebido):
    global endereco_relatorioPDMS
    endereco_relatorioPDMS = valor_recebido
    pass

def atualiza_endereco_caderno(valor_recebido):
    global endereco_caderno
    endereco_caderno = valor_recebido
    pass


def buscar_nome_base(diretorio):
    arquivos = os.listdir(diretorio)
    for arquivo in arquivos:
        if arquivo.endswith('-F1.dwg'):
            nome_base=arquivo[:-7]
    return nome_base



def selecionar_e_deletar(acad_obj, pt1, pt2):
    try:
        comando_selecao = f"_ERASE\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"
        acad_obj.win32.ActiveDocument.SendCommand(comando_selecao)
        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False


def selecionar_e_copiar(acad_obj, pt1, pt2):
    try:
        #doc = win.ActiveDocument
        comando_selecao = f"_copybase\n{25},{269.5}\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"
        acad_obj.win32.ActiveDocument.SendCommand(comando_selecao)
        sleep(0.5)
        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False


def passar_titulo_indice(acad_obj):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'DESCRICAO':
                    attrib.TextString='ÍNDICE'
                if attrib.TagString == 'REVISAO':
                    attrib.TextString='0'
                if attrib.TagString == 'TIPICO':
                    attrib.TextString='-'
                if attrib.TagString == 'QUANT':
                    attrib.TextString='-'


def passar_dados_indice(acad_obj,tipico):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Componente_Indice':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'NUM_FOLHA' and attrib.TextString=='FOLHA':
                    attrib.TextString=tipico['FOLHA']
                    sleep(0.5)
                if attrib.TagString == 'TIPICO' and attrib.TextString=='TIPICO':
                    attrib.TextString=tipico['TIPICO']
                    sleep(0.5)
                if attrib.TagString == 'REVISAO' and attrib.TextString=='REVISAO':
                    attrib.TextString=tipico['REVISAO']
                    sleep(0.5)
                if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
                    attrib.TextString=tipico['DESCRICAO']
                    sleep(0.5)


def extrair_dados(acad_obj):
    indice_tipico = {}
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'FOLHA':
                    folha_corrigida = int(attrib.TextString) + 1
                    attrib.TextString = folha_corrigida
                    indice_tipico['FOLHA'] = folha_corrigida
                    sleep(0.5)
                if attrib.TagString == 'TIPICO':
                    indice_tipico['TIPICO'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'DESCRICAO':
                    indice_tipico['DESCRICAO'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'REVISAO':
                    indice_tipico['REVISAO'] = attrib.TextString
                    sleep(0.5)
    return indice_tipico


def gerar_tipico(caminho_arquivo, series, win, modelspace):
    if win is not None and modelspace is not None:
        try:
            correspondencia_encontrada = False
            file_path = caminho_arquivo
            open_modelspace(win, file_path)
            for nome_tipico, quantidade_tipico in series.items():
                if find_and_set_attribute(win, 'Formato', 'TIPICO', nome_tipico, quantidade_tipico):
                    correspondencia_encontrada = True
            if not correspondencia_encontrada:
                sleep(1)
                copy_and_paste_block(win, modelspace, 47, 57)
                zera_qte_tipico(win)
            save_current_document(win)
            close_autocad_document(win)
        except Exception as e:
            print(f"Erro ao gerar típico: {e}")
        finally:
            print('opaa')
    else:
        print("Falha ao inicializar o AutoCAD 2008.")


def find_and_set_attribute(win, block_name, attribute_name, nome_tipico, quantidade_tipico):
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == block_name:
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'TIPICO' and attrib.TextString == nome_tipico:
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'QUANT' and attrib.TextString != quantidade_tipico:
                            attrib.TextString = quantidade_tipico
                            for attrib in obj.GetAttributes():
                                if attrib.TagString == 'REVISAO':
                                    revisao = attrib.TextString
                                    revisao = int(revisao)
                                    revisao += 1
                                    attrib.TextString = str(revisao)
                    return True


def zera_qte_tipico(win):
    sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
                for attrib in obj.GetAttributes():
                    #pdb.set_trace()
                    if attrib.TagString == 'QUANT':
                        attrib.TextString='0'



def copy_and_paste_block(win, modelspace, x, y):
    # Abra o arquivo DWG que contém o bloco a ser copiado
    file_path_bloco = endereco_blocos + '/' + 'CANCELADO.dwg'
    # file_path_bloco = 'U:/cad test/CANCELADO.dwg'
    bloco = open_modelspace(win, file_path_bloco)
    sleep(0.3)
    if bloco.Count == 0:
        print("O espaço de modelo está vazio. Não há objetos para selecionar.")
    sleep(0.3)
    doc = win.ActiveDocument
    doc.SendCommand('_ai_selall\n')
    sleep(0.3)
    command = f'_copybase\n{30},{0}\n'
    doc.SendCommand(command)
    sleep(0.3)
    doc.SendCommand(f'{30},{0}\n')
    doc.Close()
    doc = win.ActiveDocument
    x = 37
    y = 57
    command = f'_pasteclip\n{47},{57}\n'
    doc.SendCommand(command)
    doc.Save()


def copy_block2(acad_obj, file_bloco, x, y):
    file_path_bloco = endereco_blocos + '\\' + file_bloco + '.dwg'

    doc = acad_obj.modelspace(file_path_bloco)
    #act_doc=acad_obj.win32
    #sleep(0.3)
    #doc = win.ActiveDocument
    acad_obj.win32.ActiveDocument.SendCommand('_ai_selall\n')
    sleep(0.5)
    command = f'_copybase\n{x},{y}\n'
    acad_obj.win32.ActiveDocument.SendCommand(command)
    sleep(0.5)
    acad_obj.win32.ActiveDocument.SendCommand(f'{x},{y}\n')
    acad_obj.close()



def paste_block(acad_obj, x, y):
    #doc = modelspace
    command = f'_pasteclip\n{x},{y}\n'
    acad_obj.win32.ActiveDocument.SendCommand(command)
    sleep(0.5)


def carrega_tabela():
    df = pd.read_excel(endereco_relatorioPDMS)
    return df


def extrair_dados_materiais(model_space):
    lista = []
    #model_space = win
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'MAT_A1' or obj.Name == 'Componente' or obj.Name == 'LINHA_NW'):
            conj = {}
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'ITEM':
                    conj['ITEM'] = int(attrib.TextString)
                    sleep(0.5)
                if attrib.TagString == 'CODA1':
                    conj['CODA1'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'DESCRICAO':
                    conj['DESCRICAO'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'QUANT':
                    conj['QUANT'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'UNID':
                    conj['UNID'] = attrib.TextString
                    sleep(0.5)
            lista.append(conj)
    return lista


def deleta_blocos(model_space, bloco):
    #model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference" and obj.Name == bloco:
            obj.Delete()
            sleep(0.5)





def trata_materiais_tipicos(acad_obj, modelspace):
    materiais=extrair_dados_materiais(modelspace)
    deleta_blocos(modelspace, 'LINHA_NW')
    sleep(3)
    #deleta_blocos(modelspace, 'MAT_A1')
    #sleep(0.2)
    #deleta_blocos(modelspace, 'Componente')
    #sleep(0.2)
    copy_block2(acad_obj, 'LINHA TÍPICO',180, -0.0004)
    y=14
    for material in materiais:
        paste_block(acad_obj, 205, y)
        sleep(0.3)
        passar_dados_materiais(acad_obj, material)
        y = y+3.5


def passar_dados_materiais(acad_obj, material):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'MAT_A1':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'ITEM' and attrib.TextString=='ITEM':
                    attrib.TextString=material['ITEM']
                    sleep(0.5)
                if attrib.TagString == 'CODA1' and attrib.TextString=='CODA1':
                    attrib.TextString=material['CODA1']
                    sleep(0.5)
                if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
                    attrib.TextString=material['DESCRICAO']
                    sleep(0.5)
                if attrib.TagString == 'QUANT' and attrib.TextString=='QUANT':
                    attrib.TextString=material['QUANT']
                    sleep(0.5)
                if attrib.TagString == 'UNID' and attrib.TextString=='UNID':
                    attrib.TextString=material['UNID']
                    sleep(0.5)
    pass





def passar_dados_chumbador(model_space, quantidade):
    #sleep(0.2)
    #model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'QUANT':
                    attrib.TextString = quantidade




def extrair_dados_titulo(acad_obj):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    conj = {}
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):

            for attrib in obj.GetAttributes():
                if attrib.TagString == 'PROJETO':
                    conj['PROJETO'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'CLIENTE':
                    conj['CLIENTE'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'TÍPICO':
                    conj['TÍPICO'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'NÚMERO_CLIENTE':
                    conj['NÚMERO_CLIENTE'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'DATA':
                    conj['DATA'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'FOLHA':
                    conj['FOLHA'] = attrib.TextString
                    sleep(0.5)
                if attrib.TagString == 'NUMDOC':
                    conj['NUMDOC'] = attrib.TextString
                    sleep(0.5)
    return conj


def passar_dados_titulo(acad_obj, conj, folha):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'PROJETO':
                    attrib.TextString = conj['PROJETO']
                if attrib.TagString == 'CLIENTE':
                    attrib.TextString = conj['CLIENTE']
                if attrib.TagString == 'TÍPICO':
                    attrib.TextString = conj['TÍPICO']
                if attrib.TagString == 'NÚMERO_CLIENTE':
                    attrib.TextString = conj['NÚMERO_CLIENTE']
                if attrib.TagString == 'DATA':
                    attrib.TextString = conj['DATA']
                if attrib.TagString == 'FOLHA':
                    attrib.TextString = folha
                if attrib.TagString == 'REVISAO':
                    attrib.TextString = 0
                if attrib.TagString == 'NUMDOC':
                    attrib.TextString = conj['NUMDOC']


def passar_dados_pagina2(acad_obj):
    model_space = acad_obj.win32.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'FOLHA':
                    attrib.TextString = 2



def consultar_tabela(tipico_suporte):
    try:
        #queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4]).first()
        queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4], tb_gt_tem_tipico__endswith=tipico_suporte[-2:]).first()
        tipico_chumbador = queryset.tb_gt_tem_chumbs
        quantidade_chumbador = queryset.tb_gt_tem_quant_chumbs
        endereco_chumbadores = queryset.tb_gt_tem_file
        return {
            'tipico_chumbador': tipico_chumbador,
            'quantidade_chumbador': quantidade_chumbador
        }
    except (AttributeError, Exception) as e:
        print("Erro ao consultar a tabela:", e)
        return None


#########################################################################################################################



def add_tipicos():
    nome_base = buscar_nome_base(endereco_caderno)
    df = carrega_tabela()
    df_filtrado = df[df.iloc[:, 5] != '-']
    for indice, linha in df_filtrado.iterrows():
        resultado_consulta = consultar_tabela(linha['TÍPICO'])
        tipico_chumbador = resultado_consulta['tipico_chumbador']
        quantidade_chumbador = resultado_consulta['quantidade_chumbador']
        df_filtrado.loc[indice, 'Tipico chumbadores'] = tipico_chumbador
        df_filtrado.loc[indice, 'Multiplicação'] = int(linha['QTD TOTAL']) * int(quantidade_chumbador)
    soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()

###########################################################################################################################

    indice_lista = []
    acad_obj = CadControl()
    diretorio = endereco_caderno
    arquivos = os.listdir(diretorio)
    for arquivo in arquivos:
        if arquivo.endswith('.dwg' or '.DWG') and arquivo[-6] != "F1.dwg":
            caminho_arquivo = os.path.join(diretorio, arquivo)
            modelspace = acad_obj.modelspace(caminho_arquivo)
            #trata_materiais_tipicos(acad_obj, modelspace)
            modelspace=acad_obj.win32.ActiveDocument.ModelSpace
            dados = extrair_dados(acad_obj)
            indice_lista.append(dados)
            dados_titulo = extrair_dados_titulo(acad_obj)
            pt1 = (48.0748, 288.2386)
            pt2 = (28.8006, 273.3604)
            selecionar_e_copiar(acad_obj, pt1, pt2)
            acad_obj.save(caminho_arquivo)
            acad_obj.close()

    ###########################################################################################################################

    for grupo, valor in soma_por_grupo.items():
        ultimo_dicionario = indice_lista[-1]
        folha = ultimo_dicionario['FOLHA']
        folha = int(folha)
        caminho_arquivo = endereco_chumbadores + '\\' + grupo
        modelspace=acad_obj.modelspace(caminho_arquivo)
        passar_dados_chumbador(modelspace, valor)
        passar_dados_titulo(acad_obj, dados_titulo, folha)
        paste_block(acad_obj, 25, 269.5)
        dados2 = extrair_dados(acad_obj)
        indice_lista.append(dados2)
        nome_folha=folha+1
        endereco_chumbador = endereco_caderno + '\\' + nome_base + '-F' + str(nome_folha) + '.dwg'
        acad_obj.save(endereco_chumbador)
        acad_obj.close()

    #####################################################################################################################

    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: x['FOLHA'])
    tamanho_indice_lista = len(indice_lista)
    arquivos=os.listdir(endereco_caderno)
    file_path = 'U:/cad test/detalhes a1pro/4011-0001-0001-F2'
    for arquivo in arquivos:
        if arquivo.endswith('-F3.dwg'):
            file_path = os.path.join(diretorio, arquivo)
    try:
        modelspace = acad_obj.modelspace(file_path)
        pt1 = (196.2439, 255.8258)
        pt2 = (29.9612, 11.904)
        selecionar_e_deletar(acad_obj, pt1, pt2)
        sleep(0.5)
        selecionar_e_deletar(acad_obj, pt1, pt2)
        sleep(0.5)
        copy_block2(acad_obj, 'LINHA ÍNDICE_BLOCO - CABEÇALHO', 0, 0)
        paste_block(acad_obj, 25, 262)
        copy_block2(acad_obj, 'LINHA ÍNDICE_BLOCO', 0, 3.5)
        y = 255
        for tipico in indice_lista:
            paste_block(acad_obj, 25, y)
            passar_dados_indice(acad_obj, tipico)
            y = y - 3.5
        passar_titulo_indice(acad_obj)
        endereco_indice = endereco_caderno + '\\' + nome_base + '-F2.dwg'
        dados_titulo = extrair_dados_titulo(acad_obj)
        pt1 = (48.0748, 288.2386)
        pt2 = (28.8006, 273.3604)
        selecionar_e_copiar(acad_obj, pt1, pt2)
        ultimo_dicionario = indice_lista[-1]
        folha = ultimo_dicionario['FOLHA']
        folha = int(folha) + 1
        passar_dados_pagina2(acad_obj)
        acad_obj.save(endereco_indice)
        acad_obj.close()
    except (AttributeError, Exception) as e:
        print("Erro ao consultar a tabela:", e)
        return None
    acad_obj.quit()
    deletar_arquivos_bak(endereco_caderno)



def deletar_arquivos_bak(pasta):
    arquivos = os.listdir(pasta)
    for arquivo in arquivos:
        if arquivo.endswith('.bak'):
            caminho_arquivo = os.path.join(pasta, arquivo)
            os.remove(caminho_arquivo)


def inserir_materiais(acad_obj ,y ,dict_material):
    #acad_obj=CadControl
    acad_obj.Documents.Open(copy_block('C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA TÍPICO.dwg', 'LINHA TÍPICO' + '.dwg'))
    #acad_obj.Documents.Open('C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA TÍPICO.dwg')
    passar_dados_materiais2(acad_obj, dict_material)
    acad_obj.ActiveDocument.SendCommand('_ai_selall\n')
    sleep(0.5)
    command = f'_copybase\n{180},{-0.0004}\n'
    acad_obj.ActiveDocument.SendCommand(command)
    sleep(0.5)
    acad_obj.ActiveDocument.Close()

    command = f'_pasteclip\n{205},{y}\n'
    acad_obj.ActiveDocument.SendCommand(command)
    sleep(0.5)
    y = y + 3.5
    return y

def passar_dados_materiais2(acad_obj, material):
    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'MAT_A1':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'ITEM':
                    attrib.TextString=material['ITEM']
                    sleep(0.5)
                if attrib.TagString == 'CODA1':
                    attrib.TextString=material['CODA1']
                    sleep(0.5)
                if attrib.TagString == 'DESCRICAO':
                    attrib.TextString=material['DESCRICAO']
                    sleep(0.5)
                if attrib.TagString == 'QUANT':
                    attrib.TextString=material['QUANT']
                    sleep(0.5)
                if attrib.TagString == 'UNID':
                    attrib.TextString=material['UNID']
                    sleep(0.5)


def armazenar_dados_indice(indice_lista, acad_obj):
    dados = extrair_dados(acad_obj)
    indice_lista.append(dados)
    dados_titulo = extrair_dados_titulo(acad_obj)
    return indice_lista, dados_titulo



def quantidade_chumbadores(acad_obj):
    nome_base = buscar_nome_base(endereco_caderno)
    df = carrega_tabela()
    df_filtrado = df[df.iloc[:, 5] != '-']
    for indice, linha in df_filtrado.iterrows():
        resultado_consulta = consultar_tabela(linha['TÍPICO'])
        tipico_chumbador = resultado_consulta['tipico_chumbador']
        quantidade_chumbador = resultado_consulta['quantidade_chumbador']
        df_filtrado.loc[indice, 'Tipico chumbadores'] = tipico_chumbador
        df_filtrado.loc[indice, 'Multiplicação'] = int(linha['QTD TOTAL']) * int(quantidade_chumbador)
    soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()


    modelspace = acad_obj.modelspace(caminho_arquivo)
    passar_dados_chumbador(modelspace, valor)


    ###########################################################################################################################

    for grupo, valor in soma_por_grupo.items():
        ultimo_dicionario = indice_lista[-1]
        folha = ultimo_dicionario['FOLHA']
        folha = int(folha)
        caminho_arquivo = endereco_chumbadores + '\\' + grupo


        passar_dados_titulo(acad_obj, dados_titulo, folha)
        paste_block(acad_obj, 25, 269.5)
        dados2 = extrair_dados(acad_obj)
        indice_lista.append(dados2)
        nome_folha=folha+1
        endereco_chumbador = endereco_caderno + '\\' + nome_base + '-F' + str(nome_folha) + '.dwg'
        acad_obj.save(endereco_chumbador)
        acad_obj.close()

    #####################################################################################################################


