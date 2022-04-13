from django.urls import path, include
from .views import *

urlpatterns = [
    path('histogramas/', A1Histogramas.as_view(), name='a1_histogramas')
]