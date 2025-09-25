import os.path

import pandas as pd
from django.http import HttpResponse, JsonResponse, FileResponse
from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .a1ferramentas_a1mat_listas import lst_pri, lst_iso, new_lst_sec, lst_mont
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1tip import tip
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge
from flexibilidade.a1flex_a1sup_flex import A1SupFlex
from a1hub.models import TbPdmsProject, TbTool, TbPerson, TbLocalUser, TbLocalMap, TbToolAccess
from a1hub.utils import save_task_user_id
from weba1.password import host_review
from django.forms.models import model_to_dict
import requests
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .utils import DatasPdms, detect_image, image_to_base64, obj_glpi_machine, register_locals_map
from .pdms_pnc import RegisterTbPdmsRev
#from a1hub.models import RR
from .defines import dir_templates_eng
from engenharia.a1ferramentas_a1mat_listas import cad_new_code
import json
import shutil


class A1MatList(View):
    @verify_user(tool='A1MatList')
    def get(self, request):
        return render(request, 'engenharia/a1mat_list.html')

    @verify_user(tool='A1MatList')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        template = upload(request.FILES.get('file'))
        options = request.POST.get('options')
        rev = int(request.POST.get('revision'))
        eng = request.POST.get('english')
        task = None  # Garante que task está definida
        if options == 'lst_pri':
            task = lst_pri.delay(path, template, rev, eng=eng)
            save_task_user_id(task)
        elif options == 'new_lst_sec':
            task = new_lst_sec.delay(path, template, rev, eng=eng, celery=True)
            save_task_user_id(task)
        elif options == 'lst_iso':
            task = lst_iso.delay(path, template, rev, eng=eng)
            save_task_user_id(task)
        elif options == 'lst_mont':
            task = lst_mont.delay(path, template, rev)
            save_task_user_id(task)
        else:
            return JsonResponse({'error': 'Opção inválida.'}, status=400)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})

class DownloadTemplates(View):
    def get(self, request, name_file):
        dir_file = os.path.join(dir_templates_eng, f'{name_file}.xlsx')
        file = open(dir_file, 'rb')
        return FileResponse(file, content_type='application/zip')


class A1List(View):
    @verify_user(tool='A1Listas')
    def get(self, request):
        return render(request, 'engenharia/a1list.html')

    @verify_user(tool='A1Listas')
    def post(self, request):
        file1 = upload(request.FILES.get('template'))
        file2 = upload(request.FILES.get('query'))
        tipo_lista = request.POST.get('options')
        rev = int(request.POST.get('revision'))
        if tipo_lista != 'compras':
            task = gerar_lista.delay(file1, file2, tipo_lista, rev)
            save_task_user_id(task)
        else:
            task = verificar_lista_compra.delay(file1, file2)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class A1Tip(View):
    @verify_user(tool='A1Tip')
    def get(self, request):
        return render(request, 'engenharia/a1tip.html')

    @verify_user(tool='A1Tip')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        template = upload(request.FILES.get('file'))
        rev = int(request.POST.get('options'))
        ext1 = request.POST.get('ext1')
        ext2 = request.POST.get('ext2')
        task = tip.delay(path, rev, ext1=ext1, ext2=ext2, template=template)
        save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class ConvertDocs(View):
    @verify_user(tool='ConvertDocs')
    def get(self, request):
        return render(request, 'engenharia/convertdocs.html')

    @verify_user(tool='ConvertDocs')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        # Opção conforme a entrada do arquivo.
        options = request.POST.get('options')
        if options == 'dxf':
            task = dxf_to_dwg.delay(path)
            save_task_user_id(task)
        elif options == 'dwg':
            task = dwg_to_pdf.delay(path)
            # task = dwg_to_pdf(path)
            save_task_user_id(task)
        elif options == 'pdf':
            task = pdf_merge.delay(path)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class Test(View):
    #@verify_user()
    def get(self, request):
        #args = list()
        #args.append(2)
        #args.append('W 360 x 57,8 kg/m')
        #args.append('AAA-BBB-CCC')
        #args.append(0.00000005)
        #kwargs = [args, ]
        # args = 2
        a = A1SupFlex(2, 'W 360 x 57,8 kg/m', 'AAA-BBB-CCC', 0.00000005)
        b = a.calc_sup_flex()
        return render(request, 'test.html')


