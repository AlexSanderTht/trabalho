from django.urls import path, include
from .views import A1CivView

from rest_framework import routers
# from .api_rest.viewsets import
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('civil/', A1CivView.as_view(), name='tela_civil'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
