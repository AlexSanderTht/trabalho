import mimetypes

import pandas as pd
from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .models import *
from eletrica.models import *
from a1hub.utils import return_person_by_login, save_task_user_id
from .utils import *
from .import_calcs import import_calcs_bt, import_calcs_mt, export_calcs_mt, export_calcs_bt, export_cargas_bt, \
    configure_export_resumo_proj, export_cargas_mt
import eletrica.models as md_ele
from django.http import HttpResponse, Http404, JsonResponse, FileResponse
from django_celery_results.models import TaskResult
from json import loads
from .utils import calc_cabos_bt, create_table_f_agrup_nbr, new_proj_project_control, copy_content_proj_project_control, register_logs_project_control, create_dict_front_calc_exists, calc_cabos_mt, create_dict_front_calc_exists_in_mt, convert_excel_file_to_pdf
from .defines import *
from weba1.settings import BASE_DIR
import os
from base64 import b64encode
from PIL import Image
import json
import pandas as pd
from django.db.models import Q



class A1CalcCabos(View):

    @verify_user(tool='A1CalcCabos')
    def get(self, request):
        maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome, i.tb_modo_inst_bt_enterrado) for i in TbModoInstalacaoBt.objects.filter()]
        cabos = [(i.pk, i.tb_tpc_bt_nome_cabo, i.tb_tpc_bt_material_isol) for i in TbTipoCabosBt.objects.all()]
        unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in TbConformacaoCabosUnipolar.objects.all()]
        unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in TbEspacamentoCabos.objects.all()]
        fator_temperatura_ambiente = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='AMBIENTE')]
        fator_temperatura_solo = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='SOLO')]
        # secao_cabos = [(i.pk, i.tb_sec_nc_mm2 if not float.is_integer(i.tb_sec_nc_mm2) else int(i.tb_sec_nc_mm2))for i in TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos)]

        # all_projs = [(obj_proj.pk, obj_proj.tb_proj_nome, obj_proj.tb_proj_ocultar) for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO')]
        return render(request, 'calc_cabos/a1calccabosbt.html', context={'cabos': cabos,
                                                                                      'maneira_instalar': maneira_de_instalar,
                                                                                      'conformacao_unipolar': unipolar_conformacao,
                                                                                      'espacamento_unipolar': unipolar_espacameno,
                                                                                       #'secao_cabos': secao_cabos,
                                                                                      'fator_temperatura_ambiente': fator_temperatura_ambiente,
                                                                                      'fator_temperatura_solo': fator_temperatura_solo})

    @verify_user(tool='A1CalcCabos')
    def post(self, request):
        data = loads(request.POST['data'])
        result = calc_cabos_bt(**data)
        return JsonResponse(result)

#class A1CalcCabos(View):
#
#    @verify_user(tool='A1CalcCabos')
#    def get(self, request):
#        maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome, i.tb_modo_inst_bt_enterrado) for i in TbModoInstalacaoBt.objects.filter()]
#        cabos = [(i.pk, i.tb_tpc_bt_nome_cabo, i.tb_tpc_bt_material_isol) for i in TbTipoCabosBt.objects.all()]
#        unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in TbConformacaoCabosUnipolar.objects.all()]
#        unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in TbEspacamentoCabos.objects.all()]
#        fator_temperatura_ambiente = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='AMBIENTE')]
#        fator_temperatura_solo = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='SOLO')]
#        # secao_cabos = [(i.pk, i.tb_sec_nc_mm2 if not float.is_integer(i.tb_sec_nc_mm2) else int(i.tb_sec_nc_mm2))for i in TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos)]
#
#        # all_projs = [(obj_proj.pk, obj_proj.tb_proj_nome, obj_proj.tb_proj_ocultar) for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO')]
#        return render(request, 'calc_cabos/a1calccabosbt.html', context={'cabos': cabos,
#                                                                                      'maneira_instalar': maneira_de_instalar,
#                                                                                      'conformacao_unipolar': unipolar_conformacao,
#                                                                                      'espacamento_unipolar': unipolar_espacameno,
#                                                                                       #'secao_cabos': secao_cabos,
#                                                                                      'fator_temperatura_ambiente': fator_temperatura_ambiente,
#                                                                                      'fator_temperatura_solo': fator_temperatura_solo})
#
#    @verify_user(tool='A1CalcCabos')
#    def post(self, request):
#        data = loads(request.POST['data'])
#        result = calc_cabos_bt(**data)
#        return JsonResponse(result)


