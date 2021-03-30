from django.urls import path
from .views import a1_hub_workload, a1_hub_workload_wl, a1_hub_dash, a1_hub_powerbi

urlpatterns = [
    path('/a1hub/hub_workload/', a1_hub_workload, name='a1hub_workload'),
    path('/a1hub/hub_worload/wl', a1_hub_workload_wl, name='a1hub_workload_wl'),
    path('/a1hub/hub_dash/', a1_hub_dash, name='a1hub_dash'),
    path('/a1hub/hub_powerbi/', a1_hub_powerbi, name='a1hub_powerbi')
]
|