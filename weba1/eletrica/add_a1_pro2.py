from .models import *
import pandas as pd
from time import sleep
import win32com.client
import pythoncom
import os
#import .tipicos
from .tipicos import CadControl, copy_block

#############CONFIGURAÇÕES#########################

# --------CAD (APENAS TESTADO 2008) ---------------
ver_cad_2012 = 'AutoCAD.Application.18.2'
ver_cad_2008 = 'AutoCAD.Application.17.1'
ver_cad_2023 = 'AutoCAD.Application.24'

# -------------------------------------------------


# -----------VARIAVEIS GLOBAIS ------------
endereco_blocos = 'U:\\GERAR TIPICOS\\GERENCIAR TIPICOS\\BLOCOS'  ##ENDEREÇO DE COMPONENTES DE DETALHES TÍPICOS  ###EXEMPLOS: tarja CANCELADO, linha MATERIAIS, LOGO, ...
endereco_chumbadores = 'U:\\GERAR TIPICOS\\GERENCIAR TIPICOS\\CHUMBADORES'  ##ENDEREÇO PARA ARMAZENAR TEMPLATES DE CHUMBADORES EM "GERENCIAR TÍPICOS"
endereco_caderno = 'U:\\GERAR TIPICOS\\CADERNO'  ##ENDEREÇO PARA ARMEZENAR CADERNO DE TÍPICO QUE ESTÁ SENDO GERADO
endereco_relatorioPDMS = 'U:\\FWS\\teste\\teste.xlsx' ####ENDEREÇO PARA ARMEZENAR RELATORIO PDMS
# ------------------------------------------------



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



def inicializa_cadcontrol():
    acad = CadControl().win32
    acad.Visible = True
    #excluded_list_of_numbers = list()
    # Abrindo o arquivo "file1.dwg"
    endereco='U:/cad test/detalhes a1pro/4011-0001-0001-F2.dwg'
    arquivo='4011-0001-0001-F2'
    doc1 = acad.Documents.Open(copy_block(endereco, f'{arquivo}.dwg'))

def initialize_autocad():
    try:
        win = win32com.client.Dispatch(ver_cad_2008, pythoncom.CoInitialize())
        sleep(1)
        win.Visible = True
        sleep(1)
        endereco = endereco_blocos + '/' + 'TEMPLATE TÍPICO.dwg'
        modelspace = open_modelspace(win, endereco)
        sleep(3)
        return win, modelspace
    except Exception as e:
        print(f"Erro ao inicializar o AutoCAD: {e}")
        return None, None


def open_modelspace(win, file_path):
    try:
        doc = win.Documents.Open(file_path)
        return doc.ModelSpace
    except Exception as e:
        print(f"Erro ao abrir o arquivo DWG: {e}")
        return None


def close_autocad(win):
    win.ActiveDocument.Close()
    sleep(2)
    win.Quit()


def close_autocad_document(win):
    win.ActiveDocument.Close()
    sleep(2)


def save_current_document(win):
    win.ActiveDocument.Save()


def selecionar_e_deletar(win, pt1, pt2):
    try:
        doc = win.ActiveDocument
        comando_selecao = f"_ERASE\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"
        doc.SendCommand(comando_selecao)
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


def passar_titulo_indice(win):
    model_space = win.ActiveDocument.ModelSpace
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


def passar_dados_indice(win,tipico):
    sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Componente_Indice':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'NUM_FOLHA' and attrib.TextString=='FOLHA':
                    attrib.TextString=tipico['FOLHA']
                if attrib.TagString == 'TIPICO' and attrib.TextString=='TIPICO':
                    attrib.TextString=tipico['TIPICO']
                if attrib.TagString == 'REVISAO' and attrib.TextString=='REVISAO':
                    attrib.TextString=tipico['REVISAO']
                if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
                    attrib.TextString=tipico['DESCRICAO']


def extrair_dados(model_space):
    indice_tipico = {}
    #model_space = win.ActiveDocument.ModelSpace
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
        passar_dados_materiais(modelspace, material)
        y = y+3.5


def passar_dados_materiais(model_space, material):
    #model_space = win.ActiveDocument.ModelSpace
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





def passar_dados_chumbador(model_space, quantidade):
    #sleep(0.2)
    #model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'QUANT':
                    attrib.TextString = quantidade




