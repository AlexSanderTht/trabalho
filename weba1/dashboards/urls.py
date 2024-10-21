from django.urls import path
from django.conf.urls import url
from .views import A1Gateway, A1GatewayPortaria, GetDataInfo, A1DashLicanca, GetDataInfoE3D, ValueLic

urlpatterns = [
    path('a1gateway/', A1Gateway.as_view(), name='a1gateway'),
    path('a1gateway/portaria/', A1GatewayPortaria.as_view(), name='portaria'),
    path('licenca/', A1DashLicanca.as_view(), name='dash_board_licenca'),
    path('GetData/', GetDataInfo.as_view(), name='GetData'),
    path('GetDataE3D/', GetDataInfoE3D.as_view(), name='GetDataInfoE3D'),
    path('ValueLic/', ValueLic.as_view(), name='ValueLic'),
]
