from django.urls import path
from .views import a1rev, a1revpdf
from a1hub.views import download

urlpatterns = [
    path('a1rev/', a1rev, name='a1rev'),
    path('a1rev/bar', download, name='a1rev_bar'),
    path('a1revpdf/', a1revpdf, name='a1revpdf'),
    path('a1revpdf/bar', download, name='a1revpdf_bar')
]
