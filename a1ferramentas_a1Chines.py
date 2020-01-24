# -*- coding: utf-8 -*-
"""
Created on Wed Jan 15 15:06:30 2020
is null
cabe = [lis_doc.cell(row=9,column=6).value,lis_doc.cell(row=9,column=9).value,lis_doc.cell(row=2,column=15).value,lis_doc.cell(row=5,column=17).value]#Obtem os dados do cabeçalho

        # Escrevendo cabeçalho
        temp_values.cell(row=2,column=4).value = cabe[0] # Cliente final
        temp_values.cell(row=3,column=4).value = cabe[1] # Nome do Projeto
        temp_values.cell(row=1,column=11).value = cabe[2] # Número da GR
        temp_values.cell(row=2,column=11).value = cabe[3] # Data
@author: marcelo.filho
"""

from os import getcwd
from tkinter.filedialog import askopenfilename
from tkinter import messagebox
from openpyxl import load_workbook
from pandas import DataFrame


def chines():
    global dir_doc, ld_gerada, ld
    
    dir_FILE = askopenfilename() #Pede ao usuário o arquivo desejado
    FILE = dir_FILE.split("/")[-1]
    if ".xls" in FILE: #Só prossegue se houver pelo menos o .xls como extensão do documento
        dir_doc = dir_FILE.replace("/"+FILE,"") #Encontra apenas o diretório do documento, para posterior uso
        book = load_workbook(dir_FILE) #abre a workbook que contém o arquivo das remessas do cliente
        temp = load_workbook(getcwd().replace("\\","/") + "/template_remessa.xlsx") #Carrega o template para gerar lista
        nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
        lis_doc = book[book.sheetnames[0]] #Encontra a primeira planilha
        temp_values = temp[temp.sheetnames[0]]
        df = DataFrame(temp_values.values)
        
        for i in range(lis_doc.max_row): #Esse for varre por linha a planilha selecionada
            if(i>21 and i<=lis_doc.max_row) and not(lis_doc.cell(row=i,column=3).value == None): #Pula as linhas do cabeçalho
                #Escrevendo no template as informações da linha, uma linha por vez
                lis_doc.cell(row=i,column=3).value = temp_values.cell(row=i-13,column=1).value #Número do Documento
                lis_doc.cell(row=i,column=10).value = temp_values.cell(row=i-13,column=2).value #Tag
                lis_doc.cell(row=i,column=8).value = temp_values.cell(row=i-13,column=4).value #Título 
                lis_doc.cell(row=i,column=4).value = temp_values.cell(row=i-13,column=8).value # Revisão
                lis_doc.cell(row=i,column=17).value = temp_values.cell(row=i-13,column=9).value # Finalidade
                #lis_doc.insert_rows(i+1,amount=1)
                next
<<<<<<< HEAD
<<<<<<< HEAD
        
        new = copy(temp)
        new._Workbook__worksheets = ["Remessa " + ]
        try: #Tenta salvar
            
            new.save(dir_doc+"/Lista_Doc_"+nome_arq+".xlsx")
=======

        try: #Tenta salvar
            book.save(dir_doc+"/Remessa_A1_"+nome_arq+".xlsx")
>>>>>>> Marcelo_Filho
=======

        try: #Tenta salvar
            book.save(dir_doc+"/Remessa_A1_"+nome_arq+".xlsx")
>>>>>>> Marcelo_Filho
            ld_gerada = True
        except: #Se não conseguir, dá uma sugestão ao usuário
            messagebox.showinfo("Aviso","Não foi possível salvar o documento na pasta selecionada, talvez você não tenha permissão, salve no disco U: e tente novamente!")
            ld_gerada = False
        if ld_gerada:
            messagebox.showinfo("Sucesso!","A lista de documentos foi gerada com Sucesso na pasta: " + dir_doc)
    else:
        messagebox.showinfo("Aviso","Você deve selecionar um arquivo do Excel (.xls ou .xlsx)!")