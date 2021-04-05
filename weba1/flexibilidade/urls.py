from django.urls import path, include
from .views import (A1FlexDil, A1FlexLira, A1FlexRigidez, A1FlexVao, A1FlexSup, A1FlexVaso, A1FlexVasoExt, A1FlexDash,
                    A1FlexPesquisarSistemas, A1FlexDetalhesSistema, A1FlexMostrarModelo3D, A1FlexUploadModelo,
                    A1FlexSis, A1FlexAtualizar, A1FlexEditar, A1FlexCtrl)
from rest_framework import routers
from .api_rest.viewsets import *

route = routers.DefaultRouter()
route.register('PesquisarSistema', InfoImportsViewSet, 'A1FLXDjang')
route.register('CheckExistenciaSistema', ProcurarSistemaViewSet, 'A1FLXDjang')
route.register('PesquisarCasosCarga', PesquisarCasosCarga, 'A1FLXDjang')
route.register('RetornarOutputStresses', RetornarOutputStresses, 'A1FLXDjang')
route.register('RetornarOutputDisplacements', RetornarOutputDisplacements, 'A1FLXDjang')
route.register('RetornarOutputRestraints', RetornarOutputRestraints, 'A1FLXDjang')
route.register('RetornarOutputRestraintsSummary', RetornarOutputRestraintsSummary, 'A1FLXDjang')
route.register('RetornarIbelData', RetornarIbelData, 'A1FLXDjang')
route.register('RetornarRigids', RetornarRigids, 'A1FLXDjang')
route.register('RetornarWRC297', RetornarWRC297, 'A1FLXDjang')
route.register('RetornarSifTees', RetornarSifTees, 'A1FLXDjang')
route.register('RetornarSifTeesTypes', RetornarSifTeesTypes, 'A1FLXDjang')
route.register('RetornarUnits', RetornarUnits, 'A1FLXDjang')
route.register('RetornarInputRestraints', RetornarInputRestraints, 'A1FLXDjang')
route.register('RetornarRestraintTypes', RetornarRestraintTypes, 'A1FLXDjang')
route.register('RetornarEXPJoint', RetornarEXPJoint, 'A1FLXDjang')
route.register('RetornarInputHangers', RetornarInputHangers, 'A1FLXDjang')
route.register('RetornarOutputHangers', RetornarOutputHangers, 'A1FLXDjang')
route.register('RetornarInputBends', RetornarInputBends, 'RetornarInputBends')
route.register('RetornarInputDisplacements', RetornarInputDisplacements, 'RetornarInputDisplacements')
route.register('RetornarInputReducers', RetornarInputReducers, 'RetornarInputReducers')
route.register('RetornarNodalCoordinates', RetornarNodalCoordinates, 'RetornarNodalCoordinates')
route.register('RetornarRigids', RetornarRigids, 'RetornarRigids')
route.register('RetornarAdmissiveisMaximos', RetornarAdmissiveisMaximos, 'RetornarAdmissiveisMaximos')

urlpatterns = [
    # POSPOSTA 01
    path('vao/', A1FlexVao.as_view(), name='flex_vao'),
    path('lira/', A1FlexLira.as_view(), name='flex_lira'),
    path('rigidez/', A1FlexRigidez.as_view(), name='flex_rigidez'),
    path('dil/', A1FlexDil.as_view(), name='flex_dil'),
    path('sup/', A1FlexSup.as_view(), name='flex_sup'),
    path('vaso/', A1FlexVaso.as_view(), name='flex_vaso'),
    path('vasoext/', A1FlexVasoExt.as_view(), name='flex_vaso_ext'),
    # PROPOSTA 02
    path('controle/', A1FlexCtrl.as_view(), name='flx_control'),
    path('sistemas/', A1FlexSis.as_view(), name='sistemas'),
    path('editar/<int:sistema_id>/', A1FlexEditar.as_view(), name='editar'),
    path('atualizar/', A1FlexAtualizar.as_view(), name='atualizar'),
    path('flxdash/', A1FlexDash.as_view(), name='flxdash'),
    # PROPOSTA 03
    path('PesquisarSistemas/', A1FlexPesquisarSistemas.as_view(), name='PesquisarSistemas'),
    path('PesquisarSistemas/', include(route.urls)),
    path('UploadModelo/', include(route.urls)),
    path('UploadModelo/', A1FlexUploadModelo.as_view(), name='UploadModelo'),
    path('DetalhesSistema/<OS>/<Sistema>/<Rev>/', A1FlexDetalhesSistema.as_view(), name='DetalhesSistema'),
    path('MostrarModelo3D/<OS>/<Sistema>/<Rev>/', A1FlexMostrarModelo3D.as_view(), name='MostrarModelo3D')
]
