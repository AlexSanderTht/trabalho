from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .models import *
from django.http import HttpResponse, Http404, JsonResponse
from json import loads
from .defines import *
from math import cos, sin, sqrt, acos
class A1CalcCabos(View):
    @verify_user(tool='A1CalcCabos')

    def get(self, request):
        maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome) for i in TbModoInstalacaoBt.objects.filter()]
        sistemas_ligacao = [(i.pk, i.tb_sis_lig_tipo, {str(j.pk): str(j.tb_tcl_tipo) for j in TbTipoCaboLigacao.objects.filter(tb_tcl_id_sis_lig=i)}) for i in TbSistemaLigacao.objects.all()]
        cabos = [(i.pk, i.tb_tpc_bt_nome_cabo, i.tb_tpc_bt_material_isol) for i in TbTipoCabosBt.objects.all()]
        unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in TbConformacaoCabosUnipolar.objects.all()]
        unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in TbEspacamentoCabos.objects.all()]
        fator_temperatura = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='AMBIENTE')]
        secao_cabos = [(i.pk, i.tb_sec_nc_mm2)for i in TbSecaoNominalCabos.objects.all()]
        return render(request, 'calc_cabos/a1calccabos.html', context={'cabos': cabos,
                                                                       'sistema_ligacao': sistemas_ligacao,
                                                                       'maneira_instalar': maneira_de_instalar,
                                                                       'conformacao_unipolar': unipolar_conformacao,
                                                                       'espacamento_unipolar': unipolar_espacameno,
                                                                       'secao_cabos': secao_cabos,
                                                                       'fator_temperatura': fator_temperatura})

    @verify_user(tool='A1CalcCabos')
    def post(self, request):
        print(request.POST)
        data = loads(request.POST['data'])
        id_maneira_instalacao = data['id_maneira_instalacao']
        id_sistema = data['id_sistema']
        id_cabo = data['id_cabo']
        id_conformacao = data['id_conformacao']
        comprimento = float(data['comprimento'])
        id_uni_multi = data['id_uni_multi']
        id_temperatura = data['id_temperatura']
        tensao = float(data['tensao'])
        corrente = float(data['corrente'])
        corrente_partida = float(data['corrente_partida'])
        fator_demanda = data['fator_demanda']
        fator_agrupamento = float(data['fator_agrupamento'])
        corrente_cc = float(data['corrente_cc'])
        queda_tensao_origem = float(data['queda_tensao_origem'])
        queda_tensao_partida = float(data['queda_tensao_partida'] or 0)
        id_unipolar_espacameno = data['id_unipolar_espacameno']
        sobrecarga = data['sobrecarga']
        motor = data['e_motor']
        secao_minima = data['secao_minima']
        numero_condutor = data['numero_condutor']
        fator_potencia = float(data['fator_potencia'])
        fator_potencia_partida = float(data['fator_potencia_partida'] or 0)
        material_condutor = data['material_condutor']
        fator_temperatura = 1
        if not corrente:
            corrente = 0
        if not id_maneira_instalacao or not id_sistema or not id_cabo or not id_conformacao or not id_temperatura:
            return JsonResponse({'data': 'vai'})
        else:
            modo_instalacao = TbModoInstalacaoBt.objects.get(pk=id_maneira_instalacao)
            sistema = TbSistemaLigacao.objects.get(pk=id_sistema)
            cabo = TbTipoCabosBt.objects.get(pk=id_cabo)
            temperatura = TbFatorCorrecaoTemperatura.objects.get(pk=id_temperatura)
            fator_temperatura = temperatura.tb_fat_cort_fator
            uni_multi = TbTipoCaboLigacao.objects.get(pk=id_uni_multi)

            if not verifica_tipo_cabo_unipolar_multipolar(cabo, uni_multi.tb_tcl_tipo):
                return JsonResponse({'data': 'Cabo escolhido não é compativel com o Tipo do cabo escolhido'})

            conformacao_unipolar = None
            espacamento_unipolar = None
            if uni_multi.tb_tcl_tipo == tipo_unipolar:
                conformacao_unipolar = TbConformacaoCabosUnipolar.objects.get(pk=id_conformacao)
                if conformacao_unipolar.tb_con_ca_uni_nome == espacamento_justaposto_horizontal or\
                        conformacao_unipolar.tb_con_ca_uni_nome == espacamento_justaposto_vertical:
                    espacamento_unipolar = TbEspacamentoCabos.objects.get(pk=id_unipolar_espacameno)
            conjunto_cabo_corrente = TbTipoCabosBtConjunto.objects.get(tb_tpc_conj_id_tpc=cabo).tb_tpc_conj_numero_conjunto
            if cabo.tb_tpc_bt_numero_condutores & bit_isolado:
                tipo_cabo_resistencia = tipo_unipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_isol
            elif cabo.tb_tpc_bt_numero_condutores & bit_unipolar and uni_multi.tb_tcl_tipo == tipo_unipolar:
                tipo_cabo_resistencia = tipo_unipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_unipol
            else:
                tipo_cabo_resistencia = tipo_multipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_multipol

            if not referencia:
                return JsonResponse({'data': 'Cabo escolhido não é compativel com o Tipo do cabo e a maneira de instalação'})



            if referencia in lista_referencias_uni_polar:
                conform_unipolar = conformacao_unipolar
            else:
                conform_unipolar = None
            capacidade_de_corrente = corrente / (fator_temperatura * fator_agrupamento)
            conducao_corrente = TbCapacidadeConduCorrente.objects.filter(tb_cap_con_c_tipo_condu=material_condutor,
                                                                         tb_cap_con_c_id_con_ca_uni=conform_unipolar,
                                                                         tb_cap_con_c_ref=referencia,
                                                                         tb_cap_con_c_numero_condutores_carr=sistema.tb_sis_lig_num_comdu_carreg,
                                                                         tb_cap_con_c_numero_conjunto=conjunto_cabo_corrente,
                                                                         tb_cap_con_c_corrente__gte=capacidade_de_corrente)


            if not conducao_corrente:
                return JsonResponse({'data': 'Maneira de instalar não é compátivel com a conformação escolhida'})
            list_secao_condu_corrente = [i.tb_cap_con_c_id_sec_nc for i in conducao_corrente]
            resistencia_cabo = TbResistenciasCabos.objects.filter(tb_reca_id_tpc_bt=cabo,
                                                                  tb_reca_tipo=tipo_cabo_resistencia,
                                                                  tb_reca_num_condu_carregados=sistema.tb_sis_lig_num_comdu_carreg,
                                                                  tb_reca_id_con_ca_uni=conformacao_unipolar,
                                                                  tb_reca_id_espa_ca=espacamento_unipolar,
                                                                  tb_reca_tipo_condu=material_condutor,
                                                                  tb_reca_id_sec_nc__in=list_secao_condu_corrente
                                                                  )
            radianos_fp = acos(fator_potencia)
            radianos_fp_partida = acos(fator_potencia_partida)
            calculo_feito = False
            diametro_cabo = 0
            percent_delta_tensao_sem_partida = 0
            percent_delta_tensao_com_partida = 0
            for i in resistencia_cabo:
                delta_tensao_sem_partida = 0
                delta_tensao_com_partida = 0
                if sistema.tb_sis_lig_modo == corrente_bifasico or sistema.tb_sis_lig_modo == corrente_monofasico:
                    delta_tensao_sem_partida = 2 * (i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia*sin(radianos_fp)) * corrente * comprimento / 1000
                    delta_tensao_com_partida = 0
                    if motor:
                        delta_tensao_com_partida = 2 * (i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(radianos_fp_partida)) * corrente_partida * comprimento / 1000
                if sistema.tb_sis_lig_modo == corrente_trifasico:
                    delta_tensao_sem_partida = sqrt(3) * (i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(radianos_fp)) * corrente * comprimento / 1000
                    delta_tensao_com_partida = 0
                    if motor:
                        delta_tensao_com_partida = sqrt(3) * (i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(radianos_fp_partida)) * corrente_partida * comprimento / 1000

                percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100)/tensao
                percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100)/tensao
                if percent_delta_tensao_sem_partida > queda_tensao_origem or percent_delta_tensao_com_partida > queda_tensao_partida:
                    continue
                else:
                    diametro_cabo = i.tb_reca_id_sec_nc.tb_sec_nc_mm2
                    corrente = 0
                    for j in conducao_corrente:
                        if j.tb_cap_con_c_id_sec_nc.tb_sec_nc_mm2 == diametro_cabo:
                            corrente = j.tb_cap_con_c_corrente * fator_agrupamento * fator_temperatura
                            break
                    calculo_feito = True
                    break

            if calculo_feito:
                return JsonResponse({'data': f'Calculo feito !!! '
                                             f'\n-> Diametro:{round(diametro_cabo, 2)}'
                                             f'\n-> Conducao Corrente:{round(corrente, 2)} '
                                             f'\n-> Percentual Tensao:{round(percent_delta_tensao_sem_partida, 2)}'
                                             f'\n-> Percentual Tensao partida:{round(percent_delta_tensao_com_partida, 2)}'})


        return JsonResponse({'data': 'Calculo não foi feito'})


def verifica_tipo_cabo_unipolar_multipolar(ObjTipoCabo: TbTipoCabosBt, tipo_condutor):
    if tipo_condutor == tipo_unipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_unipolar or
                                           ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_isolado):
        return True
    if tipo_condutor == tipo_bipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_bipolar):
        return True
    if tipo_condutor == tipo_tripolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tripolar):
        return True
    if tipo_condutor == tipo_tetrapolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tetrapolar):
        return True
    return False


