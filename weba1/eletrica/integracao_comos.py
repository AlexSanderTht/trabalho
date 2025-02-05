from .models import *
from comos_a1pro.models import *
import re
import math

def importa_devices_motor(os, area):
    dict_comparacao={}
    id_os=TbOsProjeto.objects.get(tb_os_p_num=os)
    TagInOs = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=id_os)
    TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
    QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO', tb_eq_ele_tag__in=TagInOs)
    lista_motores_a1pro = [i.tb_eq_ele_tag for i in QsetEqps]
    lista_motores_comos = [celula.tb_dvc_id_tag for celula in TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_valor_classe='Motor')]
    todos_motores = list(set(lista_motores_comos + lista_motores_a1pro))

    for motor in todos_motores:
        if motor in lista_motores_a1pro:
            resposta_a1pro = True
        else:
            resposta_a1pro = False

        if motor in lista_motores_comos:
            resposta_comos = True
        else:
            resposta_comos = False
        ################busca demais variáveis COMOS########################
        try:
            id_comos_device=TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_valor_classe='Motor', tb_dvc_id_tag=motor).first().tb_dvc_id_comos
            potencia_comos = TbAtributosComos.objects.filter(tb_atr_projeto=os, tb_atr_owner_device=id_comos_device, tb_atr_id_descricao='Potencia').first().tb_atr_id_valor_nominal
            potencia_comos = converter_potencia(potencia_comos)
        except:
            potencia_comos = ''
        try:
            id_comos_device=TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_valor_classe='Motor', tb_dvc_id_tag=motor).first().tb_dvc_id_comos
            velocidade_comos = TbAtributosComos.objects.filter(tb_atr_projeto=os, tb_atr_owner_device=id_comos_device, tb_atr_id_descricao='RPM').first().tb_atr_id_valor_nominal
        except:
            velocidade_comos = ''
        ################busca demais variáveis A1PRO########################
        try:
            potencia_a1pro = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO').tb_eq_ele_potencia_kw
        except:
            potencia_a1pro = ''
        try:
            id_motor=TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO').pk
            velocidade_a1pro=TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=id_motor).tb_info_motor_rotacao
        except:
            velocidade_a1pro = ''
        #-------------- area A1Pro -----------------#
        try:
            area_a1pro = TbEquipSubArea.objects.get(tb_eq_sub_area_tag=motor, tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=id_os).tb_eq_sub_area_id_sub_area.tb_sub_area_id_area.tb_area_nome
        except:
            area_a1pro = ''
        # -------------- area Comos -----------------#
        try:
            area_comos = TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_tag=motor).first().tb_dvc_area
        except:
            area_comos = ''
        # ------------------ Status Posicao ----------- #
        try:
            id_comos_device = TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_valor_classe='Motor',
                                                            tb_dvc_id_tag=motor).first().tb_dvc_id_comos
            coordenadas_pdms_comos = TbAtributosComos.objects.filter(tb_atr_projeto=os, tb_atr_owner_device=id_comos_device,
                                                             tb_atr_id_descricao='Posicao').first().tb_atr_id_valor_nominal
        except:
            QsMot = TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_id_valor_classe='Motor',
                                                            tb_dvc_id_tag=motor)


            if QsMot.exists():
                coordenadas_pdms_comos = "nao encontradas"

            else:
                coordenadas_pdms_comos = "N/A"


        try:
            id_motor = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os).pk
            coordenadas_pdms_a1pro = TbPosicaoEqp.objects.get(tb_pos_eqp_id_eqp=id_motor).tb_coordenadas_pdms
        except:
            QsMot = TbEquipEletric.objects.filter(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os)
            if QsMot.exists():
                coordenadas_pdms_a1pro = ""

            else:
                coordenadas_pdms_a1pro = "N/A"
        if coordenadas_pdms_a1pro != coordenadas_pdms_comos:
            try:
                lista_coordenadas_comos = extrair_coordenadas(coordenadas_pdms_comos)
                lista_coordenadas_a1pro = extrair_coordenadas(coordenadas_pdms_a1pro)
                distancia = calcular_distancia(lista_coordenadas_comos, lista_coordenadas_a1pro)
                status_posicao = f'⚠️ {distancia} m de diferença'
            except:
                status_posicao = '⚠️ Diferentes'
        else:
            status_posicao = '✅ Iguais'
        if coordenadas_pdms_comos == "nao encontradas":
            status_posicao = "⚠️ Não encontradas"
        if coordenadas_pdms_comos == "N/A" or coordenadas_pdms_a1pro == "N/A":
            status_posicao = "N/A"


        # --------- compara posicao comos e a1pro --------#
        dict_comparacao[motor] = {'STATUS COMOS': resposta_comos, 'AREA COMOS': area_comos, 'POTÊNCIA COMOS': potencia_comos, 'VELOCIDADE COMOS': velocidade_comos, 'STATUS A1PRO': resposta_a1pro, 'AREA A1PRO': area_a1pro, 'POTÊNCIA A1PRO': potencia_a1pro, 'VELOCIDADE A1PRO': velocidade_a1pro, 'STATUS POSICAO': status_posicao}
    itens_ordenados = sorted(
        dict_comparacao.items(),
        key=lambda item: (
            0 if item[1]['STATUS COMOS'] and item[1]['STATUS A1PRO'] else
            1 if item[1]['STATUS COMOS'] and not item[1]['STATUS A1PRO'] else
            2 if not item[1]['STATUS COMOS'] and item[1]['STATUS A1PRO'] else
            3
        )
    )

    # Reconstrói o dicionário ordenado
    dicionario_mesclado = dict(itens_ordenados)

    return dicionario_mesclado