class AllProjectsDataList(View):

    def get(self, request):
        return JsonResponse({'datasReturn': [{'id': obj_proj.pk, 'name': obj_proj.tb_proj_nome} for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO', tb_proj_ocultar='NÃO')]})


class A1CalcCabosMT(View):
    @verify_user(tool='A1CalcCabos')
    def get(self, request):
        modo_instalacao = TbModoInstalacaoMt.objects.all()
        tensao = {i.pk: str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
                  for i in TbTensaoIsolMt.objects.all()}
        tipo_cabo = TbTipoCabosMt.objects.all()
        blindagem = TbBlindagem.objects.all()
        secao_nominal = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos_mt)
        conformacao = TbConformacaoCabosUnipolar.objects.all()
        context = {'ModoInstalacao': modo_instalacao,
                   'TipoCabo': tipo_cabo, 'Tensao': tensao,
                   'SecaoNominal': secao_nominal,
                   'Conformacao': conformacao, 'Blindagem': blindagem}
        return render(request, 'calc_cabos/a1calccabosmt.html', context=context)




class DownloadMemorialCalculo(View):
    def get(self, request, id_file):
        memorial = TbMemorialCalculo.objects.get(pk=id_file).tb_mem_calc_path_file
        f = open(memorial, 'rb')
        return FileResponse(f)


class DownloadTemplateImportCalc(View):

    def get(self, request, nivel_tensao):
        name_file_download = dir_template_import_calc
        if nivel_tensao == 'mt':
            name_file_download = dir_template_import_calc_mt
        file = open(name_file_download, 'rb')
        return FileResponse(file)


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
        all_projects = [((obj_proj.tb_proj_data_criacao - relativedelta(hours=3)).strftime('%d/%m/%Y %H:%M:%S'),
                         obj_proj.pk,
                         obj_proj.tb_proj_nome,
                         obj_proj.tb_proj_ocultar)
                        if obj_proj.tb_proj_data_criacao.strftime('%H:%M') != '00:00' else
                        (obj_proj.tb_proj_data_criacao.strftime('%d/%m/%Y %H:%M:%S'),
                         obj_proj.pk,
                         obj_proj.tb_proj_nome,
                         obj_proj.tb_proj_ocultar)
                        for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO').order_by('-tb_proj_id')]
        columns_config_bt = [col for col in map_fields_with_desc_export_bt]
        columns_config_mt = [col for col in map_fields_with_desc_export_mt]
        return render(request, 'calc_cabos/ProjectControl.html', context={'all_projects': all_projects,
                                                                          'cols_bt': columns_config_bt,
                                                                          'cols_mt': columns_config_mt})

    def post(self, request):
        datas_front = loads(request.POST.get('datasFront'))
        return_func = new_proj_project_control(datas_front['nome_projeto'], datas_front['checkbox_config'],
                                               datas_front['cols_use_bt'], datas_front['cols_use_mt'])
        if return_func['Obj']:
            register_logs_project_control(return_func['Obj'], 'CRIADO', request.session.get('user_info')['id_user'])
        return JsonResponse({'return': return_func['msg']})


class DeleteProjectCalcCabos(View):

    def delete(self, request, id_proj):
        name_proj = ''
        date = datetime.now().strftime('%d-%m-%Y %H-%M-%S')
        ObjProj = TbProjeto.objects.get(pk=id_proj)

        if '_&_' not in ObjProj.tb_proj_nome:
            name_proj += f"{ObjProj.tb_proj_nome}_&_{date}"
        else:
            name_proj = ObjProj.tb_proj_nome.split('_&_')[0] + f"_&_{date}"

        ObjProj.tb_proj_status = 'OFF'
        ObjProj.tb_proj_nome = name_proj
        ObjProj.save()

        register_logs_project_control(ObjProj, 'DESATIVADO', request.session.get('user_info')['id_user'])
        return JsonResponse({'return': 'Projeto ' + ObjProj.tb_proj_nome + ' removido!!'})

    def get(self, request, id_proj):
        new_name_proj = request.GET.get('new_name')
        ObjProj = TbProjeto.objects.get(pk=id_proj)
        msg_return = f'Projeto {ObjProj.tb_proj_nome} alterado para {new_name_proj}'
        error = False
        if new_name_proj != ObjProj.tb_proj_nome:
            search_name_exists = True if TbProjeto.objects.filter(tb_proj_nome=new_name_proj) else False
            if not search_name_exists:
                ObjProj.tb_proj_nome = new_name_proj
                ObjProj.save()
            else:
                msg_return = 'Ja temos um projeto com esse nome!!'
                error = True
        return JsonResponse({'return': msg_return, 'error': error})


class HideProjectCalcCabos(View):

    def post(self, request, id_proj):
        ObjProj = TbProjeto.objects.get(pk=id_proj)
        if ObjProj.tb_proj_ocultar == 'SIM':
            ObjProj.tb_proj_ocultar = 'NÃO'
        else:
            ObjProj.tb_proj_ocultar = 'SIM'
        ObjProj.save()
        return JsonResponse({'return': ''})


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
        if os.environ['A1_HUB_ENV'] == 'dev':
            path = 'C:\\EIA1Project\\htdocs\\eia1ferramentas\\weba1\\static\\calc_cabos\\Metodo instalacao MT\\'
        else:
            path = 'C:\\A1Fer\\htdocs\\a1pro\\weba1\\static\\calc_cabos\\Metodo instalacao MT\\'
        with open(path + modo_inst_mt.tb_mod_inst_mt_path_image + '.png', "rb") as f:
            im_bytes = f.read()
        im_b64 = b64encode(im_bytes).decode("utf8")
        metodo_ref = TbMetodoRefMt.objects.get(tb_met_ref_mt_nome=modo_inst_mt.tb_mod_inst_mt_ref)
        table_fator_resitencia =TbFatorCorrecaoTerraMt.objects.filter(tb_fat_cor_te_mt_ref=modo_inst_mt.tb_mod_inst_mt_ref)
        table_fator_dist =TbFatorCorrecaoTerraDistanciaMt.objects.filter(tb_fat_cor_te_dist_mt_ref=modo_inst_mt.tb_mod_inst_mt_ref)
        table_fator_dist = [(i.tb_fat_cor_te_dist_mt_distancia, i.tb_fat_cor_te_dist_mt_fator) for i in table_fator_dist]
        table_fator_resitencia = [(i.tb_fat_cor_te_mt_resistividade_termica, i.tb_fat_cor_te_mt_fator) for i in table_fator_resitencia]
        tipo_cabo = TbModoTipoCaboMt.objects.get(tb_mod_tc_id_mod_inst_mt=modo_inst_mt)
        table_tipo_linha = {'ref_just': 1 if tipo_cabo.tb_mod_tc_hex & 1 != 0 else 0,
                            'ref_trip': 1 if tipo_cabo.tb_mod_tc_hex & 2 != 0 else 0,
                            'ref_espc': 1 if tipo_cabo.tb_mod_tc_hex & 4 != 0 else 0,
                            'ref_unip': 1 if tipo_cabo.tb_mod_tc_hex & 8 != 0 else 0,
                            'mt_ref': modo_inst_mt.tb_mod_inst_mt_ref,
                            'imagem': im_b64,
                            'desc': modo_inst_mt.tb_mod_inst_mt_desc,
                            'btn_toggle': metodo_ref.tb_met_ref_mt_sol,
                            'fator_terra': table_fator_resitencia,
                            'fator_dist': table_fator_dist,
                            'enterrado': metodo_ref.tb_met_ref_mt_enterrado}
        return JsonResponse({'tableMT': table_tipo_linha})


class FindTemperature(View):

    def get(self, request):
        id_cabo = request.GET.get('IDcabo')
        id_modo_instalacao = request.GET.get('ManeiraInstalar')
        check_sol = loads(request.GET.get('CheckSol'))
        tipo_cabo = TbTipoCabosMt.objects.get(pk=int(id_cabo))
        modo_instalacao = TbModoInstalacaoMt.objects.get(pk=int(id_modo_instalacao))
        metodo_ref = TbMetodoRefMt.objects.filter(tb_met_ref_mt_nome=modo_instalacao.tb_mod_inst_mt_ref)
        metodo_ref = metodo_ref[first_elemet_queryset]
        if metodo_ref.tb_met_ref_mt_sol:
            ambiente_cabo = cabo_exposto if check_sol else cabo_abrigado
        else:
            ambiente_cabo = cabo_enterrado
        fator_temp = [(i.pk, i.tb_fat_cort_mt_temperatura) for i in TbFatorCorrecaoTemperaturaMt.objects.filter(
            tb_fat_cort_mt_material_isol=tipo_cabo.tb_tpc_mt_material_isolacao,
            tb_fat_cort_mt_ambiente=ambiente_cabo)]
        return JsonResponse({'SelectTemperature': fator_temp})


class CalcCabosMT(View):

    def post(self, request):
        dicionario = loads(request.POST.get('DictCalcMT'))
        result_calc = calc_cabos_mt(**dicionario)
        return JsonResponse({'Result': result_calc})


class CalcsInProjBt(View):

    def get(self, request, id_proj):

        ObjProj = TbProjeto.objects.get(pk=id_proj)
        all_calcs = {obj_calc.pk: obj_calc.tb_calculos_id_rs.tb_calc_rs_id_re.tb_calc_re_circuito for obj_calc in TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj)}
        return JsonResponse({'all_calcs': all_calcs})


class DatasCalcInProjBt(View):

    def get(self, request, id_calc):
        ObjCalc = TbCalculos.objects.get(pk=id_calc)
        return JsonResponse({'datas_calc': create_dict_front_calc_exists(ObjCalc.tb_calculos_id_rs.tb_calc_rs_id_re)})

    def post(self, request, id_calc):
        datos_req = request.POST.getlist('result[]')

        try:
            # Percorre cada item da lista
            for id in datos_req:
                ObjCalc = TbCalculos.objects.get(pk=id)
                name_calc = ObjCalc.tb_calculos_id_rs.tb_calc_rs_id_re.tb_calc_re_circuito
                ObjCalc.delete()
                if len(datos_req) == 1:
                    return JsonResponse({'return': f'Calculo <b>{name_calc}</b> removido do projeto', 'icon': 'success'})
            return JsonResponse({'return': '<b>Todos os Cálculo</b> foram removidos do projeto', 'icon': 'success'})
        except Exception as e:
            return JsonResponse({'return': f"Falha ao deletar. Erro: {str(e)}", 'icon': 'error'})


class CalcsInProjMt(View):

    def get(self, request, id_proj):
        ObjProj = TbProjeto.objects.get(pk=id_proj)
        all_calcs = {obj_calc.pk: obj_calc.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito for obj_calc in
                     TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj)}
        return JsonResponse({'all_calcs': all_calcs})


class DatasCalcInProjMt(View):

    def get(self, request, id_calc):
        ObjCalc = TbCalculosMt.objects.get(pk=id_calc)
        return JsonResponse({'datas_calc': create_dict_front_calc_exists_in_mt(
            ObjCalc.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_calc_re_mt)})

    def post(self, request, id_calc):
        datos_req = request.POST.getlist('result[]')

        try:
            # Percorre cada item da lista
            for id in datos_req:
                ObjCalcMt = TbCalculosMt.objects.get(pk=id)
                name_calc = ObjCalcMt.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito
                ObjCalcMt.delete()
                if len(datos_req) == 1:
                    return JsonResponse({'return': f'Calculo <b>{name_calc}</b> removido do projeto', 'icon': 'success'})
            return JsonResponse({'return': '<b>Todos os Cálculo</b> foram removidos do projeto', 'icon': 'success'})
        except Exception as e:
            return JsonResponse({'return': f"Falha ao deletar. Erro: {str(e)}", 'icon': 'error'})


class ImportCalcsBt(View):

    def post(self, request):
        file = upload(request.FILES.get('file_import'))
        id_proj = request.POST.get('id_proj')
        ListObjCalc = TbCalculos.objects.filter(tb_calculos_id_proj=id_proj).delete()
        task = import_calcs_bt.delay(file, id_proj)
        # task = import_calcs_bt(file, id_proj, True)
        save_task_user_id(task)
        return JsonResponse({'id_task': task.id})


class ImportCalcsMt(View):

    def post(self, request):
        file = upload(request.FILES.get('file_import'))
        id_proj = request.POST.get('id_proj')
        ListObjCalc = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=id_proj).delete()
        task = import_calcs_mt.delay(file, id_proj)
        # task = import_calcs_mt(file, id_proj, True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class DownloadFileReturnImport(View):

    def get(self, request, id_task):
        path = TaskResult.objects.get(task_id=id_task).result.replace('"', '')
        file = open(os.path.normpath(path), 'rb')
        return FileResponse(file, content_type='application/zip')


