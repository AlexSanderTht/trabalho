from django.urls import path
from .views import *

app_name = 'a1control'

urlpatterns = [
    path('', RenderA1Control.as_view(), name='RenderA1Control'),
    path('RenderParam/', RenderParam.as_view(), name='RenderParam'),
]
