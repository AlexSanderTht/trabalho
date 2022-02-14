basic_tools = ['RoboDoc', 'A1RevExcel', 'A1RevPdf', 'A1Listas', 'A1MatList', 'A1Tip', 'ConvertDocs',
                       'A1FlexVao', 'A1FlexLira', 'A1FlexRigidez', 'A1FlexDil', 'A1FlexSup', 'A1FlexVaso',
                       'A1FlexVasoExt', 'A1FlexPend', 'A1FlexPesquisarSistemas',
                       'A1FlexMostrarModelo3D', 'A1FlexPesquisarLinhas', 'A1FlexPesquisarSuportes']

path_to_Y = r'\\peroba\pdms\workhist'


sql_to_filter_group_code = """
    SELECT * FROM tb_group AS gp WHERE gp.group_code = '%s'
"""

sql_to_filter_grup_code_sub = """
    SELECT * FROM tb_group_sub as gp_s where gp_s.sub_owner = '%s'
"""
sql_to_insert_into_tb_group = """
    INSERT INTO tb_group (catalog_id, group_code, group_name) 
    VALUES ('%d', '%s', '%s')
"""
sql_to_insert_into_tb_group = """
    INSERT INTO tb_group (catalog_id, group_code, group_name) 
    VALUES ('%d', '%s', '%s')
"""
sql_to_insert_into_tb_sub_group = """
    INSERT INTO tb_group_sub (sub_owner, group_id, sub_qty)
    VALUES ('%d', '%d', '%s')
    """
