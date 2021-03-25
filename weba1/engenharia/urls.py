from django.urls import path

from .views import A1MatList, A1List, A1Tip, ConvertDocs
from a1hub.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('a1mat_list/', A1MatList.as_view(), name='a1mat_list'),
    path('a1list/', A1List.as_view(), name='a1list'),
    path('a1tip/', A1Tip.as_view(), name='a1tip'),
    path('convert_docs/', ConvertDocs.as_view(), name='convert_docs'),
]
