from django.http import HttpResponse
from django.shortcuts import render

from ..a1hub.views import verify_user
from .a1flex_a1dim_lira import task_calc_vao
from .a1flex_a1vao import task_flex_vao
from .a1flex_a1dil_term import task_calc_dil
from .a1flex_a1rigidez import task_rig_cil, task_rig_esf
from .a1flex_a1sup_flex import task_sup_flex

from django.shortcuts import render
from django.http import HttpResponse
from .forms import UploadForm
from .converterMDB import Converter, Limpar_E_Converter_BD
from ..a1hub.models import Infoimports
from django import forms
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.views import View


# Create your views here.
class ListaSistemas(View):
    def get(self, request):
        dadosler = Infoimports.objects.order_by('sistema')
        InfoImpDict = {'InfoImports_records': dadosler}
        return render(request, 'LerDadosDB/LerDadosDB.html', context=InfoImpDict)


class PesquisarSistemas(View):
    def get(self, request):
        dadosler = Infoimports.objects.order_by('sistema')
        InfoImpDict = {'InfoImports_records': dadosler}
        return render(request, 'LerDadosDB/PesquisarSistema.html', context=InfoImpDict)


class DetalhesSistema(View):
    def get(self, request, OS=None, Sistema=None, Rev=None):
        infoImp = Infoimports()
        infoImp.os = OS
        infoImp.sistema = Sistema
        infoImp.revisão = Rev
        InfoImpDict = {'InfoImports_records': infoImp}
        return render(request, 'LerDadosDB/DetalhesSistema.html', context=InfoImpDict)


class MostrarModelo3D(View):
    def get(self, request, OS=None, Sistema=None, Rev=None):
        infoImp = Infoimports()
        infoImp.os = OS
        infoImp.sistema = Sistema
        infoImp.revisão = Rev
        InfoImpDict = {'InfoImports_records': infoImp}
        return render(request, 'LerDadosDB/MostrarModelo3D.html', context=InfoImpDict)


def ConfirmacaoUploadModelo(request):
    form = UploadForm(request.POST)
    if request.method == 'POST':
        if request.is_ajax() or request.method == 'POST':
            if form.is_valid():
                print(form.cleaned_data["substituir"])
                return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})
            else:
                form = UploadForm()
                return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})

    return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})


def UploadModelo(request):
    task_id = 0
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.is_ajax() or request.method == 'POST':
        if form.is_valid():
            # (0)Recebe os dados de uma primeira tentativa e verifica se já existe no banco de dados
            if (Infoimports.objects.all().filter(os=form.cleaned_data['os']).filter(
                    sistema=form.cleaned_data['sistema']).filter(revisão=form.cleaned_data['revisao']).count() > 0):
                print("c")
                # (0)Já existe, o que fazer? enviar um form para pegar o valor de substituir
                Substituir = form.cleaned_data['substituir']
                print("Já existe, Substituir? " + Substituir)
                if (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile)==False):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                    print("d")
                    form.fields['os'].widget = forms.HiddenInput()
                    form.fields['sistema'].widget = forms.HiddenInput()
                    form.fields['revisao'].widget = forms.HiddenInput()

                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})
                elif (Substituir == "Não"):  # (2)Retornar nova janela, não altera nada
                    print("e")
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})
                elif (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile)):
                    form.save()
                    Substituir = form.cleaned_data['substituir']
                    if (Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                        print("d1")
                        TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                          form.cleaned_data['revisao'],
                                                          form.files['image'].name)
                        task_id = TSK.task_id
                        form.save()
                    else:
                        TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'], form.cleaned_data['revisao'],
                                  form.files['image'].name, )
                        task_id = TSK.task_id
                        return render(request, 'LerDadosDB/UploadModeloCompleto.html',
                                      {'form': form, 'task_id': task_id})
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModeloCompleto.html', {'form': form, 'task_id': task_id })
                else:  # (1)Enviando form para pegar o valor de substituir, dizendo que já existe BD com os dados informados
                    print("f")
                    form = UploadForm(request.POST or None, request.FILES or None)
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form,
                                                                            'erro': 'Já existe um modelo carregado com essas informações, deseja substituir?'})
            else:
                if isinstance(form.cleaned_data['image'], TemporaryUploadedFile):
                    print("b")
                    # print(form.cleaned_data['os'])
                    # print(form.cleaned_data['sistema'])
                    # print(form.cleaned_data['revisao'])
                    # print( form.files['image'].name)
                    form.save()
                    Substituir = form.cleaned_data['substituir']
                    if (Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                        print("d2")
                        TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                          form.cleaned_data['revisao'],
                                                          form.files['image'].name)
                        task_id = TSK.task_id
                        print("TID:" + task_id)
                        print(task_id)
                        form.save()

                    else:
                        TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                              form.cleaned_data['revisao'],
                                              form.files['image'].name, )
                        task_id = TSK.task_id
                        return render(request, 'LerDadosDB/UploadModeloCompleto.html',
                                      {'form': form, 'task_id': task_id})
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()

                else:
                    form.fields['os'].widget = forms.HiddenInput()
                    form.fields['sistema'].widget = forms.HiddenInput()
                    form.fields['revisao'].widget = forms.HiddenInput()
                    print("a")

                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form, 'task_id': task_id})



                # return JsonResponse({'message': 'Arquivo carregado'})

    form.fields['image'].widget = forms.HiddenInput()
    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})


