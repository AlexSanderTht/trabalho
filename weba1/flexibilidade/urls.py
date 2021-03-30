from django.urls import path, include
from .views import (A1FlexCalc, A1FlexDil, A1FlexLira, A1FlexRigidez, A1FlexVao, A1FlexSup, A1FlexPesquisarSistemas,
                    A1FlexDetalhesSistema, A1FlexMostrarModelo3D, A1FlexUploadModelo, A1FlexEditar, A1FlexAtualizar)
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

urlpatterns = [
    # POSPOSTA 01
    path('app/flexibilidade/calc/', A1FlexCalc, name='a1flex'),
    path('app/flexibilidade/vao/', A1FlexVao, name='flex_vao'),
    path('app/flexibilidade/lira/', A1FlexLira, name='flex_lira'),
    path('app/flexibilidade/rigidez/', A1FlexRigidez, name='flex_rigidez'),
    path('app/flexibilidade/dil/', A1FlexDil, name='flex_dil'),
    path('app/flexibilidade/sup/', A1FlexSup, name='flex_sup'),
    # PROPOSTA 02
    path('app/flexibilidade/editar/<int:sistema_id>/', A1FlexEditar, name='editar'),
    path('app/flexibilidade/atualizar/', A1FlexAtualizar, name='atualizar'),
    # PROPOSTA 03
    path('app/flexibilidade/PesquisarSistemas/', A1FlexPesquisarSistemas, name='PesquisarSistemas'),
    path('app/flexibilidade/PesquisarSistemas/', include(route.urls)),
    path('app/flexibilidade/UploadModelo/', include(route.urls)),
    path('app/flexibilidade/DetalhesSistema/<OS>/<Sistema>/<Rev>/', A1FlexDetalhesSistema, name='DetalhesSistema'),
    path('app/flexibilidade/MostrarModelo3D/<OS>/<Sistema>/<Rev>/', A1FlexMostrarModelo3D, name='MostrarModelo3D'),
    path('app/flexibilidade/UploadModelo/', A1FlexUploadModelo, name='UploadModelo')
]
