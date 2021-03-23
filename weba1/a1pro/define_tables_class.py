from a1hub.query import Query



class tb_area(Query):
    
    def __init__(self,data, owner_data = {}):
        #owner_data = {'tb_area_id_os_p':1, }
        self.table = 'tb_area'
        self.primary_key = 'tb_area_id'
        self.unique_key = ['tb_area_id_os_p', 'tb_area_nome']
        self.data = {'tb_area_desc':data.get('area-desc'), 
                     'tb_area_nome':data.get('area-nome')}
        self.data.update(owner_data)
        self.table_son = {'tb_sub_area':'tb_sub_area_id_area'}
        
