from django.urls import path, include
from .views import Index, Grafic
from rest_framework import routers
from django.conf.urls.static import static
from django.conf import settings
from .api.viewsets import *

route = routers.DefaultRouter()
route.register('DiagramaDeGanttWave', RetornaPollWave, 'A1CIV')

urlpatterns = [
    path('', Index.as_view(), name='index'),
    path('grafic_gantt/', Grafic.as_view(), name='grafic'),
    path('', include(route.urls)),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)