class GeraBookCalculo(View):

    def post(self, request):
        projeto = request.POST['Projeto']
        nivel_tensao = request.POST['NivelTensao']
        ObjProj = TbProjeto.objects.get(pk=projeto)
        capa = upload(request.FILES.get('Capa'))
        list_files = [c.tb_calculos_id_rs.tb_calc_rs_id_memorial_calc.tb_mem_calc_path_file
                   for c in TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj)] if nivel_tensao == 'BT' else \
            [c.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_memorial.tb_mem_calc_path_file for c in
             TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj)]

        task = convert_excel_file_to_pdf.delay(list_files, projeto, capa, nivel_tensao)
        # task = convert_excel_file_to_pdf(list_files, projeto, capa, nivel_tensao, debug=True)
        save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})

    def get(self, request, id_task):
        path = TaskResult.objects.get(task_id=id_task).result.replace('"', '')
        name = path.split('\\')[-1]
        response = HttpResponse(open(os.path.normpath(path), 'rb'), content_type='application/zip')
        response['Content-Disposition'] = f'inline; filename={name}'
        return response


class ExportCalcsMt(View):

    def get(self, request, id_proj):
        task = export_calcs_mt.delay(id_proj)
        #task = export_calcs_mt(id_proj, True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class ExportCalcsBt(View):

    def get(self, request, id_proj):
        task = export_calcs_bt.delay(id_proj)
        # task = export_calcs_bt(id_proj, True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class FillSistema(View):

    def get(self, request):
        tipo_carga = request.GET.get('tipo_carga')
        queryset = TbSistemaLigacao.objects.filter(tb_sis_lig_show_motor=1) if tipo_carga == 'MOTOR' else TbSistemaLigacao.objects.filter(tb_sis_lig_show_ali=1)
        sistemas = [(ObjSistema.pk, ObjSistema.tb_sis_lig_tipo, json.dumps({str(j.pk): str(j.tb_tcl_tipo) for j in TbTipoCaboLigacao.objects.filter(tb_tcl_id_sis_lig=ObjSistema)}).replace('"', "'")) for ObjSistema in queryset]
        return JsonResponse({'sistemas': sistemas})


