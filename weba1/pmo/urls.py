from django.urls import path, include
from .views import Index, Grafic



urlpatterns = [
    path('', Index.as_view(), name='index'),
    path('grafic_gantt/', Grafic.as_view(), name='grafic'),
]