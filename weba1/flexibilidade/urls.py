from django.urls import path, include
from .views import (A1FlexDil, A1FlexLira, A1FlexRigidez, A1FlexVao, A1FlexSup, a1_flex_sup_rep, A1FlexVaso,
                    A1FlexVasoExt, A1FlexDash, A1FlexPesquisarSistemas, A1FlexDetalhesSistema, A1FlexMostrarModelo3D,
                    A1FlexUploadModelo, A1FlexAtualizarReq, A1FlexEditar, A1FlexReq, A1FlexPesquisarLinhas,
                    A1FlexRigidezEsf, A1FlexRigidezCil, A1FlexPesquisarSuportes, A1FlexRemoverSistema, A1FlexSisOs,
                    a1_flex_vao_rep, a1_flex_vao_rep_L, a1_flex_lira_rep, a1_flex_rig_cil_rep, a1_flex_rig_esf_rep,
                    a1_flex_dil_rep, avanca_status, A1FlexControleSistemas, DefinicaoSuportes, insert_archive, A1FlexP2CadastrarSistemas, A1FlexP2DownloadTemplateCadastroAtividades)


from rest_framework import routers
from .api_rest.viewsets import *
from django.conf.urls.static import static
from django.conf import settings

# Routes PROPOSTA 03
route = routers.DefaultRouter()
route.register('PesquisarSistema', InfoImportsViewSet, 'flexibilidade')
route.register('PesquisarLinha', PesquisarLinha, 'flexibilidade')
route.register('PesquisarSuporte', PesquisarSuporte, 'flexibilidade')
route.register('CheckExistenciaSistema', ProcurarSistemaViewSet, 'flexibilidade')
route.register('PesquisarCasosCarga', PesquisarCasosCarga, 'flexibilidade')
route.register('RetornarOutputStresses', RetornarOutputStresses, 'flexibilidade')
route.register('RetornarOutputDisplacements', RetornarOutputDisplacements, 'flexibilidade')
route.register('RetornarOutputRestraints', RetornarOutputRestraints, 'flexibilidade')
route.register('RetornarOutputRestraintsSummary', RetornarOutputRestraintsSummary, 'flexibilidade')
route.register('RetornarIbelData', RetornarIbelData, 'flexibilidade')
route.register('RetornarRigids', RetornarRigids, 'flexibilidade')
route.register('RetornarWRC297', RetornarWRC297, 'flexibilidade')
route.register('RetornarSifTees', RetornarSifTees, 'flexibilidade')
route.register('RetornarSifTeesTypes', RetornarSifTeesTypes, 'flexibilidade')
route.register('RetornarUnits', RetornarUnits, 'flexibilidade')
route.register('RetornarInputRestraints', RetornarInputRestraints, 'flexibilidade')
route.register('RetornarRestraintTypes', RetornarRestraintTypes, 'flexibilidade')
route.register('RetornarEXPJoint', RetornarEXPJoint, 'flexibilidade')
route.register('RetornarInputHangers', RetornarInputHangers, 'flexibilidade')
route.register('RetornarOutputHangers', RetornarOutputHangers, 'flexibilidade')
route.register('RetornarInputBends', RetornarInputBends, 'RetornarInputBends')
route.register('RetornarInputDisplacements', RetornarInputDisplacements, 'RetornarInputDisplacements')
route.register('RetornarInputReducers', RetornarInputReducers, 'RetornarInputReducers')
route.register('RetornarNodalCoordinates', RetornarNodalCoordinates, 'RetornarNodalCoordinates')
route.register('RetornarRigids', RetornarRigids, 'RetornarRigids')
route.register('RetornarAdmissiveisMaximos', RetornarAdmissiveisMaximos, 'RetornarAdmissiveisMaximos')
route.register('RetornaInfoSuporte', RetornaInfoSuporte, 'RetornaInfoSuporte')