class ExportCargasBt(View):

    def get(self, request, id_proj):
        task = export_cargas_bt.delay(id_proj)
        # task = export_cargas_bt(id_proj, True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class PrecificarCabos(View):

    def get(self, request):
        secao = {sec.tb_sec_nc_id:str(sec.tb_sec_nc_mm2).replace('.0', '').replace('.', ',') for sec in TbSecaoNominalCabos.objects.all().order_by('tb_sec_nc_id')}
        tipo_cabo = ['UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TRIPOLAR+BL', 'TETRAPOLAR', 'PENTAPOLAR']
        tipo_isol = sorted(set([i.tb_tpc_mt_nome_cabo for i in TbTipoCabosMt.objects.all()] +
                               [i.tb_tpc_bt_nome_cabo for i in TbTipoCabosBt.objects.all()]))
        tensao = {**{id_virtual_cabo_bt: str(i.tb_tpc_bt_isol_mim / 1000) + '/' + str(i.tb_tpc_bt_isol_max / 1000) + ' kV'
                    for i in TbTipoCabosBt.objects.all()},
                    **{i.pk:str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
                      for i in TbTensaoIsolMt.objects.all()}}
        df_prices = pd.DataFrame([((i.tb_calc_cabos_price_data - relativedelta(hours=3)).strftime('%d/%m/%Y %H:%M:%S'),
                                  j.tb_per_name,
                                  i.tb_calc_cabos_price_rev,
                                  str(k.tb_sec_nc_mm2).replace('.0', '').replace('.', ','),
                                  i.tb_calc_cabos_price_tipo_cabo,
                                  tensao_isol,
                                  i.tb_calc_cabos_price_mat_cond,
                                  i.tb_calc_cabos_price_tipo_isol_cond,
                                  i.tb_calc_cabos_price_custo_metro)
                                 for i in TbCalcCabosPrice.objects.all().order_by('-tb_calc_cabos_price_secao', '-tb_calc_cabos_price_rev',
                                                                                  'tb_calc_cabos_price_tipo_cabo', 'tb_calc_cabos_price_cl_isol',
                                                                                  'tb_calc_cabos_price_mat_cond', 'tb_calc_cabos_price_tipo_isol_cond')
                                 for j in TbPerson.objects.filter(tb_per_id=i.tb_calc_cabos_price_id_per)
                                 for k in TbSecaoNominalCabos.objects.filter(tb_sec_nc_id=i.tb_calc_cabos_price_secao)
                                 for key, tensao_isol in tensao.items() if key==i.tb_calc_cabos_price_cl_isol])

        all_prices = df_prices.drop_duplicates(subset=[3, 4, 5, 6, 7], keep='first')
        context = {'Secao_Cabo': secao, 'Tensao': tensao, 'Tipo_Isolação': tipo_isol, 'Tipo_Cabo': tipo_cabo, 'dataframe': all_prices}
        return render(request, 'calc_cabos/PriceCable.html', context=context)

    def post(self, request):
        person = return_person_by_login(request.session['user_info']['id_user'])
        dict_price = json.loads(request.POST.get('DictPrice'))
        response = register_cables_pricing(dict_price, person.pk)
        return JsonResponse({'response': response})

    def delete(self, request):
        id_price_cabos = str(request.body).split('=')[-1].replace("\'", '')
        TbCalcCabosPrice.objects.get(pk=id_price_cabos).delete()
        return JsonResponse({'response': 'Dado Excluido!'})


