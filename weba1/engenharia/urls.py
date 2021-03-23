from django.urls import path

from .views import a1mat_list, A1List, A1Tip, ConvertDocs

urlpatterns = [
    path('a1mat_list/', a1mat_list, name='a1mat_list'),
    path('a1list/', A1List.as_view(), name='a1list'),
    path('a1tip/', A1Tip.as_view(), name='a1tip'),
    path('convert_docs/', ConvertDocs.as_view(), name='convert_docs'),
]
