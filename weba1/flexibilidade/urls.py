from django.urls import path, include
from .views import (A1FlexDil, A1FlexLira, A1FlexRigidez, A1FlexVao, A1FlexSup, a1_flex_sup_rep, A1FlexPI, PiViewTabAux,
                    A1FlexVasoExt, A1FlexDash, A1FlexPesquisarSistemas, A1FlexDetalhesSistema, A1FlexMostrarModelo3D,
                    A1FlexUploadModelo, A1FlexAtualizarReq, A1FlexEditar, A1FlexReq, A1FlexPesquisarLinhas,
                    A1FlexRigidezEsf, A1FlexRigidezCil, A1FlexPesquisarSuportes, A1FlexRemoverSistema, A1FlexSisOs,
                    a1_flex_vao_rep, a1_flex_vao_rep_L, a1_flex_lira_rep, a1_flex_rig_cil_rep, a1_flex_rig_esf_rep,
                    a1_flex_dil_rep, avanca_status, A1FlexControleSistemas, DefinicaoSuportes, insert_archive,
                    A1FlexVasoExtVal, A1FlexVasoExtDownloadTemplateInputDados, A1FlexVasoExtDownloadTabelaCalculada, A1FlexVasoExtCalcularTabela, A1FlexP2CadastrarSistemas, A1FlexP2DownloadTemplateCadastroAtividades,A1Flex_AtualizarRemark, A1FlexAlterarSistema,
                    A1FlexAtualizarIdentificacaoSistema, A1FlexAtualizarHorasSistema, A1FlexEditarHorasSistema, A1FlexEditarHorasAtividades, A1FlexAtualizarTecnicoSistema,
                    A1FlexCadastrarArquivoReport, A1FlexExcluirArquivoReport, A1FlexP2DownloadArquivoReport,
                    A1FlexCadastrarArquivoReport3D, A1FlexCriarRequisicao, A1FlexP2DownloadIsometricoSistema,
                    A1FlexP2DownloadCIISistema, A1FlexAtualizarRequisicao, A1FlexComentariosAtendidosRequisicao, A1FlexEmailRequisicao,
                    A1FlexAvancarR0R1, A1FlexControleOSView, A1FlexP2OutrasAtividades, A1FlexP2DownloadArquivoAtividade,
                    A1FlexDetalhesSistemaID, A1FlexArquivoDash, VinculoPDMS, A1FlexControleAdmin)



from rest_framework import routers
from .api_rest.viewsets import *
from django.conf.urls.static import static
from django.conf import settings

# Routes PROPOSTA 03
route = routers.DefaultRouter()
route.register('PesquisarSistema', InfoImportsViewSet, 'PesquisarSistema')
route.register('PesquisarLinha', PesquisarLinha, 'PesquisarLinha')
route.register('PesquisarSuporte', PesquisarSuporte, 'PesquisarSuporte')
route.register('CheckExistenciaSistema', ProcurarSistemaViewSet, 'CheckExistenciaSistema')
route.register('PesquisarCasosCarga', PesquisarCasosCarga, 'PesquisarCasosCarga')
route.register('RetornarOutputStresses', RetornarOutputStresses, 'RetornarOutputStresses')
route.register('RetornarOutputDisplacements', RetornarOutputDisplacements, 'RetornarOutputDisplacements')
route.register('RetornarOutputRestraints', RetornarOutputRestraints, 'RetornarOutputRestraints')
route.register('RetornarOutputRestraintsSummary', RetornarOutputRestraintsSummary, 'RetornarOutputRestraintsSummary')
route.register('RetornarIbelData', RetornarIbelData, 'RetornarIbelData')
route.register('RetornarRigids', RetornarRigids, 'RetornarRigids')
route.register('RetornarWRC297', RetornarWRC297, 'RetornarWRC297')
route.register('RetornarSifTees', RetornarSifTees, 'RetornarSifTees')
route.register('RetornarSifTeesTypes', RetornarSifTeesTypes, 'RetornarSifTeesTypes')
route.register('RetornarUnits', RetornarUnits, 'RetornarUnits')
route.register('RetornarInputRestraints', RetornarInputRestraints, 'RetornarInputRestraints')
route.register('RetornarRestraintTypes', RetornarRestraintTypes, 'RetornarRestraintTypes')
route.register('RetornarEXPJoint', RetornarEXPJoint, 'RetornarEXPJoint')
route.register('RetornarInputHangers', RetornarInputHangers, 'RetornarInputHangers')
route.register('RetornarOutputHangers', RetornarOutputHangers, 'RetornarOutputHangers')
route.register('RetornarInputBends', RetornarInputBends, 'RetornarInputBends')
route.register('RetornarInputDisplacements', RetornarInputDisplacements, 'RetornarInputDisplacements')
route.register('RetornarInputReducers', RetornarInputReducers, 'RetornarInputReducers')
route.register('RetornarNodalCoordinates', RetornarNodalCoordinates, 'RetornarNodalCoordinates')
route.register('RetornarAdmissiveisMaximos', RetornarAdmissiveisMaximos, 'RetornarAdmissiveisMaximos')
route.register('RetornaInfoSuporte', RetornaInfoSuporte, 'RetornaInfoSuporte')
route.register('InfoImportsViewSetPorOS', InfoImportsViewSetPorOS, 'InfoImportsViewSetPorOS')
route.register('InfoImportsAgenda', InfoImportsAgendaViewSet, 'InfoImportsAgenda')
route.register('TbItensTabelaRelatorio', TbItensTabelaRelatorioViewSet, 'TbItensTabelaRelatorio')
route.register('TbItensTabelaRelatorioInfoImports', TbItensTabelaRelatorioInfoImportsViewSet, 'TbItensTabelaRelatorioInfoImports')
route.register('InfoImportsAgendaSetImport', InfoImportsAgendaSetImportViewSet, 'InfoImportsAgendaSetImport')




