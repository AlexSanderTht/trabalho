from django.urls import path
from .views import A1Rev, A1RevPdf
from a1hub.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('a1rev/', A1Rev.as_view(), name='a1rev'),
    path('a1revpdf/', A1RevPdf.as_view(), name='a1revpdf'),
]