# Create your views here.
def ListaSistemas(request):
    dadosler = Infoimports.objects.order_by('sistema')
    InfoImpDict = {'InfoImports_records': dadosler}
    return render(request, 'LerDadosDB/LerDadosDB.html', context=InfoImpDict)


def PesquisarSistemas(request):
    dadosler = Infoimports.objects.order_by('sistema')
    InfoImpDict = {'InfoImports_records': dadosler}
    return render(request, 'LerDadosDB/PesquisarSistema.html', context=InfoImpDict)


def home(request):
    return render(request, 'base.html')


def DetalhesSistema(request, OS=None, Sistema=None, Rev=None):
    infoImp = Infoimports()
    infoImp.os = OS
    infoImp.sistema = Sistema
    infoImp.revisão = Rev
    InfoImpDict = {'InfoImports_records': infoImp}
    return render(request, 'LerDadosDB/DetalhesSistema.html', context=InfoImpDict)


def MostrarModelo3D(request, OS=None, Sistema=None, Rev=None):
    infoImp = Infoimports()
    infoImp.os = OS
    infoImp.sistema = Sistema
    infoImp.revisão = Rev
    InfoImpDict = {'InfoImports_records': infoImp}
    return render(request, 'LerDadosDB/MostrarModelo3D.html', context=InfoImpDict)


def ConfirmacaoUploadModelo(request):
    form = UploadForm(request.POST)
    if request.method == 'POST':
        if request.is_ajax() or request.method == 'POST':
            if form.is_valid():
                print(form.cleaned_data["substituir"])
                return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})
            else:
                form = UploadForm()
                return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})

    return render(request, 'LerDadosDB/ConfirmacaoUploadModelo.html', {'form': form})


def UploadModelo(request):
    task_id = 0
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.is_ajax() or request.method == 'POST':
        if form.is_valid():
            # (0)Recebe os dados de uma primeira tentativa e verifica se já existe no banco de dados
            if (Infoimports.objects.all().filter(os=form.cleaned_data['os']).filter(
                    sistema=form.cleaned_data['sistema']).filter(revisão=form.cleaned_data['revisao']).count() > 0):
                print("c")
                # (0)Já existe, o que fazer? enviar um form para pegar o valor de substituir
                Substituir = form.cleaned_data['substituir']
                print("Já existe, Substituir? " + Substituir)
                if (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile)==False):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                    print("d")
                    form.fields['os'].widget = forms.HiddenInput()
                    form.fields['sistema'].widget = forms.HiddenInput()
                    form.fields['revisao'].widget = forms.HiddenInput()

                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})
                elif (Substituir == "Não"):  # (2)Retornar nova janela, não altera nada
                    print("e")
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})
                elif (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile)):
                    form.save()
                    Substituir = form.cleaned_data['substituir']
                    if (Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                        print("d1")
                        TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                          form.cleaned_data['revisao'],
                                                          form.files['image'].name)
                        task_id = TSK.task_id
                        form.save()
                    else:
                        TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'], form.cleaned_data['revisao'],
                                  form.files['image'].name, )
                        task_id = TSK.task_id
                        return render(request, 'LerDadosDB/UploadModeloCompleto.html',
                                      {'form': form, 'task_id': task_id})
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModeloCompleto.html', {'form': form, 'task_id': task_id })
                else:  # (1)Enviando form para pegar o valor de substituir, dizendo que já existe BD com os dados informados
                    print("f")
                    form = UploadForm(request.POST or None, request.FILES or None)
                    form.fields['image'].widget = forms.HiddenInput()
                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form,
                                                                            'erro': 'Já existe um modelo carregado com essas informações, deseja substituir?'})
            else:
                if isinstance(form.cleaned_data['image'], TemporaryUploadedFile):
                    print("b")
                    # print(form.cleaned_data['os'])
                    # print(form.cleaned_data['sistema'])
                    # print(form.cleaned_data['revisao'])
                    # print( form.files['image'].name)
                    form.save()
                    Substituir = form.cleaned_data['substituir']
                    if (Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                        print("d2")
                        TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                          form.cleaned_data['revisao'],
                                                          form.files['image'].name)
                        task_id = TSK.task_id
                        print("TID:" + task_id)
                        print(task_id)
                        form.save()

                    else:
                        TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                              form.cleaned_data['revisao'],
                                              form.files['image'].name, )
                        task_id = TSK.task_id
                        return render(request, 'LerDadosDB/UploadModeloCompleto.html',
                                      {'form': form, 'task_id': task_id})
                    form = UploadForm()
                    form.fields['image'].widget = forms.HiddenInput()

                else:
                    form.fields['os'].widget = forms.HiddenInput()
                    form.fields['sistema'].widget = forms.HiddenInput()
                    form.fields['revisao'].widget = forms.HiddenInput()
                    print("a")

                    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form, 'task_id': task_id})



                # return JsonResponse({'message': 'Arquivo carregado'})

    form.fields['image'].widget = forms.HiddenInput()
    return render(request, 'LerDadosDB/UploadModelo.html', {'form': form})


