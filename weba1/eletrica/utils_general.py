from time import sleep

from .models import *
# from pyautogui import *
import os

from celery import shared_task
#from .add_a1_pro2 import *
# ****** IMPORTS PROCESSAMENTO DWG
#from .tipicos import CadControl
import win32com.client
import pythoncom
# **********************************************************************************************************************
#                          FUNÇÕES ATÓMICAS GERAL - Função atômica de uso recorrente.
# **********************************************************************************************************************
def search_type_equip_eletric(tag_equip, os_str):
    """
    Encontra o tipo de equipamento eletrico (origem ou destino)
    tipos: MO, PN, CA, TR, BR ou PNA.
    """
    return TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=search_id_area_os(os_str)).tb_eq_ele_tipo

def filter_type_equip_eletric(os_id, list_equip, filter_equip):
    """
    Função que filtra uma lista de destinos em termos de que tipo.
    """
    return [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id,
                                                                             tb_eq_ele_tag__in=list_equip,
                                                                             tb_eq_ele_tipo__in=filter_equip)]

def search_id_area_os(os_str, str_area=''):
    """
    Função que encontra o id da ordem de serviço e/ou da área.
    """
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os_str).tb_os_p_id
    if str_area:
        return os_id, TbArea.objects.filter(tb_area_nome=str_area, tb_area_id_os_p=os_id).first().tb_area_id
    else:
        return os_id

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
    return TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id,
                                          tb_rev_lc_destino=tag_equip
                                          ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

def searh_choice_review():
    """
    Encontra a lista de equipamentos para uma revisão em específica.
    """
    pass

def search_ligacao_os(list_tuple_equip_id):
    """
    Função que verifica se uma lista de tuplas contém ligacões.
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