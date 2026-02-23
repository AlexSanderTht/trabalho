from time import sleep
from .models import *
# from pyautogui import *
import os
import re
from .defines import *
from os import path as ospath, listdir, mkdir, makedirs
BASE_DIR = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
from tempfile import NamedTemporaryFile


from django.db.models import Q
from celery import shared_task
#from .add_a1_pro2 import *
# ****** IMPORTS PROCESSAMENTO DWG
#from .tipicos import CadControl
import win32com.client
import pythoncom
# **********************************************************************************************************************
# Funções atómicas de uso recorrente.

def search_type_equip_eletric(tag_equip, os_str):
    """
    Encontra o tipo de equipamento elétrico (origem ou destino)
    tipos: MO, PN, CA, TR, BR ou PNA.
    Args:
        tag_equip → String do tag do equipamento. (String)
        os_str → String do código da ordem de serviço. (String)
    Returns:
        Retorna uma string que representa o tipo do equipamento elétrico. (String)
    """
    return TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=search_id_area_os(os_str)).tb_eq_ele_tipo


def filter_type_equip_eletric(os_id, list_equip, filter_equip):
    """
    Função que filtra uma lista de destinos em termos de que tipo.
    Args:
        os_id → Inteiro primary-key da ordem de serviço. (Inteiro)
        list_equip → Lista com as tags dos equipamentos. (Lista)
        filter_equip → Lista com os tipos de equipamentos a serem filtrados. (Lista)
    Returns:
        Retorna uma lista com as tags dos equipamentos filtrados. (Lista)
    """
    return [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id,
                                                                             tb_eq_ele_tag__in=list_equip,
                                                                             tb_eq_ele_tipo__in=filter_equip)]


def search_id_area_os(os_str, str_area=''):
    """
    Função que encontra o id da ordem de serviço e/ou da área.
    Args:
        os_str → String do código da ordem de serviço. (String)
        str_area → String do nome da área. (String)
    Returns:
        Retorna um inteiro que representa o id da ordem de serviço e/ou da área. (Inteiro)
    """
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os_str).tb_os_p_id
    if str_area:
        return os_id, TbArea.objects.filter(tb_area_nome=str_area, tb_area_id_os_p=os_id).first().tb_area_id
    else:
        return os_id


def search_obj_id_area_obj_os(os_str, str_area=''):
    """
    Função que encontra os objetos da ordem de serviço e/ou da área.
    Args:
        os_str → String do código da ordem de serviço. (String)
        str_area → String do nome da área. (String)
    Returns:
        Retorna os objetos da ordem de serviço e/ou da área. (Objeto)
    """
    obj_projeto = TbOsProjeto.objects.get(tb_os_p_num=os_str)
    if str_area:
        return obj_projeto, TbArea.objects.get(tb_area_nome=str_area, tb_area_id_os_p=obj_projeto)
    else:
        return obj_projeto


def search_major_review(tag_equip, os_id, area_id):
    """
    Função que encontra a maior revisão dado um equipamento elétrico.
    Args:
        tag_equip → String do tag do equipamento. (String)
        os_id → Inteiro primary-key da ordem de serviço. (Inteiro)
        area_id → Inteiro primary-key da área. (Inteiro)
    Returns:
        Retorna um inteiro que representa a maior revisão.
    """
    return TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_id,
                                          tb_rev_lc_id_area=area_id,
                                          # tb_rev_lc_destino=tag_equip
                                          ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()


def search_ligacao_os(list_tuple_equip_id):
    """
    Função que verifica se uma lista de tuplas contém ligações.
    Args:
        list_tuple_equip_id → Lista com elementos do tipo tupla, onde cada tupla é composta pelo id do equipamento
        e tag do equipamento. (Lista)
    Returns:
        list_equip_connected → Lista com elementos do tipo String apenas das tags. (String)
    """
    list_equip_connected = []
    for equip_id, equip_tag in list_tuple_equip_id:
        if TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=equip_id):
            if equip_tag not in list_equip_connected:
                list_equip_connected.append(equip_tag)
    return list_equip_connected


