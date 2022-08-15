from django.urls import path
from django.conf.urls import url
from .views import *
urlpatterns = [
    path('a1calccabos/', A1CalcCabos.as_view(), name='A1ProCalc'),
    path('download_memoraial_bt/<int:id_file>', DownloadMemorialCalculo.as_view(), name='A1ProCalc'),
    path('load_img_bt/<int:id_modo_instalacao_br>', ImagemModoInstalacaoBt.as_view(), name='A1ProCalcImage'),
    path('a1calccabos/CreateTableFAgrupNBR/<int:id_modo_instal>', CreateTableFAgrupNBR.as_view(), name='CreateTableFAgrupNBR'),
    path('a1calccabos/AreasA1ProInOs/<int:id_os>', AreasA1ProInOs.as_view(), name='AreasA1ProInOs'),
]
