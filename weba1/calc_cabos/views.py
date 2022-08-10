from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .models import *
import eletrica.models as md_ele
from django.http import HttpResponse, Http404, JsonResponse, FileResponse
from json import loads
from .utils import calc_cabos_bt, create_table_f_agrup_nbr
from weba1.settings import BASE_DIR
import os
from base64 import b64encode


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
        all_os_a1pro = [(ObjOs.pk, ObjOs.tb_os_p_num) for ObjOs in md_ele.TbOsProjeto.objects.all()]
        return render(request, 'calc_cabos/a1calccabos.html', context={'cabos': cabos,
                                                                       'sistema_ligacao': sistemas_ligacao,
                                                                       'maneira_instalar': maneira_de_instalar,
                                                                       'conformacao_unipolar': unipolar_conformacao,
                                                                       'espacamento_unipolar': unipolar_espacameno,
                                                                       'secao_cabos': secao_cabos,
                                                                       'fator_temperatura': fator_temperatura,
                                                                       'all_os': all_os_a1pro})

    @verify_user(tool='A1CalcCabos')
    def post(self, request):
        print(request.POST)
        data = loads(request.POST['data'])
        result = calc_cabos_bt(id_person=request.session.get('user_info').get('id_user'), **data)
        if result['status']:
            obj_download = TbMemorialCalculo(tb_mem_calc_path_file=result['data'])
            obj_download.save()
            result['data'] = obj_download.pk
            return JsonResponse(result)
        else:
            return JsonResponse(result)


class DownloadMemorialCalculo(View):
    def get(self, request, id_file):
        memorial = TbMemorialCalculo.objects.get(pk=id_file).tb_mem_calc_path_file
        f = open(memorial, 'rb')
        return FileResponse(f)


class ImagemModoInstalacaoBt(View):
    def get(self, request, id_modo_instalacao_br):
        if id_modo_instalacao_br != 0:
            mod_inst = TbModoInstalacaoBt.objects.get(pk=id_modo_instalacao_br)
            path = mod_inst.tb_modo_inst_bt_path_imagem
            dir_ = os.path.dirname(os.path.dirname(BASE_DIR)) + r'\calc_cabos\imagens\Metodo instalacao BT' + fr'\{path}.png'
            f = open(dir_, 'rb')
            print(dir_)
            base64_string = b64encode(f.read())
            return JsonResponse({'data': base64_string.decode(), 'status': True, 'numero_MI': mod_inst.tb_modo_inst_bt_metodo_instalacao, 'desc': mod_inst.tb_modo_inst_bt_path_desc_text})
        else:
            return JsonResponse({'data': '', 'status': False, 'numero_MI': '', 'desc': ''})


class CreateTableFAgrupNBR(View):

    def get(self, request, id_modo_instal):
        ObjMI = TbModoInstalacaoBt.objects.get(pk=id_modo_instal)
        table_f_agrup = create_table_f_agrup_nbr(ObjMI)
        return JsonResponse({'table': table_f_agrup})


class AreasA1ProInOs(View):

    def get(self, request, id_os):
        ObjOsA1Pro = md_ele.TbOsProjeto.objects.get(pk=id_os)
        all_areas = {ObjArea.pk: ObjArea.tb_area_nome for ObjArea in md_ele.TbArea.objects.filter(tb_area_id_os_p=ObjOsA1Pro)}
        return JsonResponse({'areas': all_areas})