class CadastrarPlanilha(View):

    def post(self, request):
        person = return_person_by_login(request.session['user_info']['id_user'])
        file = upload(request.FILES.get('filesPriceXlSX'))
        task = plan_register_cables_pricing.delay(file, person.pk)
        #task = plan_register_cables_pricing(file, person.pk, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})

    def get(self, request):
        path = 'C:\\A1fer\\htdocs\\a1ferramentas\\templates\\eletrica\\Template Precificação.xlsx'
        temp_file_xlsx = open(path, 'rb')
        return FileResponse(temp_file_xlsx, content_type='application/xlsx')


class DownloadTabelaDePrecos(View):
    def post(self, request):
        task = download_planilha_excel.delay()
        #task = download_planilha_excel(debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})

    def get(self, request, id_task):
        path = TaskResult.objects.get(task_id=id_task).result.replace('"', '')
        file = open(os.path.normpath(path), 'rb')
        return FileResponse(file, content_type='application/xlsx')


class ColsConfigProj(View):

     def get(self, request, id_proj):
         ObjProj = TbProjeto.objects.get(pk=id_proj)
         ObjConfigExportBt = TbConfigExportResumoBt.objects.get(tb_ce_resumo_id_proj=ObjProj) if TbConfigExportResumoBt.objects.filter(tb_ce_resumo_id_proj=ObjProj) else None
         ObjConfigExportMt = TbConfigExportResumoMt.objects.get(tb_ce_resumo_mt_id_proj=ObjProj) if TbConfigExportResumoMt.objects.filter(tb_ce_resumo_mt_id_proj=ObjProj) else None
         reverse_desc_for_field_bt = {map_fields_with_desc_export_bt[desc]: desc for desc in map_fields_with_desc_export_bt}
         reverse_desc_for_field_mt = {map_fields_with_desc_export_mt[desc]: desc for desc in map_fields_with_desc_export_mt}
         cols_bt = [reverse_desc_for_field_bt[field] for field in ObjConfigExportBt.__dict__ if field in reverse_desc_for_field_bt.keys() if bool(ObjConfigExportBt.__dict__[field])] if ObjConfigExportBt else []
         cols_mt = [reverse_desc_for_field_mt[field] for field in ObjConfigExportMt.__dict__ if field in reverse_desc_for_field_mt.keys() if bool(ObjConfigExportMt.__dict__[field])] if ObjConfigExportMt else []
         checkbox_bt = ObjConfigExportBt.tb_ce_resumo_checkbox if ObjConfigExportBt else None
         checkbox_mt = ObjConfigExportMt.tb_ce_resumo_mt_checkbox if ObjConfigExportMt else None
         return JsonResponse({'cols_bt': cols_bt, 'cols_mt': cols_mt, 'checkbox_bt': checkbox_bt, 'checkbox_mt': checkbox_mt})


     def post(self, request, id_proj):
         cols_selected = json.loads(request.POST.get('cols_selected'))
         last_checkbox_bt = request.POST.get('checkbox_bt')
         last_checkbox_mt = request.POST.get('checkbox_mt')
         configure_export_resumo_proj('BT', cols_selected['cols_bt'], id_proj, last_checkbox_bt)
         configure_export_resumo_proj('MT', cols_selected['cols_mt'], id_proj, last_checkbox_mt)
         return JsonResponse({'return': f'Configurações de exportação aplicadas no projeto {TbProjeto.objects.get(pk=id_proj).tb_proj_nome}'})