def export_to_comos(os):
    dict_motores_a1_pro = {}
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    TagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=id_os)
    TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
    QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO', tb_eq_ele_tag__in=TagInOs)
    lista_motores_a1pro = [i.tb_eq_ele_tag for i in QsetEqps]
    for motor in lista_motores_a1pro:

        ################busca demais variáveis A1PRO########################
        try:
            potencia_a1pro = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os,
                                                        tb_eq_ele_tipo='MO').tb_eq_ele_potencia_kw
        except:
            potencia_a1pro = ''
        if potencia_a1pro is None:
            potencia_a1pro = ''
        try:
            id_motor = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO').pk
            velocidade_a1pro = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=id_motor).tb_info_motor_rotacao
        except:
            velocidade_a1pro = None
        if velocidade_a1pro is not None:
            velocidade_a1pro = str(velocidade_a1pro)
        dict_motores_a1_pro[motor] = {'POTÊNCIA A1PRO': potencia_a1pro, 'VELOCIDADE A1PRO': velocidade_a1pro}

    for mot in dict_motores_a1_pro:
        try:
            device = TbDevicesA1Pro.objects.filter(tb_dva_projeto=os, tb_dva_id_tag=mot, tb_dva_id_descricao='Motor').first()
            if device:
                device.tb_dva_projeto=os
                device.tb_dva_id_tag=mot
                device.tb_dva_id_descricao='Motor'
            else:
                device_save = TbDevicesA1Pro(tb_dva_projeto=os, tb_dva_id_tag=mot, tb_dva_id_descricao='Motor')
                device_save.save()
            id_device = TbDevicesA1Pro.objects.get(tb_dva_projeto=os, tb_dva_id_tag=mot, tb_dva_id_descricao='Motor').pk
            atr_pot = TbAtributosA1Pro.objects.filter(tb_atra_projeto=os, tb_atra_id_descricao='Potencia', tb_atra_id_a1pro=id_device).first()
            if atr_pot:
                atr_pot.tb_atra_id_valor_nominal=dict_motores_a1_pro[mot]['POTÊNCIA A1PRO']
            else:
                string_potencia = dict_motores_a1_pro[mot]['POTÊNCIA A1PRO']
                QsDevice = TbDevicesA1Pro.objects.get(pk=id_device)
                pot_save = TbAtributosA1Pro(tb_atra_projeto=os, tb_atra_id_descricao='Potencia', tb_atra_id_valor_nominal=string_potencia, tb_atra_id_a1pro=QsDevice)
                pot_save.save()
            velocidade = TbAtributosA1Pro.objects.filter(tb_atra_projeto=os, tb_atra_id_descricao='RPM', tb_atra_id_a1pro=id_device).first()
            if velocidade:
                velocidade.tb_atra_id_valor_nominal=dict_motores_a1_pro[mot]['VELOCIDADE A1PRO']
            else:
                QsDevice = TbDevicesA1Pro.objects.get(pk=id_device)
                velocidade_save = TbAtributosA1Pro(tb_atra_projeto=os, tb_atra_id_descricao='RPM', tb_atra_id_valor_nominal=dict_motores_a1_pro[mot]['VELOCIDADE A1PRO'], tb_atra_id_a1pro=QsDevice)
                velocidade_save.save()
        except:
            continue


