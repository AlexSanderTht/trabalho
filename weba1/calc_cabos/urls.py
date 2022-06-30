from django.urls import path
from django.conf.urls import url
from .views import A1CalcCabos
urlpatterns = [
    path('a1calccabos/', A1CalcCabos.as_view(), name='A1ProCalc'),
]