class ExportCargasMt(View):

    def get(self, request, id_proj):
        #task = export_cargas_mt(id_proj=id_proj, debug=True)
        task = export_cargas_mt.delay(id_proj=id_proj)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class GeraBookExcel(View):

    def get(self, request):
        projeto = request.GET.get('Projeto')
        bt = request.GET.get('bt')
        task = gera_book_excel.delay(projeto, bt)
        # task = gera_book_excel(projeto, bt, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.id})


class GeraBookExcelDownload(View):

    def get(self, request, id_task):
        ObjTaks = TaskResult.objects.get(task_id=id_task)
        if ObjTaks.status == "SUCCESS":
            dir_file = str(ObjTaks.result).replace(r'"', '')
            with open(dir_file, 'rb') as excel:
                response = HttpResponse(excel.read(), content_type="application/zip")
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(dir_file)
                return response

class DatasCard(View):

    def get(self, request, id_calc):
        ObjCalc = TbCalculos.objects.get(pk=id_calc)
        return JsonResponse({'sec_calc': ObjCalc.tb_calculos_id_rs.tb_calc_rs_sec_nom_cond_fase, 'qnt': ObjCalc.tb_calculos_id_rs.tb_calc_rs_numero_cond_calc, 'criterio': ObjCalc.tb_calculos_id_rs.tb_calc_rs_crit_dimen})