def extrair_dados_titulo(model_space):
    #model_space = win.ActiveDocument.ModelSpace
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


def passar_dados_titulo(model_space, conj, folha):
    #model_space = win.ActiveDocument.ModelSpace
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


def passar_dados_pagina2(win):
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'FOLHA':
                    attrib.TextString = 2



def consultar_tabela(tipico_suporte):
    queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4]).first()
    tipico_chumbador = queryset.tb_gt_tem_chumbs
    quantidade_chumbador = queryset.tb_gt_tem_quant_chumbs
    endereco_chumbadores = queryset.tb_gt_tem_file
    return {
        'tipico_chumbador': tipico_chumbador,
        'quantidade_chumbador': quantidade_chumbador
    }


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
            #open_modelspace(win, caminho_arquivo)

            modelspace = acad_obj.modelspace(caminho_arquivo)
            trata_materiais_tipicos(acad_obj, modelspace)
            dados = extrair_dados(modelspace)
            indice_lista.append(dados)
            dados_titulo = extrair_dados_titulo(modelspace)
            pt1 = (48.0748, 288.2386)
            pt2 = (28.8006, 273.3604)
            #selecionar_e_copiar(acad_obj, pt1, pt2)
            acad_obj.save(caminho_arquivo)
            acad_obj.close()
            #doc1 = win.ActiveDocument
            #doc1.Save()
            #doc1.Close()


    ###########################################################################################################################
    for grupo, valor in soma_por_grupo.items():
        ultimo_dicionario = indice_lista[-1]
        folha = ultimo_dicionario['FOLHA']
        folha = int(folha)
        caminho_arquivo = endereco_chumbadores + '\\' + grupo
        doc1=acad_obj.modelspace(caminho_arquivo)
        #win=acad_obj.win32
        passar_dados_chumbador(doc1, valor)

        passar_dados_titulo(doc1, dados_titulo, folha)
        paste_block(win, 25, 269.5)
        dados2 = extrair_dados(win)
        indice_lista.append(dados2)
        nome_folha=folha+1
        endereco_chumbador = endereco_caderno + '\\' + nome_base + '-F' + str(nome_folha) + '.dwg'
        doc1 = win.ActiveDocument
        doc1.SaveAs(endereco_chumbador)
        doc1.Close()



    #####################################################################################################################

    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: x['FOLHA'])
    tamanho_indice_lista = len(indice_lista)
    arquivos=os.listdir(endereco_caderno)
    file_path = 'U:/cad test/detalhes a1pro/4011-0001-0001-F2'
    for arquivo in arquivos:
        if arquivo.endswith('-F3.dwg'):
            file_path = os.path.join(diretorio, arquivo)

    open_modelspace(win, file_path)

    pt1 = (196.2439, 255.8258)
    pt2 = (29.9612, 11.904)

    selecionar_e_deletar(win, pt1, pt2)

    copy_block2(win, 'LINHA ÍNDICE_BLOCO - CABEÇALHO', 0, 0)
    paste_block(win, 25, 262)

    copy_block2(win, 'LINHA ÍNDICE_BLOCO', 0, 3.5)
    y = 255
    for tipico in indice_lista:
        paste_block(win, 25, y)
        passar_dados_indice(win, tipico)
        y = y - 3.5
    passar_titulo_indice(win)
    endereco_indice = endereco_caderno + '\\' + nome_base + '-F2.dwg'

    dados_titulo = extrair_dados_titulo(win)
    pt1 = (48.0748, 288.2386)
    pt2 = (28.8006, 273.3604)
    selecionar_e_copiar(win, pt1, pt2)
    ultimo_dicionario = indice_lista[-1]
    folha = ultimo_dicionario['FOLHA']
    folha = int(folha) + 1
    passar_dados_pagina2(win)
    doc1 = win.ActiveDocument
    doc1.SaveAs(endereco_indice)

    doc1.Close()

    deletar_arquivos_bak(endereco_caderno)



def deletar_arquivos_bak(pasta):
    arquivos = os.listdir(pasta)
    for arquivo in arquivos:
        if arquivo.endswith('.bak'):
            caminho_arquivo = os.path.join(pasta, arquivo)
            os.remove(caminho_arquivo)