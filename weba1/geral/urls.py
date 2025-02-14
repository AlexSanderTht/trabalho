from django.urls import path
from .views import *
from weba1.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('a1rev/', A1Rev.as_view(), name='a1rev'),
    path('a1revpdf/', A1RevPdf.as_view(), name='a1revpdf'),
    path('a1pdftotext/', A1ConvertPdfToText.as_view(), name='a1pdftext'),
    path('a1pdftotext/<slug:id_task>/', DownloadFilePDF.as_view(), name='downloadpdf'),
    path('a1matconsulta/', FindA1MatRule.as_view(), name='matcontrol'),
    path('a1matconsulta_group/', FindMaterialGroup.as_view(), name='matcontrol'),
    path('a1matconsulta/fulldesc/', FindDescA1MatFull.as_view(), name='fulldesc'),
    path('a1matconsulta/TemplateExcel/', DownloadPlanilha.as_view(), name='downloadTemplate'),
    path('a1pdfchatbot/', PDFChatBot.as_view(), name='a1pdfchatbot'),
    path('a1aniversariantes/', A1Aniversariantes.as_view(), name='aniversariantes'),
    path('a1aniversariantes/upload_image/', AnivUpdateImage.as_view(), name='aniversariantes'),
]