class DatasCardMt(View):
    def get(self, request, id_calc):
        ObjCalc = TbCalculosMt.objects.get(pk=id_calc)
        return JsonResponse({'sec_calc': ObjCalc.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_sec_nom.tb_sec_nc_mm2, 'qnt': ObjCalc.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_num_condutores, 'criterio': ObjCalc.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_criterio})


class DownloadMemorialBt(View):

    def get(self, request, id_calc):
        file = open(TbCalculos.objects.get(pk=id_calc).tb_calculos_id_rs.tb_calc_rs_id_memorial_calc.tb_mem_calc_path_file, 'rb')
        return FileResponse(file, content_type='application/xlsx')


class DownloadMemorialMt(View):

    def get(self, request, id_calc):
        file = open(TbCalculosMt.objects.get(pk=id_calc).tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_memorial.tb_mem_calc_path_file, 'rb')
        return FileResponse(file, content_type='application/xlsx')


class VerifyCircuitoOk(View):

    def get(self, request):
        datas_verify = loads(request.GET.get('datas_verify'))
        error = False
        msg_return = ''
        ObjProj = TbProjeto.objects.get(pk=datas_verify['proj'])
        if datas_verify['method'] == 'update':
            if not datas_verify['id_selected']:
                error = True
                msg_return = 'Para atualizar selecione um cálculo!!'
            else:
                ObjCalc = TbCalculos.objects.get(pk=datas_verify['id_selected'])
                search_if_exists = TbCalculos.objects.filter(Q(tb_calculos_id_proj=ObjProj), ~Q(tb_calculos_id=ObjCalc.pk), Q(tb_calculos_id_rs__tb_calc_rs_id_re__tb_calc_re_circuito=datas_verify['circuito']))
                if search_if_exists:
                    error = True
                    msg_return = 'Circuito ja existente nesse projeto!!'
        else:
            search_if_exists = TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj, tb_calculos_id_rs__tb_calc_rs_id_re__tb_calc_re_circuito=datas_verify['circuito'])
            if search_if_exists:
                error = True
                msg_return = 'Circuito ja existente nesse projeto!!'
        return JsonResponse({'return': {'error': error, 'msg_return': msg_return}})


class VerifyCircuitoMtOk(View):

    def get(self, request):
        datas_verify = loads(request.GET.get('datas_verify'))
        error = False
        msg_return = ''
        ObjProj = TbProjeto.objects.get(pk=datas_verify['proj'])
        if datas_verify['method'] == 'update':
            if not datas_verify['id_selected']:
                error = True
                msg_return = 'Para atualizar selecione um cálculo!!'
            else:
                ObjCalc = TbCalculosMt.objects.get(pk=datas_verify['id_selected'])
                search_if_exists = TbCalculosMt.objects.filter(Q(tb_calculos_mt_id_proj=ObjProj), ~Q(tb_calculos_mt_id=ObjCalc.pk), Q(tb_calculos_mt_id_rs_mt__tb_calc_rs_mt_id_calc_re_mt__tb_calc_re_mt_circuito=datas_verify['circuito']))
                if search_if_exists:
                    error = True
                    msg_return = 'Circuito ja existente nesse projeto!!'
        else:
            search_if_exists = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj, tb_calculos_mt_id_rs_mt__tb_calc_rs_mt_id_calc_re_mt__tb_calc_re_mt_circuito=datas_verify['circuito'])
            if search_if_exists:
                error = True
                msg_return = 'Circuito ja existente nesse projeto!!'
        return JsonResponse({'return': {'error': error, 'msg_return': msg_return}})


class ShowSecaoCobreOuAluminio(View):

    def get(self, request):
        material = request.GET.get('tipo_material')
        secao_cabos = [(i.pk, i.tb_sec_nc_mm2 if not float.is_integer(i.tb_sec_nc_mm2) else int(i.tb_sec_nc_mm2))for i in TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos)]
        secao_cabos_filter = []
        if material == 'COBRE':
            for cabo in secao_cabos:
                if cabo[1] <= 300:
                    secao_cabos_filter.append(cabo)
        else:
            for cabo in secao_cabos:
                if cabo[1] <= 630:
                    secao_cabos_filter.append(cabo)
        return JsonResponse({'sec_material': secao_cabos_filter})

