from .models import *
from comos_a1pro.models import *

def importa_devices_motor(os, area):
    dict_comparacao={}
    id_os=TbOsProjeto.objects.get(tb_os_p_num=os)
    TagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=id_os)
    TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
    QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO', tb_eq_ele_tag__in=TagInOs)
    lista_motores_a1pro = [i.tb_eq_ele_tag for i in QsetEqps]
    lista_motores_comos = [celula.tb_dvc_id_tag for celula in TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_area=area, tb_dvc_id_valor_classe='Motor')]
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
            id_comos_device=TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_area=area, tb_dvc_id_valor_classe='Motor', tb_dvc_id_tag=motor).first().tb_dvc_id_comos
            potencia_comos = TbAtributosComos.objects.filter(tb_atr_projeto=os, tb_atr_area=area, tb_atr_owner_device=id_comos_device, tb_atr_id_descricao='Potencia').first().tb_atr_id_valor_nominal

        except:
            potencia_comos = ''
        try:
            id_comos_device=TbDevicesComos.objects.filter(tb_dvc_projeto=os, tb_dvc_area=area, tb_dvc_id_valor_classe='Motor', tb_dvc_id_tag=motor).first().tb_dvc_id_comos
            velocidade_comos = TbAtributosComos.objects.filter(tb_atr_projeto=os, tb_atr_area=area, tb_atr_owner_device=id_comos_device, tb_atr_id_descricao='RPM').first().tb_atr_id_valor_nominal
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


        dict_comparacao[motor] = {'STATUS COMOS': resposta_comos, 'POTÊNCIA COMOS': potencia_comos, 'VELOCIDADE COMOS': velocidade_comos, 'STATUS A1PRO': resposta_a1pro, 'POTÊNCIA A1PRO': potencia_a1pro, 'VELOCIDADE A1PRO': velocidade_a1pro}
    return dict_comparacao