def converter_potencia(potencia: str):
    # Extrai o número e a unidade
    match = re.match(r"([\d,\.]+)\s*([kKmMwW]*)", potencia)
    if not match:
        return None  # Retorna None se o formato for inválido

    valor_str, unidade = match.groups()

    # Substituir vírgula por ponto e converter para float
    valor = float(valor_str.replace(',', '.'))

    # Aplicar conversão conforme a unidade
    unidade = unidade.lower()
    if unidade == 'w':
        valor = valor / 1000  # W para kW
    elif unidade == 'mw':
        valor = valor * 1000  # MW para kW

    # Retorna inteiro se não houver casas decimais, senão float com 2 casas
    return int(valor) if valor.is_integer() else round(valor, 2)


def salva_novas_posicoes(os):
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    lista_tags = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='MO')]
    for tag in lista_tags:
        try:
            id_comos = TbDevicesComos.objects.get(tb_dvc_id_tag=tag, tb_dvc_projeto=os, tb_dvc_id_descricao='Motor').tb_dvc_id_comos
            coordenadas_pdms = TbAtributosComos.objects.get(tb_atr_owner_device=id_comos, tb_atr_projeto=os, tb_atr_id_descricao='Posicao').tb_atr_id_valor_nominal
            id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag, tb_eq_ele_id_os_p=os_id).pk
            QsPosEqp = TbPosicaoEqp.objects.filter(tb_pos_eqp_id=id_eqp)
            if QsPosEqp.exists():
                QsPosEqp.first().tb_coordenadas_pdms = coordenadas_pdms
            else:
                QsEqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag, tb_eq_ele_id_os_p=os_id)
                QsSavePosEqp = TbPosicaoEqp(tb_pos_eqp_id_eqp=QsEqp, tb_coordenadas_pdms=coordenadas_pdms)
                QsSavePosEqp.save()
        except Exception as e:
            continue
def extrair_coordenadas(string):
    # Encontra todos os números na string, incluindo decimais
    numeros = re.findall(r'[-+]?\d*\.\d+|\d+', string)
    # Converte os números encontrados de string para float
    coordenadas = [float(numero) for numero in numeros]
    return coordenadas

def calcular_distancia(p1, p2):
    """
    Calcula a distância euclidiana entre dois pontos no espaço 3D.

    Parâmetros:
    p1 (list): Coordenadas [x, y, z] do primeiro ponto.
    p2 (list): Coordenadas [x, y, z] do segundo ponto.

    Retorna:
    float: A distância euclidiana entre os dois pontos.
    """
    # Calcula as diferenças entre as coordenadas correspondentes
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]

    # Aplica a fórmula da distância euclidiana
    distancia = math.sqrt(dx**2 + dy**2 + dz**2)
    return distancia
