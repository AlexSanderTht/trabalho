from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .models import *
from django.http import HttpResponse, Http404, JsonResponse
from json import loads
from .defines import *
class A1CalcCabos(View):
    @verify_user(tool='A1CalcCabos')
    def get(self, request):
        maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome) for i in TbModoInstalacaoBt.objects.filter()]
        sistemas_ligacao = [(i.pk, i.tb_sis_lig_tipo, {str(j.pk): str(j.tb_tcl_tipo) for j in TbTipoCaboLigacao.objects.filter(tb_tcl_id_sis_lig=i)}) for i in TbSistemaLigacao.objects.all()]
        cabos = [(i.pk, i.tb_tpc_bt_nome_cabo) for i in TbTipoCabosBt.objects.all()]
        unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in TbConformacaoCabosUnipolar.objects.all()]
        unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in TbEspacamentoCabos.objects.all()]
        fator_temperatura = [(i.pk, i.tb_fat_cort_temperatura) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='AMBIENTE')]

        return render(request, 'calc_cabos/a1calccabos.html', context={'cabos': cabos,
                                                                       'sistema_ligacao': sistemas_ligacao,
                                                                       'maneira_instalar': maneira_de_instalar,
                                                                       'conformacao_unipolar': unipolar_conformacao,
                                                                       'espacamento_unipolar': unipolar_espacameno,
                                                                       'fator_temperatura': fator_temperatura})

    @verify_user(tool='A1CalcCabos')
    def post(self, request):
        print(request.POST)
        data = loads(request.POST['data'])
        id_maneira_instalacao = data['id_maneira_instalacao']
        id_sistema = data['id_sistema']
        id_cabo = data['id_cabo']
        id_conformacao = data['id_conformacao']
        comprimento = data['comprimento']
        id_uni_multi = data['id_uni_multi']
        id_temperatura = data['id_temperatura']
        tensao = data['tensao']
        corrente = data['corrente']
        corrente_partida = data['corrente_partida']
        fator_demanda = data['fator_demanda']
        fator_agrupamento = data['fator_agrupamento']
        corrente_cc = data['corrente_cc']
        queda_tensao_origem = data['queda_tensao_origem']
        queda_tensao_partida = data['queda_tensao_partida']
        id_unipolar_espacameno = data['id_unipolar_espacameno']
        material_condutor = data['material_condutor']
        if not corrente:
            corrente = 0
        if not id_maneira_instalacao or not id_sistema or not id_cabo or not id_conformacao or not id_temperatura:
            return JsonResponse({'data': 'vai'})
        else:
            modo_instalacao = TbModoInstalacaoBt.objects.get(pk=id_maneira_instalacao)
            sistema = TbSistemaLigacao.objects.get(pk=id_sistema)
            cabo = TbTipoCabosBt.objects.get(pk=id_cabo)
            temperatura = TbFatorCorrecaoTemperatura.objects.get(pk=id_temperatura)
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
                referencia = modo_instalacao.tb_modo_inst_bt_ref_isol
            elif cabo.tb_tpc_bt_numero_condutores & bit_unipolar and uni_multi.tb_tcl_tipo == tipo_unipolar:
                referencia = modo_instalacao.tb_modo_inst_bt_ref_unipol
            else:
                referencia = modo_instalacao.tb_modo_inst_bt_ref_multipol

            if not referencia:
                return JsonResponse({'data': 'Cabo escolhido não é compativel com o Tipo do cabo e a maneira de instalação'})

            conducao_corrente = TbCapacidadeConduCorrente.objects.filter(tb_cap_con_c_tipo_condu=material_condutor,
                                                                         tb_cap_con_c_id_con_ca_uni=conformacao_unipolar,
                                                                         tb_cap_con_c_ref=referencia,
                                                                         tb_cap_con_c_numero_condutores_carr=sistema.tb_sis_lig_num_comdu_carreg,
                                                                         tb_cap_con_c_numero_conjunto=conjunto_cabo_corrente,
                                                                         tb_cap_con_c_corrente__gte=corrente)

            for i in conducao_corrente:
                print(i.tb_cap_con_c_id_sec_nc.tb_sec_nc_mm2, i.tb_cap_con_c_corrente)

            return JsonResponse({'data': 'vai'})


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


