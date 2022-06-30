from django.urls import path, include
from .views import *

app_name = 'a1hist'

urlpatterns = [
    path('histogramas/', A1Histogramas.as_view(), name='a1_histogramas'),
    path('function_filtered/', A1HistogramasFuncao.as_view(), name='filtro_funcao'),
    path('cadastro_histograma/', A1HistogramasCadastro.as_view(), name='cadastro_histograma'),
    path('aprovacao_histograma/', AprovacaoHistogramas.as_view(), name='aprovacao_histograma'),
    path('controle_os/', Controle.as_view(), name='controle_os'),
    path('remove_acesso_os/', RemoveAcessoOS.as_view(), name='remove_acesso_os'),
    path('pesquisa_os/', PesquisaAcessoOS.as_view(), name='pesquisa_os'),
    path('pesquisa_revisao/', PesquisaRevisaoOS.as_view(), name='pesquisa_revisao'),
    path('atualiza_tabela/', AtualizaTabela.as_view(), name='atualiza_tabela'),
    path('revisa_histograma/', RevisionHistograma.as_view(), name='revisa_histograma'),
    path('drop_planilha/', DropFileHistograma.as_view(), name='drop_planilha'),
    path('download_excel_hist/', A1HistogramasDownloadExcel.as_view(), name='download_excel_hist'),
    path('comp_revision/<int:os>/<int:rev>/<str:type_excel>/', RevisionHistograma.as_view(), name='comp_revision'),
    path('datas_download_excel/<int:os>/<int:rev>/<str:type_excel>/', A1HistogramasGetDatasDownloadExcel.as_view(), name='datas_download_excel'),
    path('download_template_excel/', DownloadExcel.as_view(), name='download_template_excel'),
    path('filtra_os/', FiltraOS.as_view(), name='filtra_os')

]