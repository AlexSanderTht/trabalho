from django.urls import path, include
from .views import a1_flex_lira, a1_flex_dil, a1_flex_rigidez, a1_flex_sup, a1_flex_vao, a1flex_calc, PesquisarSistemas, DetalhesSistema, MostrarModelo3D, UploadModelo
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
    path('', a1flex_calc, name='a1flex'),
    path('vao/', a1_flex_vao, name='flex_vao'),
    path('lira/', a1_flex_lira, name='flex_lira'),
    path('rigidez/', a1_flex_rigidez, name='flex_rigidez'),
    path('dil/', a1_flex_dil, name='flex_dil'),
    path('sup/', a1_flex_sup, name='flex_sup'),
    path('PesquisarSistemas/', PesquisarSistemas, name='PesquisarSistemas'),
    path('PesquisarSistemas/', include(route.urls)),
    path('UploadModelo/', include(route.urls)),
    path('DetalhesSistema/<OS>/<Sistema>/<Rev>/', DetalhesSistema, name='DetalhesSistema'),
    path('MostrarModelo3D/<OS>/<Sistema>/<Rev>/', MostrarModelo3D, name='MostrarModelo3D'),
    path('UploadModelo/', UploadModelo, name='UploadModelo'),

]