class Review(View):
    @verify_user(tool='A1Review')
    def get(self, request):
        userinfo = request.session['user_info']['username']
        list_project = TbPdmsProject.objects.filter(tb_pdms_project_show=True).values('tb_pdms_project_id_so__tb_so_num', 'tb_pdms_project_initials')
        list_os = dict()
        for project in list_project:
            list_os[project['tb_pdms_project_id_so__tb_so_num']] = project['tb_pdms_project_initials']
        return render(request, 'engenharia/review.html', {'list_os': list_os, 'user_info': userinfo,
                                                          'mic_review': host_review})

class ReviewRequest(View):
    def post(self, request, login, path):
        url = host_review + r'/' + login + r'/' + path
        r = requests.post(url)
        if r.status_code == 200 or r.status_code == 201 or r.status_code == 203:
            data = r.json()
            return JsonResponse(data)
        else:
            return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class A1NewCodes(View):
    @verify_user(tool='A1NewCodes')
    def get(self, request):
        return render(request, 'engenharia/a1new_codes.html')

    def post(self, request):
        file = upload(request.FILES.get('fileTXT'))
        cad_new_code(file)
        return JsonResponse({'response': file.split('\\')[-1]})


class A1Recognize(View):
    @verify_user(tool='A1Layout')
    def get(self, request, nivel_piso):
        # Busca imagens salvas
        local_image = rf'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\chairsN{nivel_piso}'
        image_extensions = [".jpg", ".jpeg", ".png"]
        img_save = [image_to_base64(os.path.join(local_image, filename))
                    for filename in os.listdir(local_image)
                    if any(filename.lower().endswith(ext) for ext in image_extensions) ]

        # Busca os colaboradores ativos
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        obj_tool_access = TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id_ldap=request.session.get('user_info')['username'],
                                                      tb_to_ac_id_tool__tb_tool_name='A1Layout')
        type_acess = ''
        if obj_tool_access.exists():
            obj_tool_access = obj_tool_access.first()
            type_acess = obj_tool_access.tb_to_ac_id_acc.tb_acc_name
        # Busca locais necessários
        locais = [model_to_dict(i) for i in TbLocalMap.objects.filter(tb_local_map_level=f'N{nivel_piso}')]

        # Adiciona nova chave com o tipo do usuário
        for i in locais:
            obj_user = TbLocalUser.objects.filter(tb_local_user_id_map=i['tb_local_map_id'])
            if obj_user.exists():
                login_ldap = obj_user.first().tb_local_user_id_per.tb_per_id_ldap
                vec_login_ldap = str(login_ldap).split('.')
                i['tb_local_map_type'] = 'exists'
                i['tb_local_map_user_ldap'] = login_ldap
                i['first_name'] = vec_login_ldap[0]
                i['last_name'] = vec_login_ldap[1] if len(vec_login_ldap) > 1 else ''
            else:
                if i['tb_local_map_reservado'] == 'RESERVADO':
                    i['tb_local_map_type'] = 'reservado'
                elif i['tb_local_map_reservado'] == 'TERCEIRO':
                    i['tb_local_map_type'] = 'terceiro'
                else:
                    i['tb_local_map_type'] = 'new'

        # Dados para preencher cartão de visualização
        total_cards = len(locais)
        total_preenchido = len(TbLocalUser.objects.filter(tb_local_user_id_map__tb_local_map_level=f'N{nivel_piso}')) + len(TbLocalMap.objects.filter(tb_local_map_level=f'N{nivel_piso}', tb_local_map_reservado='TERCEIRO'))
        total_reservado = len(TbLocalMap.objects.filter(tb_local_map_level=f'N{nivel_piso}', tb_local_map_reservado='RESERVADO'))
        total_terceiros = len(TbLocalMap.objects.filter(tb_local_map_level=f'N{nivel_piso}', tb_local_map_reservado='TERCEIRO'))
        total_sem_preencher = total_cards - total_preenchido
        if total_cards == 0:
            percent_preenchido = 0.0
            percent_sem_preencher = 0.0
            percent_reservado = 0.0
            percent_terceiro = 0.0
            int_preenchido = 0
            int_sem_preencher = 0
            int_reservado = 0
            int_terceiro = 0
        else:
            percent_preenchido = round(float((total_preenchido / total_cards)*100), 2)
            percent_sem_preencher = round(float((total_sem_preencher / total_cards)*100), 2)
            percent_reservado = round(float((total_reservado / total_cards)*100), 2)
            percent_terceiro = round(float((total_terceiros / total_cards)*100), 2)
            int_preenchido = int((total_preenchido / total_cards)*100)
            int_sem_preencher = int((total_sem_preencher / total_cards)*100)
            int_reservado = int((total_reservado / total_cards)*100)
            int_terceiro = int((total_terceiros / total_cards)*100)

        # Dicionário de objetos necessários
        context = {'type_acess': type_acess, 'locais': locais, 'img_save': img_save, 'users': users,
                   'total_preenchido': total_preenchido, 'total_sem_preencher': total_sem_preencher,
                   'percent_preenchido': percent_preenchido, 'percent_sem_preencher': percent_sem_preencher, 'piso': nivel_piso,
                    'percent_reservado': percent_reservado, 'percent_terceiro': percent_terceiro, 'total_reservado': total_reservado,
                   'total_terceiro': total_terceiros, 'int_preenchido': int_preenchido, 'int_sem_preencher': int_sem_preencher,
                   'int_reservado': int_reservado, 'int_terceiro': int_terceiro}

        return render(request, 'engenharia/a1recognize.html', context=context)

    def post(self, request, nivel_piso):
        # Caminho da imagem dropado e limiar
        file = request.FILES
        limiar = float(request.POST.get('Limiar'))
        file['level_select'] = request.POST.get('level_select')

        # Busca imagem principal
        main_image = rf'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\{nivel_piso}.png'

        # Faz a previsão com base no limiar e retorna a imagem base64
        response = detect_image(file, main_image, limiar, nivel_piso)

        return JsonResponse({'response': response['base64']})


