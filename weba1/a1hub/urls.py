from django.urls import path, include
from .views import A1HubWorkload, A1HubDash, A1HubPowerbi, A1HubWorkloadWL,A1HubControleAcessoUsuarios,A1HubAlterarControleAcesso,A1HubRemoveControleAcesso
from rest_framework import routers
from .api.viewsets import *

route = routers.DefaultRouter()
route.register('RetornarPerson', A1HubRetornarPerson, 'A1HUB')
route.register('RetornarTools', A1HubRetornarTools, 'A1HUB')
route.register('RetornarToolsAccess', A1HubRetornarToolsAccess, 'A1HUB')
route.register('RetornarAccess', A1HubRetornarAccess, 'A1HUB')


urlpatterns = [
    path('hub_workload/', A1HubWorkload.as_view(), name='a1hub_workload'),
    path('hub_workload/wl', A1HubWorkloadWL.as_view(), name='a1hub_workload_wl'),
    path('hub_dash/', A1HubDash.as_view(), name='a1hub_dash'),
    path('hub_powerbi/', A1HubPowerbi.as_view(), name='a1hub_powerbi'),
    path('controle_usuarios/', A1HubControleAcessoUsuarios.as_view(), name='controle_usuarios'),
    path('controle_usuarios/alter_access', A1HubAlterarControleAcesso.as_view(), name='altera_controle_usuarios'),
    path('controle_usuarios/remove_access', A1HubRemoveControleAcesso.as_view(), name='remove_controle_usuarios'),
    # path('controle_usuarios/', include(route.urls)),
]