#PROPOSTA2
route2 = routers.DefaultRouter()
route2.register('P2RetornaFlexUserOSIDOS', P2RetornaFlexUserOSIDOS, 'P2RetornaFlexUserOSIDOS')
route2.register('RetornaPipeFlexPorOS', RetornaPipeFlexPorOS, 'RetornaPipeFlexPorOS')
route2.register('RetornaLinhasOS', RetornaLinhasOS, 'RetornaLinhasOS')
route2.register('RetornaStatus', P2RetornaStatus, 'RetornaStatus')
route2.register('RetornaSistemasOS', RetornaSistemasOS, 'RetornaSistemasOS')
route2.register('RetornaWorkSystemFlexOS', RetornaWorkSystemFlexOS, 'RetornaWorkSystemFlexOS')
route2.register('RetornaSystemFlexTimeOS', RetornaSystemFlexTimeOS, 'RetornaSystemFlexTimeOS')
route2.register('RetornaHourPersonFlexOS', RetornaHourPersonFlexOS, 'RetornaHourPersonFlexOS')
route2.register('RetornaPerson', RetornaPerson, 'RetornaPerson')
route2.register('RetornaPersonTodas', RetornaPersonTodas, 'RetornaPersonTodas')
route2.register('RetornaPipeFlexTime', RetornaPipeFlexTime, 'RetornaPipeFlexTime')
route2.register('RetornaHistoricosOS', P2RetornaHistoricosOS, 'P2RetornaHistoricosOS')
route2.register('RetornaUsuariosFlex', P2RetornaPersonFlex, 'RetornaUsuariosFlex')
route2.register('RetornaUsuariosRequisicao', P2RetornaPersonRequisicao, 'RetornaUsuariosRequisicao')
route2.register('RetornaArquivosReportSistema', RetornaArquivosReportSistema, 'RetornaArquivosReportSistema')
route2.register('TodosInfoImports', RetornaTodosInfoImportsViewSet, 'TodosInfoImportsViewSet')
route2.register('StatusPendencyFlex', RetornaStatusPendencyFlex, 'StatusPendencyFlex')
route2.register('PendencyFlexLogsOS', RetornaPendencyFlexLogsOS, 'PendencyFlexLogsOS')
route2.register('PendencyFlexOS', RetornaPendencyFlexOS, 'PendencyFlexOS')
route2.register('SoStatusFlex', P2RetornaSoStatusFlex, 'SoStatusFlex')
route2.register('ActiveOSFlex', P2RetornaActiveOSFlex, 'ActiveOSFlex')
route2.register('ActiveOSFlexFilt', P2RetornaActiveOSFlexFilt, 'ActiveOSFlexFilt')
route2.register('TodasOS', P2RetornaServiceOrder, 'TodasOS')
route2.register('UsersActOS', P2RetornaFlexUserOS, 'UsersActOS')
route2.register('UsersActOS2', P2RetornaFlexUserOS2, 'UsersActOS2')
route2.register('RetornaStatusActiveOS', P2RetornaStatusOS, 'RetornaStatusActiveOS')

route3 = routers.DefaultRouter()
route3.register('IdentificadorAtividadeFlex', P2IdentificadorAtividadeFlex, 'IdentificadorAtividadeFlex')
route3.register('StatusAtividadeFlex', P2StatusAtividadeFlex, 'StatusAtividadeFlex')
route3.register('AtividadesFlex', P2AtividadesFlex, 'AtividadesFlex')
route3.register('AtividadesFlexControlOS', P2AtividadesFlexControlOS, 'AtividadesFlexControlOS')
route3.register('AtividadesFlexDash', P2AtividadesFlexDash, 'AtividadesFlexDash')
route3.register('ArquivosAtividadeFlex', P2ArquivosAtividadeFlex, 'ArquivosAtividadeFlex')
route3.register('AtividadeFlexHourPerson', P2AtividadeFlexHourPerson, 'AtividadeFlexHourPerson')
route3.register('AtividadeFlexVinculoPorAtividade', P2AtividadeFlexVinculoPorAtividade, 'AtividadeFlexVinculoPorAtividade')
route3.register('AtividadeFlexSistemasR0', P2AtividadeFlexSistemasR0, 'AtividadeFlexSistemasR0')
route3.register('ArquivosAtividadeFlexPorSistema', P2ArquivosAtividadeFlexPorSistema, 'ArquivosAtividadeFlexPorSistema')



