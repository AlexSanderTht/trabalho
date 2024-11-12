from django.urls import path
from .views import A1Energia

urlpatterns = [
    path('a1energia/', A1Energia.as_view(), name='a1pro'),
]
