from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .models import *
import eletrica.models as md_ele
from django.http import HttpResponse, Http404, JsonResponse, FileResponse
from json import loads
from .utils import calc_cabos_bt, create_table_f_agrup_nbr, new_proj_project_control, copy_content_proj_project_control, register_logs_project_control
from weba1.settings import BASE_DIR
import os
from base64 import b64encode
from PIL import Image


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
        return render(request, 'calc_cabos/a1calccabosbt.html', context={'cabos': cabos,
                                                                       'sistema_ligacao': sistemas_ligacao,
                                                                       'maneira_instalar': maneira_de_instalar,
                                                                       'conformacao_unipolar': unipolar_conformacao,
                                                                       'espacamento_unipolar': unipolar_espacameno,
                                                                       'secao_cabos': secao_cabos,
                                                                       'fator_temperatura': fator_temperatura})

    @verify_user(tool='A1CalcCabos')
    def post(self, request):
        data = loads(request.POST['data'])
        result = calc_cabos_bt(id_person=request.session.get('user_info').get('id_user'), **data)
        return JsonResponse(result)


class A1CalcCabosMT(View):
    @verify_user(tool='A1CalcCabos')
    def get(self, request):
        modo_instalacao = TbModoInstalacaoMt.objects.all()
        tensao = {i.pk: str(i.tb_ten_imt_tensao_max / 1000) + ' /' + str(i.tb_ten_imt_tensao_min / 1000) + ' kV'
                  for i in TbTensaoIsolMt.objects.all()}
        tipo_cabo = TbTipoCabosMt.objects.all()
        secao_nominal = TbSecaoNominalCabos.objects.all()
        conformacao = TbConformacaoCabosUnipolar.objects.all()
        context = {'ModoInstalacao': modo_instalacao,
                   'TipoCabo': tipo_cabo, 'Tensao': tensao,
                   'SecaoNominal': secao_nominal,
                   'Conformacao': conformacao}
        return render(request, 'calc_cabos/a1calccabosmt.html', context=context)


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
            base64_string = b64encode(f.read())
            return JsonResponse({'data': base64_string.decode(), 'status': True, 'numero_MI': mod_inst.tb_modo_inst_bt_metodo_instalacao, 'desc': mod_inst.tb_modo_inst_bt_path_desc_text})
        else:
            return JsonResponse({'data': '', 'status': False, 'numero_MI': '', 'desc': ''})


class CreateTableFAgrupNBR(View):

    def get(self, request, id_modo_instal):
        ObjMI = TbModoInstalacaoBt.objects.get(pk=id_modo_instal)
        table_f_agrup = create_table_f_agrup_nbr(ObjMI)
        return JsonResponse({'table': table_f_agrup})


class ProjectControlCalcCabos(View):

    @verify_user(tool='ProjectControlCalcCabos')
    def get(self, request):
        all_projects = [(obj_proj.pk, obj_proj.tb_proj_nome) for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO')]
        return render(request, 'calc_cabos/ProjectControl.html', context={'all_projects': all_projects})

    def post(self, request):
        return_func = new_proj_project_control(request.POST.get('nome_projeto'))
        if return_func['Obj']:
            register_logs_project_control(return_func['Obj'], 'CRIADO', request.session.get('user_info')['id_user'])
        return JsonResponse({'return': return_func['msg']})


class DeleteProjectCalcCabos(View):

    def delete(self, request, id_proj):
        ObjProj = TbProjeto.objects.get(pk=id_proj)
        ObjProj.tb_proj_status = 'OFF'
        ObjProj.save()
        register_logs_project_control(ObjProj, 'DESATIVADO', request.session.get('user_info')['id_user'])
        return JsonResponse({'return': 'Projeto removido!!'})


class CopyContentProjectCalcCabos(View):

    def get(self, request, id_copy, id_paste):
        ObjProjCopy = TbProjeto.objects.get(pk=id_copy)
        ObjProjPaste = TbProjeto.objects.get(pk=id_paste)
        msg_return = copy_content_proj_project_control(ObjProjCopy, ObjProjPaste)
        register_logs_project_control(ObjProjCopy, 'COPIADO', request.session.get('user_info')['id_user'])
        return JsonResponse({'return': msg_return})

class CreateTableCalcMT(View):

    def get(self, request, id_maneira_instal_mt):
        modo_inst_mt = TbModoInstalacaoMt.objects.get(pk=id_maneira_instal_mt)
        # path = 'calc_cabos/Metodo instalacao MT/'+ modo_inst_mt.tb_mod_inst_mt_path_image + '.png'
        path = 'C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\static\\calc_cabos\\Metodo instalacao MT\\'
        with open(path + modo_inst_mt.tb_mod_inst_mt_path_image + '.png', "rb") as f:
            im_bytes = f.read()
        im_b64 = b64encode(im_bytes).decode("utf8")
        metodo_ref = TbMetodoRefMt.objects.get(tb_met_ref_mt_nome=modo_inst_mt.tb_mod_inst_mt_ref)
        table_tipo_linha = {'ref_espc': metodo_ref.tb_met_ref_mt_unip_espacado,
                            'ref_just': metodo_ref.tb_met_ref_mt_unip_justaposto,
                            'ref_trip': metodo_ref.tb_met_ref_mt_tripolar,
                            'ref_sol': modo_inst_mt.tb_mod_inst_mt_ref,
                            'imagem': im_b64,
                            'desc': modo_inst_mt.tb_mod_inst_mt_desc,
                            'btn_toggle': metodo_ref.tb_met_ref_mt_sol}
        return JsonResponse({'tableMT': table_tipo_linha})

class FindTemperature(View):

    def get(self, request):
        id_cabo = request.GET.get('IDcabo')
        tipo_cabo = TbTipoCabosMt.objects.get(pk=int(id_cabo))
        fator_temp = [(i.pk, i.tb_fat_cort_mt_temperatura) for i in TbFatorCorrecaoTemperaturaMt.objects.filter(
            tb_fat_cort_mt_material_isol=tipo_cabo.tb_tpc_mt_material_isolacao,
            tb_fat_cort_mt_ambiente='ABRIGADO')]

        return JsonResponse({'SelectTemperature': fator_temp})

class CalcCabosMT(View):

    def post(self, request):
        dict = loads(request.POST.get('DictCalcMT'))

        return JsonResponse({'DadosCadastrados': dict})

