from django.urls import path
from django.conf.urls import url
from .views import *
urlpatterns = [
    path('a1calccabos/', A1CalcCabos.as_view(), name='A1ProCalc'),
    path('a1calccabosmt/', A1CalcCabosMT.as_view(), name='A1CalcCabosMT'),
    path('download_memoraial_bt/<int:id_file>', DownloadMemorialCalculo.as_view(), name='A1ProCalc'),
    path('load_img_bt/<int:id_modo_instalacao_br>', ImagemModoInstalacaoBt.as_view(), name='A1ProCalcImage'),
    path('a1calccabos/CreateTableFAgrupNBR/<int:id_modo_instal>', CreateTableFAgrupNBR.as_view(), name='CreateTableFAgrupNBR'),
    path('projectcontrolcc/', ProjectControlCalcCabos.as_view(), name='ProjectControlCalcCabos'),
    path('projectcontrolcc/DeleteProjectCalcCabos/<int:id_proj>/', DeleteProjectCalcCabos.as_view(), name='DeleteProjectCalcCabos'),
    path('projectcontrolcc/CopyContentProjectCalcCabos/<int:id_copy>/<int:id_paste>/', CopyContentProjectCalcCabos.as_view(), name='CopyContentProjectCalcCabos'),
    path('a1calccabosmt/CreateTableCalcMT/<int:id_maneira_instal_mt>', CreateTableCalcMT.as_view(), name='CreateTableCalcMT'),
    path('a1calccabosmt/FindTemperature/', FindTemperature.as_view(), name='FindTemperature'),
    path('a1calccabosmt/CalcCabosMT/', CalcCabosMT.as_view(), name='CalcCabosMT'),
    path('a1calccabos/CalcsInProjBt/<int:id_proj>/', CalcsInProjBt.as_view(), name='CalcsInProjBt'),
    path('a1calccabos/DownloadTemplateImportCalc/<str:nivel_tensao>/', DownloadTemplateImportCalc.as_view(), name='DownloadTemplateImportCalc'),
    path('a1calccabosmt/CalcsInProjMt/<int:id_proj>/', CalcsInProjMt.as_view(), name='CalcsInProjMt'),
    path('a1calccabos/DatasCalcInProjBt/<int:id_calc>/', DatasCalcInProjBt.as_view(), name='DatasCalcInProjBt'),
    path('a1calccabosmt/DatasCalcInProjMt/<int:id_calc>/', DatasCalcInProjMt.as_view(), name='DatasCalcInProjMt'),
    path('a1calccabos/ImportCalcsBt/', ImportCalcsBt.as_view(), name='ImportCalcsBt'),
    path('a1calccabosmt/ImportCalcsMt/', ImportCalcsMt.as_view(), name='ImportCalcsMt'),
    path('a1calccabos/DownloadFileReturnImport/<str:id_task>/', DownloadFileReturnImport.as_view(), name='DownloadFileReturnImport'),
    path('a1calccabos/GeraBookCalculo/', GeraBookCalculo.as_view(), name='GeraBookCalculo'),
    path('a1calccabos/GeraBookCalculo/<slug:id_task>/', GeraBookCalculo.as_view(), name='DownloadBookCalculo'),
    path('a1calccabos/ExportCalcsBt/<int:id_proj>/', ExportCalcsBt.as_view(), name='ExportCalcsBt'),
    path('a1calccabosmt/ExportCalcsMt/<int:id_proj>/', ExportCalcsMt.as_view(), name='ExportCalcsMt'),
    path('a1calccabos/FillSistema/', FillSistema.as_view(), name='FillSistema'),
]