#class A1CalcCabosALL(View):
 #   @verify_user(tool='A1CalcCabos')
  #  def get(self, request):
        #maneira_de_instalar = [(i.pk, i.tb_modo_inst_bt_nome, i.tb_modo_inst_bt_enterrado) for i in TbModoInstalacaoBt.objects.filter()]
        #cabos = [(i.pk, i.tb_tpc_bt_nome_cabo, i.tb_tpc_bt_material_isol) for i in TbTipoCabosBt.objects.all()]
        #unipolar_conformacao = [(i.pk, i.tb_con_ca_uni_nome) for i in TbConformacaoCabosUnipolar.objects.all()]
        #unipolar_espacameno = [(i.pk, i.tb_espa_ca_distancia) for i in TbEspacamentoCabos.objects.all()]
        #fator_temperatura_ambiente = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='AMBIENTE')]
        #fator_temperatura_solo = [(i.pk, i.tb_fat_cort_temperatura, i.tb_fat_cort_material_isol) for i in TbFatorCorrecaoTemperatura.objects.filter(tb_fat_cort_ambiente='SOLO')]
        secao_cabos = [(i.pk, i.tb_sec_nc_mm2 if not float.is_integer(i.tb_sec_nc_mm2) else int(i.tb_sec_nc_mm2))for i in TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos)]

        all_projs = [(obj_proj.pk, obj_proj.tb_proj_nome, obj_proj.tb_proj_ocultar) for obj_proj in TbProjeto.objects.filter(tb_proj_status='ATIVO')]

        #modo_instalacao = TbModoInstalacaoMt.objects.all()
        #tensao = {i.pk: str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
        #          for i in TbTensaoIsolMt.objects.all()}
        #tipo_cabo = TbTipoCabosMt.objects.all()
        #blindagem = TbBlindagem.objects.all()
        #secao_nominal = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos_mt)
        #conformacao = TbConformacaoCabosUnipolar.objects.all()
        #context = {'ModoInstalacao': modo_instalacao,
        #           'TipoCabo': tipo_cabo, 'Tensao': tensao,
        #           'SecaoNominal': secao_nominal,
        #          'Conformacao': conformacao, 'Blindagem': blindagem}
        #return render(request, 'calc_cabos/a1calccabosAll.html', context={'cabos': cabos,
        #                                                                              'maneira_instalar': maneira_de_instalar,
        #                                                                              'conformacao_unipolar': unipolar_conformacao,
        #                                                                              'espacamento_unipolar': unipolar_espacameno,
         #                                                                              #'secao_cabos': secao_cabos,
         #                                                                             'fator_temperatura_ambiente': fator_temperatura_ambiente,
         #                                                                             'fator_temperatura_solo': fator_temperatura_solo,
        #                                                                              'ModoInstalacao': modo_instalacao,
        #                                                                              'TipoCabo': tipo_cabo, 'Tensao': tensao,
        #                                                                              'SecaoNominal': secao_nominal,
        #                                                                              'Conformacao': conformacao, 'Blindagem': blindagem})

   # @verify_user(tool='A1CalcCabos')
   # def post(self, request):
     #   data = loads(request.POST['data'])
      #  result = calc_cabos_bt(**data)
       # return JsonResponse(result)


#class A1CalcCabosMT(View):
 #   @verify_user(tool='A1CalcCabos')
  #  def get(self, request):
        #modo_instalacao = TbModoInstalacaoMt.objects.all()
        #tensao = {i.pk: str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
        #          for i in TbTensaoIsolMt.objects.all()}
        #tipo_cabo = TbTipoCabosMt.objects.all()
        #blindagem = TbBlindagem.objects.all()
        #secao_nominal = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=minima_secao_cabos_mt)
        #conformacao = TbConformacaoCabosUnipolar.objects.all()
        #context = {'ModoInstalacao': modo_instalacao,
        #           'TipoCabo': tipo_cabo, 'Tensao': tensao,
        #           'SecaoNominal': secao_nominal,
        #           'Conformacao': conformacao, 'Blindagem': blindagem}
   #     return render(request, 'calc_cabos/a1calccabosAll.html', context=context)
    

class IntermediarioCalcCabos(View):

    @verify_user(tool='A1Pro')
    def get(self,request):

        template_name =  'calc_cabos\IntermediaCalcCabos.html'



        return render(request,template_name)