def search_ligacao_with_id_equip(id_equip, os_id, tipo_alimentacao=None):
    """
    Função que retorna as ligações de um id de equipamento.
    Args:
        id_equip ⇾ Int do id do equipamento de tb_equip_eletric. (Inteiro)
        os_id ⇾ Int do id da ordem de serviço. (Inteiro)
        tipo_alimentacao ⇾ Tipo de alimentação. Alimentação de carga, acessório, etc. (String)
    Returns:
        id_orig_lig, id_dest_lig ⇾ Id's da ligação. (Inteiro)
    """
    if tipo_alimentacao is None:
        tipo_alimentacao = [tipo_cabo_ali_ftag]

    id_orig_lig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_equip,
                                           tb_lig_id_fos__tb_fos_id_os=os_id,
                                           tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo__in=tipo_alimentacao)

    #id_dest_lig = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_equip,
    #                                       tb_lig_id_fos__tb_fos_id_os=os_id,
    #                                       tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_alimentacao)
    return id_orig_lig #, id_dest_lig


def search_tags_equip_in_area(os_str, area_str):
    """
    Função que encontra as tags de equipamentos de uma área.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
    Returns:
        list_equip_sub_area ⇾ Lista com as tags da área.
    Obs:
        ⇾ Manteve-se a tabela de subarea, porém, o conceito deixou de ser usado na prática.
    """
    os_id, area_id = search_id_area_os(os_str, area_str)
    list_obj_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=area_id)
    return [cel.tb_eq_sub_area_tag for cel in TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__in=list_obj_sub_area)]


def search_id_equip(list_equip, os_str):
    """
    Função que constrói um dicionário de tags dos equipamentos versus os id's dos mesmos.
    Args:
        list_equip ⇾ Lista com as tags de interesse. (Lista)
        os_str ⇾ Código da ordem de serviço. (String)
    Returns:
        {tag equipamento: id equipamento, ... }
    """
    return {cel.tb_eq_ele_tag: cel.pk for cel in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=list_equip, tb_eq_ele_id_os_p=search_id_area_os(os_str))}


def search_route_cabo(os_id, area_id, id_orig_lig, tag_cabo, standard=True):
    """
    Encontra a rota do circuito considerando critério de prioridade padrão ou setado uma ordem específica no parametro
    “standard”.
    Ordem de prioridade: Se checkbox marcado, pegar o campo "Dist. manual"; (Considerações posteriores ao E3D)
                         Se checkbox desmarcado, pegar o campo "Dist. rota"; (Valor E3D)
                         Se "Dist. rota" vazio, considerar a média setada.
    Args:
        id_orig_lig ⇾ Inteiro da primary key da ligação.
        tag_cabo ⇾ String tag cabo do circuito.

    Returns:
        rota ⇾ Float do valor da distância do circuito.
    """
    if standard:
        qs_rota = TbRota.objects.filter(tb_rota_id_lig=id_orig_lig, tb_rota_circuito='_'.join(re.split(r'[^\w]+', tag_cabo))).first()
        rota_media = TbDistMedia.objects.filter(tb_dm_id_os=os_id,tb_dm_id_area=area_id).first().tb_mc_dist
        if qs_rota:
            if qs_rota.tb_rota_dist_manual_checked and qs_rota.tb_rota_dist_manual:
                rota = qs_rota.tb_rota_dist_manual
            else:
                if qs_rota.tb_rota_dist_rota: # Valor E3D.
                    rota = qs_rota.tb_rota_dist_rota
                else:
                    rota = rota_media
        else:
            rota = rota_media
    else:
        rota = 100
        ... # A definir.

    return {tag_cabo: rota}


def format_type_cabo(tipo_cabo):
    """
    Adequa a ‘string’ no formato corretado para query ser possível. Função necessária no plano de corte.
    Args:
        tipo_cabo ⇾ String do tipo de cabo.
    Returns:
        tipo_cabo ⇾ String formatada.
    """
    if  tipo_cabo == 'ALIMENTACAO':
        tipo_cabo = 'ALIMENTAÇÃO'
    elif tipo_cabo in ['ACESSORIO', 'SINAL']:
        tipo_cabo = 'SINAL/ACESSORIO'
    return tipo_cabo


