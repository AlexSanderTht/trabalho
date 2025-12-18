# Módulo python que contempla funções para renderização e extração de lista de materiais de dwg, arquivo .xlsx do revit etc.


def return_html_list_materials():
    """
    Função que retorna o template html do ambiente de extração de lista de materiais.
    Args:
        Não tem.
    Returns:
        template_name → Nome do template html. (String)
    """
    template_name = 'eletrica/list_materials.html'
    return template_name