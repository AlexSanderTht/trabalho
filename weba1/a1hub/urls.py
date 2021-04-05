from django.urls import path
from .views import A1HubWorkload, A1HubDash, A1HubPowerbi, A1HubWorkloadWL

urlpatterns = [
    path('hub_workload/', A1HubWorkload.as_view(), name='a1hub_workload'),
    path('hub_workload/wl', A1HubWorkloadWL.as_view(), name='a1hub_workload_wl'),
    path('hub_dash/', A1HubDash.as_view(), name='a1hub_dash'),
    path('hub_powerbi/', A1HubPowerbi.as_view(), name='a1hub_powerbi')
]