def search_id_lig_in_area(os_str, area_str):
    """
    Função que filtra todas as ligações de uma área.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
    Returns:
        list_obj_lig ⇾ Lista com os objetos das ligações de equipamentos de uma área.
    """
    list_equip_in_area = search_tags_equip_in_area(os_str, area_str)
    dict_equip_in_area = search_id_equip(list_equip_in_area, os_str)
    list_obj_lig = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=list(dict_equip_in_area.values()))
    return list_obj_lig


def search_current_rev_pc(os_str, area_str):
    """
    Função que encontra a maior revisão consolidada do plano de corte.
    Args:
        os_str ⇾ Código da ordem de serviço. (String)
        area_str ⇾ Código de qual área. (String)
    Returns:
        Inteiro com o valor da maior revisão consolidada.
    """
    # os_obj, area_obj = search_id_area_os(os_str, area_str)
    os_obj = TbOsProjeto.objects.get(tb_os_p_num=os_str)
    area_obj = TbArea.objects.get(tb_area_id_os_p=os_obj, tb_area_nome=area_str)
    obj_maior_rev_consolidada = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=area_obj.pk,
                                                                  tb_plano_corte_status='CONSOLIDADO'
                                                                 ).order_by('-tb_plano_corte_rev_consolidado')
    if obj_maior_rev_consolidada:
        num_rev = obj_maior_rev_consolidada.first().tb_plano_corte_rev_consolidado
    else:
        num_rev = None
    return num_rev

def search_all_id_equip_in_os(os_str):
    """
    Função que cria dicionário com as tags de equipamento de uma ordem de serviço na chave e id no valor.
    """
    return {cel.tb_eq_ele_tag: cel.pk for cel in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=search_id_area_os(os_str))}


def create_txt_from_dict(dict_in, path_to_copy, name_txt):
    """
    Função que gera um txt no caminho e nome escolhido.
    """
    with open(path_to_copy + name_txt, 'a') as f:
        for chave, valor in dict_in.items():
            f.write(f"{chave} -> {valor}\n")

def convert_str_to_bool(str_bool):
    """
    Função que converte string para booleano.
    Args:
        str_bool ⇾ String que representa o booleano. (String)
    Returns:
        bool ⇾ Booleano convertido. (Booleano)
    """
    if str_bool.lower() in ['true', '1', 't', 'y', 'yes']:
        return True
    else:
        return False

def convert_str_to_int(str_int):
    """
    Função que converte string para inteiro.
    Args:
        str_int ⇾ String que representa o inteiro. (String)
    Returns:
        int ⇾ Inteiro convertido. (Inteiro)
    """
    try:
        return int(str_int)
    except ValueError:
        return 0

def search_color_in_code_a1mat(code_a1mat):
    """
    Função que busca a cor do cabo a partir do código a1Mat.
    Args:
        code_a1mat ⇾ String do código a1Mat. (String)
    Returns:
        color_cabo ⇾ String da cor do cabo. (String)
    """
    try:
        ...
        return 0
    except Exception as e:
        print(e)

def create_path(make_dir=True):
    """
    Cria uma pasta temporária.

    Parameters
    -------
    make_dir : bool, optional, default True
        Opção para criar ou não a pasta.

    Returns
    -------
    tmp : str
        Caminho da pasta criada.

    """
    # Cria uma pasta Temp fora do projeto.
    dir = ospath.join(BASE_DIR, 'Temp')
    if 'Temp' not in listdir(BASE_DIR):
        mkdir(dir)
    # Cria um nome aleatório que ainda não existe na pasta.
    while True:
        tmp = NamedTemporaryFile(dir=dir).name
        if ospath.split(tmp)[-1] not in listdir(ospath.dirname(tmp)):
            break
    # Cria a nova pasta com o nome aleatório.
    if make_dir:
        mkdir(tmp)
    return tmp