class A1RecognizeFindImages(View):
    def get(self, request):
        # Pega o projeto selecionado
        request_image = request.GET.get('project')

        # Busca imagens salvas
        local_image = r'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\chairsN' + request_image
        image_extensions = [".jpg", ".jpeg", ".png"]
        img_save = [image_to_base64(os.path.join(local_image, filename))
                    for filename in os.listdir(local_image)
                    if any(filename.lower().endswith(ext) for ext in image_extensions)]
        return JsonResponse({'response': img_save})

    def post(self, request):
        # Pega o nível selecionado
        level_select = 'N' + request.POST.get('level')

        # Busca locais necessários
        locais = [model_to_dict(i) for i in TbLocalMap.objects.filter(tb_local_map_level=level_select)]

        # Adiciona nova chave com o tipo do usuário
        for i in locais:
            obj_user = TbLocalUser.objects.filter(tb_local_user_id_map=i['tb_local_map_id'])
            if obj_user.exists():
                i['tb_local_map_type'] = 'exists'
                i['tb_local_map_user_ldap'] = obj_user.first().tb_local_user_id_per.tb_per_id_ldap
            else:
                i['tb_local_map_type'] = 'new'

        # Dados para preencher cartão de visualização
        total_cards = len(locais)
        total_preenchido = len(TbLocalUser.objects.filter(tb_local_user_id_map__tb_local_map_level=level_select))
        total_sem_preencher = total_cards - total_preenchido
        if total_cards == 0:
            percent_preenchido = 0
            percent_sem_preencher = 0
        else:
            percent_preenchido = int((total_preenchido / total_cards) * 100)
            percent_sem_preencher = int((total_sem_preencher / total_cards) * 100)

        # Armazena em dicionário as informações auxiliares
        info_aux = {'total_preenchido': total_preenchido, 'total_sem_preencher': total_sem_preencher,
                    'percent_preenchido': percent_preenchido, 'percent_sem_preencher': percent_sem_preencher}

        # Dicionário de objetos necessários

        return JsonResponse({'response': locais, 'info_aux':info_aux})


