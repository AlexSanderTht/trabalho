from django.urls import path
from .views import *
from weba1.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('listdoc/', ListDoc.as_view(), name='listdoc'),
    path('robodoc/', RoboDoc.as_view(), name='robodoc'),
    path('listdoc_dashboard/', ListDocDash.as_view(), name='listdoc_dashboards'),
    path('robodoc_dashboard/', RobodocDash.as_view(), name='robodoc_dashboards'),
    path('templates_up/', UpTemplate.as_view(), name='a1templates_up'),
    path('templates/env', UpTemplateEnv.as_view(), name='a1templates_up_env'),
    path('templates/', CadTemplates.as_view(), name='a1templates'),
    path('tela_controle_disciplina/', TelaControleDisciplina.as_view(), name='tela_controle'),
    path('tela_controle_os_listdoc/', TelaControleOsListDoc.as_view(), name='tela_controle'),
    path('tela_controle_tipo_item/', TelaControleTipoItem.as_view(), name='tela_controle'),
    path('tela_controle_projetos/', TelaControleProjetos.as_view(), name='tela_controle'),
    #path('templates_plan/', CadTemplatesPlan.as_view(), name='a1templates_plan')
]
