from requests import get, put, post
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs
from datetime import datetime
import pandas as pd
from pyodbc import connect

from ..tables import Table
from .class_tub import Pipe

class Greendocs:
    def __init__(self, os_num):
        self.os_num = os_num
        self.os_id = Table.TbOsIntranet({'tb_os_num_os':os_num}).id
        if self.os_id == None:
            raise Exception(f'A os {self.os_num} não foi encontrada no banco de dados da intranet')
        self.ambiente = 'greendocs.a1.ind.br'
        self.projeto = 30020
        self.tipo_item = 30024
        self.data_columns = ('Numero_do_cliente', 'Numero_da_OS', 'NumeroRevisao', 'Nome_Documento', 'TAG' , 'GR_Referenciada', 
                             'Aprovacao', 'NomeAtividade', 'Entrega_realizada')
    
    def get_pipe_part_id(self, tag_str):
        try:
            pipe = Pipe(tag_str, self.os_id)
            pipe_part_id = pipe.select_id_pipe()[1]
        except:
            pipe_part_id = 'NULL'
        return pipe_part_id    
    
    def get_documents(self):
        campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{self.os_num}"'  # Campos dos isométricos por os
        url = (f'https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}' '&camposPesquisa={'+campos+'}'
               '&retornaMetadados=1')
        request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.ok:
            response_doc = request1.json()
            if response_doc:
                df_docs = pd.DataFrame(response_doc, columns=self.data_columns)
                dict_rename = Table.TbGreenDocs.create_dict(values=self.data_columns)
                dict_rename = {value:key for key, value in dict_rename.items()}
                df_docs.rename(columns=dict_rename, inplace=True)
                df_docs['tb_gd_id_pp'] = [self.get_pipe_part_id(x) for x in df_docs['tb_gd_tag']]
                df_docs['tb_gd_id_os'] = [self.os_id for _ in range(len(df_docs))]
                df_docs['tb_gd_time'] = [datetime.strptime(x, '%d/%m/%Y').strftime('%Y%m%d') if x else '' for x in df_docs['tb_gd_time']]    
                df_docs.fillna('NULL', inplace=True)
                return df_docs
        return pd.DataFrame({})
    
    def import_data(self):
        """
        Cadastra os documentos no banco de dados

        Returns
        -------
        status : str
            Status da operação.

        """
        df_docs = self.get_documents()
        if df_docs.empty:
            status = f'nenhum documento encontrado na os {self.os_num}'
        else:
            for index, row in df_docs.iterrows():
                dict_row = row.to_dict()
                Table.TbGreenDocs(dict_row).create_insert()
            status = f'{len(df_docs)} documentos cadastrados na os {self.os_num}'    
        return status

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbGreenDocs({}).create_select()
        return data
