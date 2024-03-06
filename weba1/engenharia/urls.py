from django.urls import path

from .views import *
from weba1.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('a1mat_list/', A1MatList.as_view(), name='a1mat_list'),
    path('a1mat_list/DownloadTemplates/<str:name_file>/', DownloadTemplates.as_view(), name='download_templates'),
    path('a1list/', A1List.as_view(), name='a1list'),
    path('a1tip/', A1Tip.as_view(), name='a1tip'),
    path('convert_docs/', ConvertDocs.as_view(), name='convert_docs'),
    path('review/', Review.as_view(), name='review'),
    path('review/request/<login>/<path>/', ReviewRequest.as_view(), name='review_request'),
    path('a1newcodes/', A1NewCodes.as_view(), name='a1newcodes'),
    path('a1recognize/', A1Recognize.as_view(), name='a1recognize'),
    path('a1recognize/find_images/', A1RecognizeFindImages.as_view(), name='a1recognize_find_images'),
    path('a1recognize/save_locals/', A1RecognizeSaveLocal.as_view(), name='a1recognize_find_images'),
    path('a1recognize/delete_or_find/', A1RecognizeDeleteOrFind.as_view(), name='a1recognize_delete_or_find'),
    path('a1recognize/save_locals_manual/', A1RecognizeSaveNewCardManual.as_view(), name='a1recognize_delete_or_find'),
]
