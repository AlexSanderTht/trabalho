from django.urls import path
from .views import *
from weba1.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('listdoc/', ListDoc.as_view(), name='listdoc'),
    path('robodoc/', RoboDoc.as_view(), name='robodoc'),
    path('robodoc_verified/', VerifiedRoboDoc.as_view(), name='robodoc_verified'),
    path('listdoc_dashboard/', ListDocDash.as_view(), name='listdoc_dashboards'),
    path('robodoc_dashboard/', RobodocDash.as_view(), name='robodoc_dashboards'),
    path('templates_up/', UpTemplate.as_view(), name='a1templates_up'),
    path('templates/env', UpTemplateEnv.as_view(), name='a1templates_up_env'),
    path('template_edit/<int:id_template>/', CadTemplates.as_view(), name='a1templates'),
    path('template_view/<int:id_template>/', TeplateViewer.as_view(), name='a1templates_viewer'),
    path('templates_config/', SelectOsProjeto.as_view(), name='a1templates_config'),
    path('templates_config/<int:id_service_order>/', UpTemplate.as_view(), name='a1templates_config'),
    path('ShowImgInScreen/<int:id_template>/', RequestImgScreen.as_view(), name='show_image'),
    path('templates_config/<int:id_service_order>/request_templates/', RequestTemplates.as_view(), name='request_templates'),
    path('tela_controle_disciplina/', TelaControleDisciplina.as_view(), name='tela_controle_disciplina'),
    path('tela_controle_campos_green/', CamposMapeadosTemplate.as_view(), name='tela_campos_greendocs'),
    path('tela_controle_os_listdoc/', TelaControleOsListDoc.as_view(), name='tela_controle_listdoc'),
    path('tela_controle_tipo_item/', TelaControleTipoItem.as_view(), name='tela_controle_tipo_item'),
    path('tela_controle_requested_docs/', RequestedDocs.as_view(), name='tela_controle_requested_docs'),
    path('tela_controle_docs_requested/<int:id_req_docs>/', DocsInRequestedDocs.as_view(), name='tela_controle_docs_requested'),
    path('observacao_file/<int:id_docs_req>/', GetObsFromDocument.as_view(), name='observacao_file'),
    path('observacao_field/<int:id_docs_req_field>/', SetObsFromField.as_view(), name='observacao_field'),
    path('aprovacao_field/<int:id_docs_req_field>/<int:bool_aprovacao>/', SetAprovacaoReprovacaoField.as_view(), name='set_aprovacao_reprovacao'),
    path('aprovar_documento/<int:id_docs_in_req>/<int:bool_aprovacao>/', SetAprovacaoDocumento.as_view(), name='set_aprovacao_reprovacao_documento'),
    path('aprovar_request/<int:id_req_docs>/<int:bool_aprovacao>/', SetAprovacaoRequisicao.as_view(), name='set_aprovacao_request'),
    path('tela_controle_docs_requested/<int:id_req_docs>/<int:id_docs_req>/', DocVerified.as_view(), name='view_docs_verified'),
    path('tela_controle_docs_requested/<int:id_req_docs>/<int:id_docs_req>/file_view/', FileView.as_view(), name='view_docs_verified'),
    path('tela_controle_docs_requested/<int:id_req_docs>/<int:id_docs_req>/download/', DownloadFiles.as_view(), name='download_docs_verified'),
    path('get_tipo_item/', GetTipoItem.as_view(), name='get_tipo_item'),
    path('tela_controle_projetos/', TelaControleProjetos.as_view(), name='tela_controle_projeto'),
    path('tela_greendocs_id/', IdGreendocs.as_view(), name='tela_controle_greendocs'),
    path('tela_os_projeto/', OsProjeto.as_view(), name='tela_controle_osprojeto'),
    #path('templates_plan/', CadTemplatesPlan.as_view(), name='a1templates_plan')
]
