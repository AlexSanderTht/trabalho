from django.urls import path, include
from .views import *
from rest_framework import routers
from .api.viewsets import *
# from . import views


route = routers.DefaultRouter()
route.register('RetornarPerson', A1HubRetornarPerson, 'RetornarPerson')
route.register('RetornarTools', A1HubRetornarTools, 'RetornarTools')
route.register('RetornarToolsAccess', A1HubRetornarToolsAccess, 'RetornarToolsAccess')
route.register('RetornarAccess', A1HubRetornarAccess, 'RetornarAccess')


urlpatterns = [
    path('hub_workload/', A1HubWorkload.as_view(), name='a1hub_workload'),
    path('hub_workload/wl', A1HubWorkloadWL.as_view(), name='a1hub_workload_wl'),
    path('hub_dash/', A1HubDash.as_view(), name='a1hub_dash'),
    path('hub_powerbi/', A1HubPowerbi.as_view(), name='a1hub_powerbi'),
    path('controle_usuarios/', A1HubControleAcessoUsuarios.as_view(), name='controle_usuarios'),
    path('controle_usuarios/alter_access', A1HubAlterarControleAcesso.as_view(), name='altera_controle_usuarios'),
    path('controle_usuarios/remove_access', A1HubRemoveControleAcesso.as_view(), name='remove_controle_usuarios'),
    path('controle_usuarios/select_tool_user/', A1HubTodosUsuariosNaFerramenta.as_view(), name='select_tool_user'),
    path('controle_usuarios/remove_all_user_access/', A1HubRemoveTodosAcessos.as_view(), name='remove_all_user_access'),
    path('gerarqr/', A1QrCode.as_view(), name='gerarqr'),
    path('manage_tasks/', GerenciamentoTasks.as_view(), name='manage_tasks'),
    path('TaskHitoric/', TaskHitoric.as_view(), name='task_historic'),
    path('TaskHitoric/download/<slug:task_id>/', TaskHitoricDownload.as_view(), name='task_historic'),
    path('manage_log_firewall/', A1HubManageLogsFirewall.as_view(), name='manage_los_firewall'),
    path('manage_log_firewall/download/<str:name_file>/', A1HubManageLogsFirewallDownload.as_view(), name='manage_los_firewall_download'),
    path('manage_name_tasks/', A1HubNameTasks.as_view(), name='manage_name_tasks'),
    path('manage_name_tasks/insert_or_update/', A1HubInsertOrUpdateNameTasks.as_view(), name='manage_name_tasks'),
    path('download/<slug:task_id>/', DownloadTaskFileView.as_view(), name='download_task_file'),
    path('revoke-task/<str:task_id>/', RevokeAnyTaskView.as_view(), name='revoke_any_task'),

    # path('postDataQrcode', PostQrcode.as_view(), name='postDataQrcode')

    # path('controle_usuarios/', include(route.urls)),
]
