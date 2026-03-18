from django.urls import path
from .views import *

app_name = 'a1control'

urlpatterns = [
    path('', A1ControlIndex.as_view(), name='index'),
]
