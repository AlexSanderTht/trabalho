from django.urls import path
from .views import Test, a1_hub_workload, a1_hub_workload_wl, a1_hub_dash, a1_hub_powerbi

urlpatterns = [
    path('test/', Test.as_view(), name='test'),
    path('hub_workload/', a1_hub_workload, name='a1hub_workload'),
    path('hub_worload/wl', a1_hub_workload_wl, name='a1hub_workload_wl'),
    path('hub_dash/', a1_hub_dash, name='a1hub_dash'),
    path('hub_powerbi/', a1_hub_powerbi, name='a1hub_powerbi')
]
|