# **********************************************************************************************************************
#                          FUNÇÕES ATÓMICAS MANIPULAÇÃO AUTOCAD - Função atômica de uso recorrente.
# **********************************************************************************************************************
'''@shared_task(bind=True, name='eletrica.dwg_explode_purge_save_cad')
def dwg_explode_purge_save_cad(self, way_temp, debug=False):
    """
    Função que abre e atualiza o arquivo explodindo-o e 'purgeando' o mesmo. Essa função também desloca o bloco do
    acessório para região apropriada.
    Args:
        way_temp → Caminho onde está o arquivo que se deseja atualizar.
    """
    try:
        time_seep = 0.4
        name = way_temp[way_temp.rfind('\\') + 1:]
        coord_pick_point = aux_atomic_coord_acessory(name) # Atualizar essa função.
        coord_pick_point = (-282.0000, 65.0000, 0.0000) # Coordenadas para onde o pick point deve ir.
        acad_obj = CadControl().win32
        docs = acad_obj.Documents.Open(way_temp)
        sleep(time_seep)
        coord_pick_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-282.0000, 65.0000, 0.0000))
        sleep(time_seep)
        model_space = docs.ModelSpace
        sleep(time_seep - 0.3)
        blocks = acad_obj.ActiveDocument.Blocks
        sleep(time_seep - 0.3)
        # Aqui, se não encontrar, avisar que o bloco importado está com o nome errado.
        try:
            block_def = blocks.Item(name)
            sleep(time_seep)
        except Exception as e:
            aux_atomic_move_exploded(acad_obj, coord_pick_point, name)
            aux_atomic_delete(way_temp)
            print(e)


        block_def.Name = 'nome_provisorio' # Na inserção, atualmente o bloco recebe o nome do arquivo durante a geração.
        sleep(time_seep)
        nome_bloco_correto = None
        for obj in model_space:
            if obj.ObjectName == "AcDbBlockReference" and obj.Name == block_def.Name:
                obj.InsertionPoint = coord_pick_point
                #sleep(time_seep)
                obj.Explode()
                sleep(time_seep)
                nome_bloco_correto = True
                break

        print(nome_bloco_correto)
        if nome_bloco_correto:
            docs.PurgeAll()
            sleep(time_seep + 1)
            docs.SaveAs(way_temp)
            docs.Close()
            sleep(time_seep + 1)
            os.system(f"C:\\a1fer\\kill_cad.bat")
            sleep(time_seep)
            funcao_aux_deletar_arquivos_bak(way_temp[:way_temp.rfind("\\")])
        else:
            os.system(f"C:\\a1fer\\kill_cad.bat")
            os.remove(way_temp + 'dwg')
            os.remove(way_temp + 'pdf')
            os.remove(way_temp + 'pdf')
            return f'O nome do bloco importado está errado.\nEra esperado que o nome do bloco fosse {name.upper()}'

    except Exception as e:
        print(e)


'''
# **********************************************************************************************************************
#                                       FUNÇÕES ATÓMICAS AUXILIÁRES
# **********************************************************************************************************************
'''def aux_atomic_delete(way_temp):
    pass


def aux_atomic_coord_acessory(name):
    """
    Essa função deve ser atualizada para ser um query no banco de dados e não estar em hardcode.
    """
    coord_insec = (-282.0000, 65.0000, 0.0000)
    return coord_insec


def aux_atomic_move_exploded(acad_obj, coord_pick_point, name):
    """
    Essa função permite deslocar blocos que foram explodidos.
    """
    try:
        doc = acad_obj.ActiveDocument
        model_space = doc.ModelSpace
        print(dir(acad_obj))
        print(dir(doc))
        print(dir(model_space))
        selection_set = doc.SelectionSets.Add("NonBlockObjects")
        #selection_set.Select(None, "NOT AcDbBlockReference")
        model_space.AddBlock((0,0,0), 'block_name')

        print()
    except Exception as e:
        print(e)


def aux_atomic_move_exploded_2(model_space, coord_pick_point):

    try:
        list_base_coord = []
        exploded_entities = []
        for obj in model_space:
            base_coord = None
            if obj.ObjectName != "AcDbBlockReference":  # Ignora blocos ainda existentes
                exploded_entities.append(obj)
                try:
                    if base_coord is None:
                        if hasattr(obj, 'InsertionPoint') and obj.InsertionPoint:
                            base_coord = obj.InsertionPoint
                        elif hasattr(obj, 'StartPoint') and obj.StartPoint:
                            base_coord = obj.StartPoint
                        elif hasattr(obj, 'Center') and obj.Center:
                            base_coord = obj.Center

                    if base_coord is not None:
                        list_base_coord.append(win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, base_coord))

                except Exception as e:
                    print(e)
                    continue

        for entity in exploded_entities:
            try:
                entity.Move(base_coord, coord_pick_point)
            except Exception as e:
                print(e)
    except Exception as e:
        print(e)'''


