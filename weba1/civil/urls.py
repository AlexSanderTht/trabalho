from django.urls import path, include
from .views import *

from rest_framework import routers
# from .api_rest.viewsets import *
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('vao/', A1FlexVao.as_view(), name='flex_vao'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
