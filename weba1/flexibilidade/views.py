from django.http import HttpResponse
from django.shortcuts import render

from a1hub.views import verify_user
from .a1flex_a1dim_lira import task_calc_vao
from .a1flex_a1vao import task_flex_vao
from .a1flex_a1dil_term import task_calc_dil
from .a1flex_a1rigidez import task_rig_cil, task_rig_esf
from .a1flex_a1sup_flex import task_sup_flex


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