class A1RecognizeSaveNewCardManual(View):
    def get(self, request, nivel_piso):
        try:
            # Pega o user selecionado
            dict_request = json.loads(request.GET.get('dict_request'))

            # Busca último registro de localização e contador
            obj_map = TbLocalMap.objects.filter(
                tb_local_map_level='N' + str(nivel_piso)).order_by('-tb_local_map_count').last()
            dict_request['contador'] = (obj_map.tb_local_map_count + 1) if obj_map else 1

            # Cria estrutura necessária para registro
            new_card = [dict_request]

            # Busca e registra nova localização
            register_locals_map(new_card, 'register', nivel_piso)

            # Declara variavel contador
            contador = 1

            # Itera sobre os elementos salvos e atualiza o contador
            for i, local in enumerate(TbLocalMap.objects.filter(tb_local_map_level='N' + str(nivel_piso)).order_by('tb_local_map_count', 'tb_local_map_pos_y', 'tb_local_map_pos_x')):
                contador += 1
                local.tb_local_map_count = contador
                local.save()

            return JsonResponse({'success': 'Nova localização registrada com sucesso!'})
        except Exception as e:
            return JsonResponse({'error': f"Falha ao cadastrar localização. Erro: {str(e)}"})


class ReservaTerceiro(View):
    def get(self, request, numb_local):
        try:
            local_map = TbLocalMap.objects.filter(tb_local_map_count=numb_local)
            reserva_terceiro = request.GET.get('type_reserva')
            for obj in local_map:
                if reserva_terceiro == 'TERCEIRO':
                    obj.tb_local_map_reservado = 'TERCEIRO'
                elif reserva_terceiro == 'RESERVADO':
                    obj.tb_local_map_reservado = 'RESERVADO'
                else:
                    obj.tb_local_map_reservado = None
                obj.save()
            return JsonResponse({'response': 'Nova localização registrada com sucesso!'})
        except Exception as e:
            return JsonResponse({'response': f"Falha ao cadastrar localização. Erro: {str(e)}"})


class A1RecognizeSaveLocal(View):
    def get(self, request, nivel_piso):
        # Pega o user selecionado
        request_user = request.GET.get('user')

        # Busca maquinas associadas
        machine_glpi = obj_glpi_machine(request_user)
        machine_glpi = ', '.join(machine_glpi.iloc[:, 1].astype(str))

        return JsonResponse({'response': machine_glpi})

    def post(self, request, nivel_piso):
        # Pega a imagem e o dicionário de elementos
        request_image = upload(request.FILES.get('image_user'))
        request = json.loads(request.POST.get('dict_values'))
        image_upload = f"{request['select_new_user']}.jpg" if request_image != 0 else None

        # Busca o mapa de localização
        tb_local_map = TbLocalMap.objects.filter(tb_local_map_count=request['card_new_user'],
                                                 tb_local_map_level='N' + str(nivel_piso))[0]

        # Busca person selecionada
        tb_person = TbPerson.objects.get(tb_per_id_cg=request['select_new_user'])

        # Busca o usuário com base na localização
        status_ = 'registrado'
        obj_user = TbLocalUser.objects.filter(tb_local_user_id_map=tb_local_map)

        # Busca se o usuário ja esta cadastrado e remove do local anterior
        obj_user_exists = TbLocalUser.objects.filter(tb_local_user_id_per=tb_person)
        if obj_user_exists.exists():
            # Busca todas as imagens
            files = [rf"\\carvalho.a1.ind.br\ti\imagesUsers\{i.tb_local_user_image}" for i in obj_user_exists]
            for file_path in files:
                if os.path.exists(file_path):
                    os.remove(file_path)
            obj_user_exists.delete()

        # Certifica se há uma imagem para salvar
        if request_image:
            # Caminho completo do arquivo no sistema de arquivos
            caminho_destino = os.path.join(r'\\carvalho.a1.ind.br\ti\imagesUsers', f"{request['select_new_user']}.jpg")
            shutil.copyfile(request_image, caminho_destino)

        # Verifica se o objeto existe
        if obj_user.exists():
            obj_user = obj_user[0]
            obj_user.tb_local_user_id_per = tb_person
            obj_user.tb_local_user_computer = request['input_machine_new_user']
            obj_user.tb_local_user_status = request['select_status_new_user']
            obj_user.tb_local_user_id_map.tb_local_map_count = request['card_new_user']
            obj_user.tb_local_user_image = image_upload
            status_ = 'atualizado'

        else:
            obj_user = TbLocalUser(tb_local_user_id_per=tb_person,
                                   tb_local_user_computer=request['input_machine_new_user'],
                                   tb_local_user_status=request['select_status_new_user'],
                                   tb_local_user_image=image_upload,
                                   tb_local_user_id_map=tb_local_map)
        obj_user.save()

        return JsonResponse({'result': f'Usuário ({tb_person.tb_per_id_ldap}) {status_} com sucesso!'})


