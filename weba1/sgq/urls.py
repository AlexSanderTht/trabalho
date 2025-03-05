from django.urls import path
from .views import (
    sgqIndex, salvar_requisito, salvar_rnc, obter_id, get_next_rnc_number, upload_evidencia,
    menuSol, relatorio_aberto, menuRel, relatorio_responsavel, responder_relatorio,
    relatorio_pendente, sgqBo, salvar_bo, upload_evidenciaBo, BoVisualizarView,
    finalizar_rnc, relatorio_finalizado, check_file_exists, download_file,
    rnc_list_detail, CriarSolicitacao, ResponderSolicitacao, bo_list_detail, fechar_solicitacao_criar_rnc
)

urlpatterns = [
    path('index/', sgqIndex.as_view(), name='tela_relatorio_nao_conformidade.html'),
    path('bo/', sgqBo.as_view(), name='tela_relatorio_bo.html'),
    path('sgq/get_filtered_data', sgqIndex.as_view(), name='get_filtered_data'),
    path('index/salvar_requisito/', salvar_requisito, name='salvar_requisito'),
    path('index/salvar_rnc/', salvar_rnc, name='salvar_rnc'),
    path('bo/salvar_bo/', salvar_bo, name='salvar_bo'),
    path('index/obter_id/', obter_id, name='obter_id'),
    path('index/get_next_rnc_number/', get_next_rnc_number, name='get_next_rnc_number'),
    path('index/upload_evidencia/', upload_evidencia, name='upload_evidencia'),
    path('index/menu-solicitante/', menuSol.as_view(), name='menuSgqSol'),
    path('index/menu-responsavel/', menuRel.as_view(), name='menuSgqRel'),
    path('index/relatorio-aberto/<int:rnc_num>/', relatorio_aberto.as_view(), name='relatorio_aberto'),
    path('index/relatorio-responsavel/<int:rnc_num>/', relatorio_responsavel.as_view(), name='relatorio_responsavel'),
    path('index/relatorio-responsavel/<int:rnc_num>/salvar-relatorio/<int:rnc_id>/', responder_relatorio,
         name='responder_relatorio'),
    path('index/relatorio-pendente/<int:rnc_num>/', relatorio_pendente.as_view(), name='relatorio_pendente'),
    path('bo/upload_evidencia/', upload_evidenciaBo, name='upload_evidenciaBo'),
    path('bo/visualizar/<int:bo_num>/', BoVisualizarView.as_view(), name='bo_visualizar'),
    path('finalizar_rnc/<int:rnc_num>/', finalizar_rnc.as_view(), name='finalizar_rnc'),
    path('relatorio_finalizado/<int:rnc_num>/', relatorio_finalizado.as_view(), name='relatorio_finalizado'),
    path('check-file-exists/', check_file_exists, name='check_file_exists'),
    path('download-file/', download_file, name='download_file'),
    path('rnc/explorer/', rnc_list_detail, name='rnc_list_detail'),
    path('bo/explorer/', bo_list_detail, name='bo_list_detail'),
    path('criar_solicitacao/', CriarSolicitacao.as_view(), name='criar_solicitacao'),
    path('responder_solicitacao/<int:solicitacao_id>/', ResponderSolicitacao.as_view(), name='responder_solicitacao'),
    path('fechar-solicitacao/<int:solicitacao_id>/', fechar_solicitacao_criar_rnc, name='fechar_solicitacao'),

]