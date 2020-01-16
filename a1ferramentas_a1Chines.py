# -*- coding: utf-8 -*-
"""
Created on Wed Jan 15 15:06:30 2020
is null
@author: marcelo.filho
"""

import xlrd# Permite carregar excel
from os import getcwd
from xlutils.copy import copy
from tkinter.filedialog import askopenfilename
from tkinter import messagebox
import xlwt

def chines():
    global dir_doc, ld_gerada, ld
    
    dir_FILE = askopenfilename() #Pede ao usuário o arquivo desejado
    FILE = dir_FILE.split("/")[-1]
    if ".xls" in FILE: #Só prossegue se houver pelo menos o .xls como extensão do documento
        dir_doc = dir_FILE.replace("/"+FILE,"") #Encontra apenas o diretório do documento, para posterior uso
        book = xlrd.open_workbook(dir_FILE) #abre a workbook que contém o arquivo
        temp = xlrd.open_workbook(getcwd().replace("\\","/") + "/template_remessa.xlsx") #Carrega o template para gerar lista
        nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
        lis_doc = book.sheet_by_index(0) #Encontra a primeira planilha
        temp_values = temp.sheet_by_index(0)
        
        cabe = [lis_doc.cell(rowx=8,colx=5).value,lis_doc.cell(rowx=8,colx=8).value,lis_doc.cell(rowx=1,colx=14).value,lis_doc.cell(rowx=4,colx=16).value]#Obtem os dados do cabeçalho

        # Escrevendo cabeçalho
        temp_values.cell(rowx=1,colx=3).value = cabe[0]
        temp_values.cell(rowx=2,colx=3).value = cabe[1]
        temp_values.cell(rowx=0,colx=10).value = cabe[2]
        temp_values.cell(rowx=1,colx=10).value = cabe[3]
    
        for i in range(lis_doc.nrows): #Esse for varre por linha a planilha selecionada
            if(i>20 and i<=lis_doc.nrows) and not(lis_doc.cell(rowx=i,colx=2).value == None): #Pula as linhas do cabeçalho
                #Escrevendo no template as informações da linha, uma linha por vez
                temp_values.cell(rowx=i-12,colx=0).value = lis_doc.cell(rowx=i,colx=3).value
                temp_values.cell(rowx=i-12,colx=1).value = lis_doc.cell(rowx=i,colx=4).value
                temp_values.cell(rowx=i-12,colx=2).value = lis_doc.cell(rowx=i,colx=8).value
                temp_values.cell(rowx=i-12,colx=3).value = lis_doc.cell(rowx=i,colx=10).value
                temp_values.cell(rowx=i-12,colx=4).value = lis_doc.cell(rowx=i,colx=12).value
                temp_values.cell(rowx=i-12,colx=5).value = lis_doc.cell(rowx=i,colx=16).value
                next
        
        new = copy(temp)
        new._Workbook__worksheets = ["Remessa " + ]
        try: #Tenta salvar
            
            new.save(dir_doc+"/Lista_Doc_"+nome_arq+".xlsx")
            ld_gerada = True
        except: #Se não conseguir, dá uma sugestão ao usuário
            messagebox.showinfo("Aviso","Não foi possível salvar o documento na pasta selecionada, talvez você não tenha permissão, salve no disco U: e tente novamente!")
            ld_gerada = False
        if ld_gerada:
            messagebox.showinfo("Sucesso!","A lista de documentos foi gerada com Sucesso na pasta: " + dir_doc)
    else:
        messagebox.showinfo("Aviso","Você deve selecionar um arquivo do Excel (.xls ou .xlsx)!")