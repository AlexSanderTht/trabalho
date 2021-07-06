from .models import (TbTurbinas, TbGeradorLog)  # Importa as tabelas para cadastro ou consulta


def cadastra_json(obj_json, tabela):
    """
    Recebe um objeto json da classe de energia e o cadastra no banco de dados.
    @input obj_json: dict
        Objeto json recebido pela
    @input tabela: str
    """
    if tabela == 'TbGeradorLog':
        qr_cad = TbGeradorLog.objects.update_or_create()
    elif tabela == 'TbTurbinas':
        qr_cad = TbTurbinas.objects.update_or_create()


def nomes_turbinas():
    return [turb.tb_turb_name for turb in TbTurbinas.objects.all()]
