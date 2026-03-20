from django.urls import path
from .views import *

app_name = 'A1Control'

urlpatterns = [
    path('', RenderA1Control.as_view(), name='RenderA1Control'),
    path('RenderParam/', RenderParam.as_view(), name='RenderParam'),
    path('enviar/', A1ControlView.as_view(), name='A1ControlView'),
    path('progresso/<str:job_id>/', A1ControlProgressView.as_view(), name='A1ControlProgressView'),
    path('download/', A1ControlDownloadView.as_view(), name='A1ControlDownloadView'),
]
