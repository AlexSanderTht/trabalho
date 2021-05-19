from pyodbc import connect, IntegrityError
import pandas as pd
from weba1.settings import host_hub, password_hub, user_hub
from weba1.settings import host_intra, password_intra, user_intra

class Query:
    def __init__(self):

        self.conn =  "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_hub+";DATABASE=db_materials;USER="+user_hub+";PASSWORD="+password_hub+""
        self.conn_intra = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+""

    def execute(self, query, intra=None):
        """
        Executa a query fornecida.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)

        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        con.commit()  #
        con.close()

    def select_one(self, query, intra=None):
        """
        Retorna uma linha do dado encontrado.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)

        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        data = cursor.fetchone()  #
        con.close()
        return data

    def select_all(self, query, intra=None):
        """
        Retorna todas as linhas do dado encontrado.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)

        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)

        data = cursor.fetchall()  #
        con.close()
        return data


query = """
select lp.tb_lp_type,[tb_pm_id_lp],[tb_pm_id_os],[tb_pm_area],[tb_pm_fluid],[tb_pm_sequential],[tb_pm_type],
[tb_pp_id],[tb_pp_id_pm],[tb_pp_ref], [tb_pp_status], [tb_pp_diameter],[tb_pp_spec] ,[tb_pp_suffix], [tb_ppt_id_cg] ,  [tb_ppt_altern_name]
, [tb_ppt_time_update], [tb_st_work_status]
,[tb_gd_doc_num] ,[tb_gd_status], [tb_gd_time]
from tb_pipe_main as pm
inner join tb_pipe_part as pp on pp.tb_pp_id_pm = pm.tb_pm_id
left join tb_list_pipe as lp on lp.tb_lp_id = pm.tb_pm_id_lp
inner join tb_pipe_part_time as ppt ON ppt.tb_ppt_id_pp = pp.tb_pp_id
inner join tb_status as st on st.tb_st_id = ppt.tb_ppt_id_st
inner join tb_greendocs as gd on gd.tb_gd_id_pp = pp.tb_pp_id
"""

q = Query()
i = q.select_all(query)
data = [tuple(elem) for elem in i]
df = pd.DataFrame(data, columns =['tb_lp_type','tb_pm_id_lp', 'tb_pm_id_os', 'tb_pm_area', 'tb_pm_fluid', 'tb_pm_sequential',
'tb_pm_type',' tb_pp_id', 'tb_pp_id_pm', 'tb_pp_ref','tb_pp_status', 'tb_pp_diameter', 'tb_pp_spec', 'tb_pp_suffix',  'tb_ppt_id_cg' ,
'tb_ppt_altern_name', 'tb_ppt_time_update', 'tb_st_work_status', 'tb_gd_doc_num', 'tb_gd_status','tb_gd_time' ])
pessoas = dict()
df['nome_pessoa'] = [0 for x in range(len(df))]
for a in df.itertuples():
    if a.tb_ppt_id_cg in pessoas:
        pass
        df.loc[a.Index, 'nome_pessoa'] = pessoas[a.tb_ppt_id_cg]
        #a.tb_ppt_id_cg = pessoas[a.tb_ppt_id_cg]
    else:
        query = f"SELECT tb_cg_nome FROM tb_cadastro_geral where tb_cg_id = {a.tb_ppt_id_cg}"
        q = Query()
        result = q.select_one(query, intra=True)[0]
        pessoas[a.tb_ppt_id_cg] = result
        df.loc[a.Index, 'nome_pessoa'] = pessoas[a.tb_ppt_id_cg]


query = "select min([tb_pst_time_update]) from [dbo].[tb_pipe_son_time]  "
date_inicial = q.select_one(query)
query = "SELECT count(*) FROM [db_a1hub2].[dbo].[tb_greendocs] where tb_gd_time <=  '20210316' and [tb_gd_id_os] = 2121"