#PROPOSTA2
route2 = routers.DefaultRouter()
route2.register('RetornaPipeFlexPorOS', RetornaPipeFlexPorOS, 'RetornaPipeFlexPorOS')
route2.register('RetornaLinhasOS', RetornaLinhasOS, 'RetornaLinhasOS')
route2.register('RetornaStatus', P2RetornaStatus, 'RetornaStatus')
route2.register('RetornaSistemasOS', RetornaSistemasOS, 'RetornaSistemasOS')
route2.register('RetornaWorkSystemFlexOS', RetornaWorkSystemFlexOS, 'RetornaWorkSystemFlexOS')
route2.register('RetornaSystemFlexTimeOS', RetornaSystemFlexTimeOS, 'RetornaSystemFlexTimeOS')
route2.register('RetornaHourPersonFlexOS', RetornaHourPersonFlexOS, 'RetornaHourPersonFlexOS')
route2.register('RetornaPerson', RetornaPerson, 'RetornaPerson')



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
    path('vaso/', A1FlexVaso.as_view(), name='flex_vaso'),
    path('vasoext/', A1FlexVasoExt.as_view(), name='flex_vaso_ext'),
    # PROPOSTA 02
    path('sistemas/', A1FlexSisOs.as_view(), name='sel_os'),
    path('sistemas/editar/', A1FlexEditar.as_view(), name='editar'),  # Chama por Ajax
    path('sistemas/avancar/', avanca_status, name='avancar_sistema'),
    path('requisicao/', A1FlexReq.as_view(), name='flx_control'),
    path('requisicao/atualizar/', A1FlexAtualizarReq.as_view(), name='atualizar'),  # Chama por Ajax
    path('flxdash/P2RetornaSistemasPorOS/', P2RetornaSistemasPorOS.as_view(), name='P2RetornaSistemasPorOS'),
    path('sistemas/cadastrar/', A1FlexP2CadastrarSistemas.as_view(), name='A1FlexP2CadastrarSistemas'),
    path('sistemas/cadastrar/P2RetornaDadosLinha/', P2RetornaDadosLinha.as_view(), name='P2RetornaDadosLinha'),
    path('requisicao/RetornaLinhasSistema/', RetornaLinhasSistema.as_view(), name='flx_control'),
    #path('s/', avanca_status, name='avancar_status'),
    path('flxdash/', A1FlexDash.as_view(), name='flxdash'),
    path('flxdash/', include(route2.urls)),
    path('cadastro/', A1FlexControleSistemas.as_view(), name='cadastrar_sistemas'),
    path('cadastro/insert', insert_archive, name='cadastro_sistemas'),
    path('DownloadTemplateCadastroSistemas/', A1FlexP2DownloadTemplateCadastroAtividades.as_view(), name='DownloadTemplateCadastroSistemas'),
    # PROPOSTA 03
    path('PesquisarSistemas/', A1FlexPesquisarSistemas.as_view(), name='PesquisarSistemas'),
    path('PesquisarLinhas/', A1FlexPesquisarLinhas.as_view(), name='PesquisarLinhas'),
    path('PesquisarSuportes/', A1FlexPesquisarSuportes.as_view(), name='PesquisarSuportes'),
    path('PesquisarSistemas/', include(route.urls)),
    path('UploadModelo/', A1FlexUploadModelo.as_view(), name='UploadModelo'),
    path('DetalhesSistema/<OS>/<Sistema>/<Rev>/', A1FlexDetalhesSistema.as_view(), name='DetalhesSistema'),
    path('RemoverSistema/<OS>/<Sistema>/<Rev>/', A1FlexRemoverSistema.as_view(), name='RemoverSistema'),
    path('MostrarModelo3D/<OS>/<Sistema>/<Rev>/', A1FlexMostrarModelo3D.as_view(), name='MostrarModelo3D'),
    path('DefinicaoSuportes/', DefinicaoSuportes.as_view(), name='DefinicaoSuportes'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)