# -*- coding: utf-8 -*-
"""
Created on Tue Jan 12 08:37:47 2021

@author: luiz.rocha
"""

#Arquivo contendo todas as querys



from pyodbc import connect
from django.http import HttpResponse

class Query:
    def __init__(self, con):
        self.__con = connect(con)
        self.__cursor = self.__con.cursor()
    
    def insert(self, query):
        self.__cursor.execute(query)
        key = self.__con.commit()
        self.__con.close()
        return key
        
    def select(self, query):
        self.__cursor.execute(query)
        key = self.__cursor.fetchall()
        self.__con.close()
        return key
    
#a1pro_db = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
#query = "SELECT * FROM dbo.tb_os_projeto"
#query="INSERT INTO [dbo].[tb_os_projeto] (dbo.tb_os_num, dbo.tb_os_desc, dbo.tb_os_cliente, dbo.tb_os_uni_fabril, dbo.tb_os_path,"\
#               " tb_os_caracter_tag, tb_os_cod_cliente)VALUES('2140','Valmet', '','','','','')"
#query="update INTO [dbo].[tb_os_projeto] set dbo.tb_os_num='2140', dbo.tb_os_desc='Valmet', dbo.tb_os_cliente='',
# dbo.tb_os_uni_fabril='', dbo.tb_os_path='', tb_os_caracter_tag='', tb_os_cod_cliente=''"
#a1pro_q = Query("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
#a1=a1pro_q.select(query)    