urlpatterns = [
    # POSPOSTA 01
    path('vao/', A1FlexVao.as_view(), name='flex_vao'),
    path('vao/report', a1_flex_vao_rep, name='flex_vao_rep'),
    path('vao/vao_l', a1_flex_vao_rep_L, name='flex_vao_rep_l'),
    path('lira/', A1FlexLira.as_view(), name='flex_lira'),
    path('lira/report', a1_flex_lira_rep, name='flex_lira_rep'),
    path('rigidez/', A1FlexRigidez.as_view(), name='flex_rigidez'),
    path('rigidez_cil/', A1FlexRigidezCil.as_view(), name='flex_rigidez_cil'),
    path('rigidez_cil/report', a1_flex_rig_cil_rep, name='flex_rigidez_cil_rep'),
    path('rigidez_esf/', A1FlexRigidezEsf.as_view(), name='flex_rigidez_esf'),
    path('rigidez_esf/report', a1_flex_rig_esf_rep, name='flex_rigidez_esf_rep'),
    path('dil/', A1FlexDil.as_view(), name='flex_dil'),
    path('dil/report', a1_flex_dil_rep, name='flex_dil_rep'),
    path('sup/', A1FlexSup.as_view(), name='flex_sup'),
    path('sup/report', a1_flex_sup_rep, name='flex_sup_rep'),
    path('pi/', A1FlexPI.as_view(), name='flex_vaso'),
    path('pi/resultado/', PiViewSet.as_view(), name='flex_vaso'),
    path('pi/tabelaaux/', PiViewTabAux.as_view(), name='flex_vaso'),
    path('vasoext/', A1FlexVasoExt.as_view(), name='flex_vaso_ext'),
    path('vasoext/resultado/', VasoPressExtViewSet.as_view(), name='flex_vaso_ext'),
    path('vasoext/temperaturas/', VasoPressExtMatTempViewSet.as_view(), name='flex_vaso_ext'),
    path('vasoext/validacao/', VasoPressExtValidacao.as_view(), name='flex_vaso_ext'),
    path('vasoext/tabelaval', A1FlexVasoExtVal.as_view(), name='flex_vaso_ext'),
    path('DownloadTemplateInputDados/', A1FlexVasoExtDownloadTemplateInputDados.as_view(), name='DownloadTemplateInputDados'),
    path('vasoext/CalcularTabela/', A1FlexVasoExtCalcularTabela.as_view(), name='A1FlexVasoExtCalcularTabela'),
    path('vasoext/DownloadTabelaCalculada/', A1FlexVasoExtDownloadTabelaCalculada.as_view(), name='DownloadTabelaCalculada'),
    # PROPOSTA 02
    path('sistemas/api/', include(route3.urls)),
    path('VinculoPDMS/', VinculoPDMS.as_view(), name='VinculoPDMS'),
    path('sistemas/', A1FlexSisOs.as_view(), name='sel_os'),
    path('sistemas/editar/', A1FlexEditar.as_view(), name='editar'),  # Chama por Ajax
    path('sistemas/avancar/', avanca_status, name='avancar_sistema'),
    path('requisicao/', A1FlexReq.as_view(), name='flx_control'),
    path('requisicao/atualizar/', A1FlexAtualizarReq.as_view(), name='atualizar'),  # Chama por Ajax
    path('flxdash/P2RetornaSistemasPorOS/', P2RetornaSistemasPorOS.as_view(), name='P2RetornaSistemasPorOS'),
    path('sistemas/cadastrar/<OS>/', A1FlexP2CadastrarSistemas.as_view(), name='A1FlexP2CadastrarSistemas'),
    path('sistemas/dados/P2RetornaDadosLinha/', P2RetornaDadosLinha.as_view(), name='P2RetornaDadosLinha'),
    path('requisicao/RetornaLinhasSistema/', RetornaLinhasSistema.as_view(), name='flx_control'),
    path('sistemas/AtualizarRemark/', A1Flex_AtualizarRemark.as_view(), name='AtualizarRemark'),  # Chama por Ajax
    path('sistemas/AlterarSistema/', A1FlexAlterarSistema.as_view(), name='AlterarSistema'),  # Chama por Ajax
    path('flxdash/', A1FlexDash.as_view(), name='flxdash'),
    path('flxdashExcel/<NUMOS>/', A1FlexArquivoDash.as_view(), name='flxdashExcel'),
    path('flxdash/', include(route2.urls)),
    path('cadastro/', A1FlexControleSistemas.as_view(), name='cadastrar_sistemas'),
    path('cadastro/insert', insert_archive, name='cadastro_sistemas'),
    path('AtualizarIdentificacao/', A1FlexAtualizarIdentificacaoSistema.as_view(), name='AtualizarIdentificacao'),
    path('AtualizarHoras/', A1FlexAtualizarHorasSistema.as_view(), name='A1FlexAtualizarHorasSistema'),
    path('EditarHoras/', A1FlexEditarHorasSistema.as_view(), name='A1FlexEditarHorasSistema'),
    path('EditarHorasAtividades/', A1FlexEditarHorasAtividades.as_view(), name='A1FlexEditarHorasAtividades'),
    path('AtualizarTecnicoSistema/', A1FlexAtualizarTecnicoSistema.as_view(), name='AtualizarTecnicoSistema'),
    path('CadastrarArquivoReport/', A1FlexCadastrarArquivoReport.as_view(), name='A1FlexCadastrarArquivoReport'),
    path('CadastrarArquivoReport3D/', A1FlexCadastrarArquivoReport3D.as_view(), name='A1FlexCadastrarArquivoReport3D'),
    path('ExcluirArquivoReport/', A1FlexExcluirArquivoReport.as_view(), name='A1FlexExcluirArquivoReport'),
    path('DownloadArquivoReport/<IDArquivo>/', A1FlexP2DownloadArquivoReport.as_view(), name='A1FlexP2DownloadArquivoReport'),
    path('DownloadArquivoAtividade/<IDArquivo>/', A1FlexP2DownloadArquivoAtividade.as_view(), name='A1FlexP2DownloadArquivoAtividade'),
    path('DownloadIsometrico/<IDSistema>/', A1FlexP2DownloadIsometricoSistema.as_view(), name='DownloadIsometrico'),
    path('DownloadCII/<IDSistema>/', A1FlexP2DownloadCIISistema.as_view(), name='DownloadCII'),
    path('CriarRequisicao/', A1FlexCriarRequisicao.as_view(), name='CriarRequisicao'),
    path('AtualizarRequisicao/', A1FlexAtualizarRequisicao.as_view(), name='AtualizarRequisicao'),
    path('A1FlexEmailRequisicao/', A1FlexEmailRequisicao.as_view(), name='A1FlexEmailRequisicao'),
    path('ComentariosAtendidos/', A1FlexComentariosAtendidosRequisicao.as_view(), name='ComentariosAtendidos'),
    path('AvancarR0R1/', A1FlexAvancarR0R1.as_view(), name='AvancarR0R1'),
    path('ControleOS/', A1FlexControleOSView.as_view(), name='ControleOS'),
    path('DownloadTemplateCadastroSistemas/', A1FlexP2DownloadTemplateCadastroAtividades.as_view(), name='DownloadTemplateCadastroSistemas'),
    path('sistemas/outrasativ/<OS>/', A1FlexP2OutrasAtividades.as_view(), name='OutrasAtividades'),
    path('sistemas/admin/<OS>/', A1FlexControleAdmin.as_view(), name='A1FlexControleAdmin'),
    
    # PROPOSTA 03
    path('PesquisarSistemas/', A1FlexPesquisarSistemas.as_view(), name='PesquisarSistemas'),
    path('PesquisarLinhas/', A1FlexPesquisarLinhas.as_view(), name='PesquisarLinhas'),
    path('PesquisarSuportes/', A1FlexPesquisarSuportes.as_view(), name='PesquisarSuportes'),
    path('PesquisarSistemas/', include(route.urls)),
    path('UploadModelo/', A1FlexUploadModelo.as_view(), name='UploadModelo'),
    path('DetalhesSistema/<OS>/<Sistema>/<Rev>/', A1FlexDetalhesSistema.as_view(), name='DetalhesSistema'),
    path('DetalhesSistemaID/<ID>/', A1FlexDetalhesSistemaID.as_view(), name='DetalhesSistema'),
    path('RemoverSistema/<OS>/<Sistema>/<Rev>/', A1FlexRemoverSistema.as_view(), name='RemoverSistema'),
    path('MostrarModelo3D/<OS>/<Sistema>/<Rev>/', A1FlexMostrarModelo3D.as_view(), name='MostrarModelo3D'),
    path('DefinicaoSuportes/', DefinicaoSuportes.as_view(), name='DefinicaoSuportes'),
    path('CasoDeCargaInim/', CasoDeCargaInim.as_view(), name='CasoDeCargaInim'),

    
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)