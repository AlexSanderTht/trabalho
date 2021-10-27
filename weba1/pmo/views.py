from django.shortcuts import render
from django.views import View
from .test_datas_excel import A1WaveDatasInit

# Create your views here.

class Index(View):
    """
    Tela de abertura do PMO
    """
    def get(self, request):
        obj = A1WaveDatasInit(r'C:\Users\ramon.peretti\Desktop\pmo')
<<<<<<< HEAD
        obj.open_arch()
        return render(request, 'pmo/index_pmo.html')

class Grafic(View):
    def get(self, request):
        return render(request, 'pmo/grafic_gantt.html')
=======
        obj.open_archs()
        return render(request, 'error.html')
>>>>>>> Feature_A1Ferramentas_a1wave_20210928_funcao_import