# Create your models here.
def a1flex_calc(requests):  # Interface principal do portal de cálculos do a1flex
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_vao(requests):  # Item 02 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':

            result = task_flex_vao()

            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_lira(requests):  # Item 01 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        # Lista de inputs
        list_diametro = [2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 26, 28, 30, 32]
        list_mat = ["AÇO CARBONO", "AÇO INOX (304, 305, 316, 317, 321, 347, 348)", "AÇO INOX (309, 310, 315, XM-19)",
                    "TITÂNIO", "BAIXA LIGA"]
        list_sch = ["STD", "XS", "XXS", "5S", "10", "10S", "20", "20S", "30", "40", "40S", "60", "80", "100", "120",
                    "160"]
        list_fluido = ["Líquido (1 g/cm^3)", "Gás (0 g/cm^3)"]
        dict_input = {'diametros': list_diametro, 'materiais': list_mat, 'schs': list_sch, 'fluidos': list_fluido}

        if requests.method == 'POST':
            diametrot = requests.POST.get('diam')  # Recebe o diâmetro inserido pelo usuário
            temperaturat = requests.POST.get('temp')  # Recebe a temperatura informada pelo usuário
            materialt = requests.POST.get('mat')  # Recebe o material do tubo
            comprimentot = requests.POST.get('comp')  # Recebe o comprimento da tubulação
            schet = requests.POST.get('sch')  # Spec. de schedule (espessura) do tubo
            denst = requests.POST.get('dens')  # Desnidade do fluído transportado
            dict_rep = task_calc_vao(diametrot, temperaturat, materialt, comprimentot, schet, denst)  # Resultado

            return render(requests, 'a1flex/a1flex.html', {'report': dict_rep, 'dados_input': dict_input})

        return render(requests, 'a1flex/a1flex.html', {'dados_input': dict_input})

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_rigidez(requests):  # Item 03 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_dil(requests):  # Item 04 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):
        # lista de materiais que podem ser escolhidos
        list_mat = ['AÇO CARBONO', 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)', 'AÇO INOX (309, 310, 315, XM-19)',
                    'TITÂNIO', 'DUPLEX (S32101, S32304, 32205, 32750)', 'SMO 254', 'A355 gr. P91', 'A335 gr. P11/P22']

        if requests.method == 'POST':
            temp_ambiente = requests.POST.get('temp_amb')  # Recebe a temperatura ambiente inserida pelo usuário
            temp_design = requests.POST.get('temp_design')  # Recebe a temperatura informada pelo usuário
            temp_ope = requests.POST.get('temp_op')  # Recebe o material do tubo
            material = requests.POST.get('material')  # Recebe o comprimento da tubulação
            lx = requests.POST.get('y')  # Spec. de schedule (espessura) do tubo
            ly = requests.POST.get('x')  # Desnidade do fluído transportado
            lz = requests.POST.get('z')  # Recebe a altura do objeto em questão (ou linha)

            report = task_calc_dil(temp_ambiente, temp_design, temp_ope, material, lx, ly, lz)  # Resultado

            return render(requests, 'a1flex/a1flex.html', {'report': report, 'dados_input': list_mat})

        return render(requests, 'a1flex/a1flex.html', {'dados_input': list_mat})

    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_sup(requests):  # Item 05 - Proposta 01 de flexibilidade
    user_info = verify_user(requests)
    if user_info[2] in ('sea', 'gestores', 'flex'):

        if requests.method == 'POST':
            # comprimento, perfil_escolhido, tag_suporte='INSERIR TAG', modulo_elasticidade=210):
            return render(requests, 'a1flex/a1flex.html')

        return render(requests, 'a1flex/a1flex.html')

    return HttpResponse('Sem permissão para utilizar essa ferramenta')
