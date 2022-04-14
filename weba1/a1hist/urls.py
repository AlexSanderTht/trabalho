from django.urls import path, include
from .views import *

urlpatterns = [
    path('histogramas/', A1Histogramas.as_view(), name='a1_histogramas'),
    path('discipline_filtered/', A1HistogramasDisciplina.as_view(), name='filtro_disciplina'),
    path('cadastro_histograma/', A1HistogramasCadastro.as_view(), name='cadastro_histograma')
]