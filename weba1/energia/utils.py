from .models import (TbTurbinas, TbGeradorLog)  # Importa as tabelas para cadastro ou consulta


def cadastra_json(obj_json, tabela):
    """
    Recebe um objeto json da classe de energia e o cadastra no banco de dados.
    @input obj_json: dict
        Objeto json recebido pela função, deve estar no formato, para TBTurbinas por exemplo:
            {'tb_turb_id': 5,
             'tb_turb_id_os': TbServiceOrder.object.id,
             'tb_turb_name' = '[2071] BB FComp'}
    @input tabela: str
    """
    dict_tb = {'TbGeradorLog': TbGeradorLog, 'TbTurbinas': TbTurbinas}
    obj, created = dict_tb[tabela].objects.update_or_create(defaults=obj_json)
    return obj


def nomes_turbinas():
    return [turb.tb_turb_name for turb in TbTurbinas.objects.all()]
