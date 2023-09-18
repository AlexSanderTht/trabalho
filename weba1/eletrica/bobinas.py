from .models import *
from .defines import *
from materials.models import TbMaterial

def register_or_update_fab_geral(datas_front):
    """
    Cria ou atualiza fabricante geral
    Parameters
    ----------
    datas_front: dados enviados do front

    Returns
    -------
    dicionario contendo a mensagem de retorno e se deu erro ou não
    """
    try:
        if datas_front['fab_selected']:
            ObjFabGeral = TbFabricantesGeral.objects.get(pk=datas_front['fab_selected'])
            ObjFabGeral.tb_fabg_nome = datas_front['nome']
            ObjFabGeral.tb_fabg_desc = datas_front['desc']
            action = 'atualizado'
        else:
            ObjFabGeral = TbFabricantesGeral(tb_fabg_nome=datas_front['nome'], tb_fabg_desc=datas_front['desc'])
            action = 'criado'
        ObjFabGeral.save()
        msg = f'Fabricante Geral {action}!!'
        error = False
    except:
        error = True
        msg = 'Houve um erro inesperado ao cadastrar, verifque os dados enviados!!'
    return {'msg': msg, 'error': error}


def register_or_update_tc_folga(ObjOs, ObjTpc, folga):
    """
    Amarra folga entre tipo de cabo e OS
    Parameters
    ----------
    ObjOs: Os que vai amarrar
    ObjTpc: Tipo de cabo que vai amarrar
    folga: Quantidade de folga

    Returns
    -------
    Mensagem de retorno
    """
    search_tc_folga = TbTipoCaboFolga.objects.filter(tb_tc_f_id_os=ObjOs, tb_tc_f_id_tc=ObjTpc)
    if search_tc_folga:
        ObjTpcFolga = search_tc_folga[first_element_queryset]
        ObjTpcFolga.tb_tc_f_folga = folga
    else:
        ObjTpcFolga = TbTipoCaboFolga(tb_tc_f_id_tc=ObjTpc, tb_tc_f_folga=folga, tb_tc_f_id_os=ObjOs)
    ObjTpcFolga.save()
    return f'Folga amarrada com tipo de cabo na OS: {ObjOs.tb_os_p_num}!!'


def register_or_update_bobinas(datas_bobinas):
    """
    Registra ou atualiza as bobinas
    Parameters
    ----------
    datas_bobinas: dados da bobina que veio do front

    Returns
    -------
    mensagem de retorno avisando se foi criada ou atualizada
    """
    ObjClassIsol = TbListClasseIsol.objects.get(pk=datas_bobinas['class_isol'])
    ObjIsol = TbIsol.objects.get(pk=datas_bobinas['isol'])
    ObjSecao = TbSecaoNominalCabos.objects.get(pk=datas_bobinas['secao'])
    ObjFabricante = TbFabricantesOs.objects.get(pk=datas_bobinas['fabricante'])
    caracter_secao = [key for key, val in dict_secao_cod_a1mat.items() if val == ObjSecao.tb_sec_nc_mm2][0]
    list_material_not_exists = TbMaterial.objects.filter(material_code__istartswith=datas_bobinas['cod_a1']+caracter_secao)
    if not list_material_not_exists:
        return {'error': True, 'msg_return': f'{datas_bobinas["cod_a1"]+caracter_secao} - Código não encontrados no banco de materiais'}

    if datas_bobinas['bobina_selected']:
        ObjBobina = TbBobinas.objects.get(pk=datas_bobinas['bobina_selected'])
        ObjBobina.tb_bobinas_id_class_isol = ObjClassIsol
        ObjBobina.tb_bobinas_id_isol = ObjIsol
        ObjBobina.tb_bobinas_id_sec = ObjSecao
        ObjBobina.tb_bobinas_id_fab_os = ObjFabricante
        ObjBobina.tb_bobinas_coda1 = datas_bobinas['cod_a1'] + caracter_secao
        ObjBobina.tb_bobinas_comprimento = datas_bobinas['comprimento']
        ObjBobina.tb_bobinas_tipo_formacao = datas_bobinas['tipo_formacao']
        ObjBobina.tb_bobinas_formacao = datas_bobinas['formacao']
        action = 'atualizada'
    else:
        search_if_bobina_exists = TbBobinas.objects.filter(tb_bobinas_id_class_isol=ObjClassIsol,
                                                           tb_bobinas_id_isol=ObjIsol, tb_bobinas_id_sec=ObjSecao,
                                                           tb_bobinas_id_fab_os=ObjFabricante,
                                                           tb_bobinas_formacao=datas_bobinas['formacao'])
        if search_if_bobina_exists:
            return {'error': True, 'msg_return': 'Bobina ja existente'}
        else:
            ObjBobina = TbBobinas(tb_bobinas_id_class_isol=ObjClassIsol, tb_bobinas_id_isol=ObjIsol, tb_bobinas_id_sec=ObjSecao,
                                  tb_bobinas_id_fab_os=ObjFabricante, tb_bobinas_coda1=datas_bobinas['cod_a1'] + caracter_secao,
                                  tb_bobinas_comprimento=datas_bobinas['comprimento'],
                                  tb_bobinas_tipo_formacao=datas_bobinas['tipo_formacao'], tb_bobinas_formacao=datas_bobinas['formacao'])
            action = 'criada'
    ObjBobina.save()
    return {'error': False, 'msg_return': f'Bobina {action} com sucesso!!'}