class A1RecognizeDeleteOrFind(View):

    def get(self, request, nivel_piso):
        # Pega o dicionário de elementos
        request = json.loads(request.GET.get('dict_values'))

        # Busca o mapa de localização
        tb_local_map = TbLocalMap.objects.filter(tb_local_map_count=request['card_new_user'],
                                                 tb_local_map_level='N' + str(nivel_piso))[0]

        # Busca o usuário com base na localização
        obj_user = TbLocalUser.objects.filter(tb_local_user_id_map=tb_local_map)

        # Verifica de o objeto existe
        if obj_user.exists():
            obj_user = obj_user[0]
            tb_per = obj_user.tb_local_user_id_per
            obj_user = model_to_dict(obj_user)
            obj_user['tb_per_id_ldap'] = tb_per.tb_per_id_ldap
            obj_user['tb_local_user_id_per'] = tb_per.tb_per_id_cg
            try:
                if obj_user['tb_local_user_image']:
                    obj_user['tb_local_user_image'] = image_to_base64(rf"\\carvalho.a1.ind.br\ti\imagesUsers\{obj_user['tb_local_user_image']}")
                else:
                    obj_user['tb_local_user_image'] = image_to_base64(r'\\carvalho.a1.ind.br\ti\imagesUsers\user.png')
            except:
                obj_user['tb_local_user_image'] = image_to_base64(r'\\carvalho.a1.ind.br\ti\imagesUsers\user.png')
        else:
            obj_user = {}

        return JsonResponse({'response': obj_user})

    def post(self, request, nivel_piso):
        # Pega o id do elemento e ação
        element = request.POST.get('element')
        action = request.POST.get('action')

        # Busca o objeto no banco e deleta
        obj_position = TbLocalMap.objects.filter(tb_local_map_count=element)

        # Verifica se a posição existe e tipo de ação
        if obj_position.exists():
            if action != 'delete':
                obj_position = TbLocalUser.objects.filter(tb_local_user_id_map=obj_position.first())
                if obj_position.exists():
                    # Busca todas as imagens
                    files = [rf"\\carvalho.a1.ind.br\ti\imagesUsers\{i.tb_local_user_image}" for i in obj_position]
                    for file_path in files:
                        if os.path.exists(file_path):
                            os.remove(file_path)
                    obj_position.delete()
            else:
                obj_position = obj_position[0]
                obj_position.delete()

            # Declara variavel contador
            contador = 1

            # Itera sobre os elementos salvos e atualiza o contador
            for i, local in enumerate(TbLocalMap.objects.all().order_by('tb_local_map_count', 'tb_local_map_pos_y', 'tb_local_map_pos_x')):
                contador += 1
                local.tb_local_map_count = contador
                local.save()

            # Ajusta a string ação
            action = 'deletado' if action == 'delete' else 'desassociado'

            return JsonResponse({'success': f'Objeto {action} com sucesso!'})
        else:
            return JsonResponse({'error': 'Objeto não encontrado!'})

