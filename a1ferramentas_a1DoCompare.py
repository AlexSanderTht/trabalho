# -*- coding: utf-8 -*-
"""
Created on Thu Jan  9 08:27:18 2020

@author: marcelo.filho, Luiz.Rocha
"""

from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
import requests

def encontre(e,lista): #Essa função encontra em uma lista o parâmetro solicitado e retorna o item formatado para posterior comparação
    for x in range(len(lista)): #Realizando varredura na lista em busca do valor solicitado
        if e in lista[x]: #Caso o programa encontre na lista o valor
            return lista[x].split(":")[-1].replace('"',"")

def encontre_ex(e,lista): #Essa função encontra em uma lista o parâmetro solicitado e retorna o item formatado para posterior comparação
    for x in range(len(lista)): #Realizando varredura na lista em busca do valor solicitado
        if e in lista[x]: #Caso o programa encontre na lista o valor
            return lista[x+1].split(":")[-1].replace('"',"") #Quando encontra na lista o valor solicitado, o programa pega a linha de baixo com o VALOR solicitado

keys = ['revisao_fornecedor', 'num_fornecedor', 'subtitulo', 'titulo',
            'area', 'revisao_projeto', 'num_projeto', 'desenho',
            'nome_doc', 'revisao_atual']

def lista_val(nome_doc): #nome_doc é o cnome do documento no greendocs, com a mesma formatação
    r = requests.get("https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=" + nome_doc + "&TipoItem=30083", auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    resp_doc = r.text.split(",")
    
    idrev = resp_doc[4].split(":")[-1]
    
    if idrev == "null": #CASO A REVISÃO NÃO ESTEJA LIBERADA AINDA
        status = False
        
    else:
        idrevs = r.text.split(",")[3].split(":")[-1]
        r2 = requests.get("https://greendocs.a1.ind.br/api/v2/items?ID_Revisao="+idrevs, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
        resp_rev = r2.text.split(",")
            
    lista_comp = [encontre_ex('"Revisão do Fornecedor"',resp_rev), encontre_ex('"Número Fornecedor"',resp_rev)]
    return lista_comp
