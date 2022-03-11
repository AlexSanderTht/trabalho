from django.urls import path
from django.conf.urls import url
from .views import A1Gateway, A1GatewayPortaria, GetDataInfo

urlpatterns = [
    path('a1gateway/', A1Gateway.as_view(), name='a1gateway'),
    path('a1gateway/portaria/', A1GatewayPortaria.as_view(), name='portaria'),
    path('GetData/', GetDataInfo.as_view(), name='GetData'),
]
