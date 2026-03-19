from django.urls import path
from .views import *

app_name = 'a1control'

urlpatterns = [
    path('', A1ControlIndex.as_view(), name='index'),
    path('parametros/', A1ControlParam.as_view(), name='parametros'),
]