def find_code_a1mat_registered_in_general(Os, obj_list_cabos: TbListaCabosTags, obj_tag, type_sec):
    # Busca objeto OS, Objeto Função e a string Tipo do cabo
    tb_os = TbOsProjeto.objects.get(tb_os_p_num=Os)
    funcao_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_fos
    func_geral = funcao_os.tb_fos_id_fg
    tipo_cabo = obj_list_cabos.tb_lc_tags_nivel_tensao
    sig_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_sos
    acess_os = obj_list_cabos.tb_lc_tags_id_lc.tb_lista_cabos_id_lig.tb_lig_id_acess_os
    list_form = ['1 x 1', '1 x 2', '1 x 3', '1 x 3 + sh', '1 x 4', '1 x 5']
    name_col_tb_import = ['tb_imp_cod_unipolar', 'tb_imp_cod_bipolar', 'tb_imp_cod_tripolar',
                          'tb_imp_cod_shield', 'tb_imp_cod_tetrapolar', 'tb_imp_cod_pentapolar']
    form_cabo = obj_list_cabos.tb_lc_tags_form_cabo
    sec_nc_mm2 = obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2 if type_sec == 'PLANO CORTE' else obj_tag
    dict_filtered = obter_chave_por_valor_in_general(dict_secao_cod_a1mat, sec_nc_mm2)
    code = '-'
    try:
        # Verifica se o tipo do cabo é terra e se o código possui 10 caracteres.
        if tipo_cabo == 'TERRA':
            cabos_terra = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=tb_os.pk).first().tb_imp_cabos_cod_terra
            if len(cabos_terra) == 10:
                code = cabos_terra + dict_filtered
                return code
            else:
                return '-'

        # Verifica se o tipo do cabo é neutro e se o código possui 10 caracteres.
        elif tipo_cabo == 'NEUTRO':
            cabos_neutro = TbImportacaoCabos.objects.filter(tb_imp_cabos_id_os=tb_os.pk).first().tb_imp_cabos_cod_neutro
            if len(cabos_neutro) == 10:
                code = cabos_neutro + dict_filtered
                return code
            else:
                return '-'

        # Se diferente de terra e neutro resta apenas cabos de alimentação.
        else:
            # Verifica se a formação do cabo esta no padrão correto
            if form_cabo in list_form and (func_geral.tb_fg_tipo == 'ALIMENTACAO'):
                # Obtém o índice da formação que atende ao filtro
                index_filtered = next((i for i, item in enumerate(list_form) if item == form_cabo), None)

                # Se encontrar o índice filtrado
                if index_filtered is not None:
                    col_formacao = name_col_tb_import[index_filtered]
                else:
                    return '-'

            code = '-'
            if func_geral.tb_fg_tipo == 'ALIMENTACAO':
                for cabos_alim in TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=funcao_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = getattr(cabos_alim, col_formacao, None)
                        if len(code) == 10:
                            code = code + dict_filtered
                            return code
                        else:
                            continue
                    else:
                        continue

            elif func_geral.tb_fg_tipo == 'SINAL':
                for cabos_alim in TbImportacaoSinais.objects.filter(tb_imp_sin_id_os=sig_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = cabos_alim.tb_imp_cod_sinais
                        if len(code) == 11:
                            return code
                        else:
                            continue
                    else:
                        continue
                return code
            else:
                for cabos_alim in TbImportacaoAcessorios.objects.filter(tb_imp_acess_id_os=acess_os):

                    # Caso a alimentação exista filtra a coluna para obter o valor
                    if cabos_alim:
                        code = cabos_alim.tb_imp_cod_acess
                        if len(code) == 11:
                            return code
                        else:
                            continue
                    else:
                        continue
                return code

    except Exception as e:
        print(f"Erro ao buscar código: {str(e)}")
        return '-'
    return code


def obter_chave_por_valor_in_general(dicionario, valor_procurado):
    for chave, valor in dicionario.items():
        if valor == valor_procurado:
            return chave
    return None

