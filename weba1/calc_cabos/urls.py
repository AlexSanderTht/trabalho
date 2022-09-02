from django.urls import path
from django.conf.urls import url
from .views import *
urlpatterns = [
    path('a1calccabos/', A1CalcCabos.as_view(), name='A1ProCalc'),
    path('a1calccabosmt/', A1CalcCabosMT.as_view(), name='A1CalcCabosMT'),
    path('download_memoraial_bt/<int:id_file>', DownloadMemorialCalculo.as_view(), name='A1ProCalc'),
    path('load_img_bt/<int:id_modo_instalacao_br>', ImagemModoInstalacaoBt.as_view(), name='A1ProCalcImage'),
    path('a1calccabos/CreateTableFAgrupNBR/<int:id_modo_instal>', CreateTableFAgrupNBR.as_view(), name='CreateTableFAgrupNBR'),
    path('a1calccabosmt/CreateTableCalcMT/<int:id_maneira_instal_mt>', CreateTableCalcMT.as_view(), name='CreateTableCalcMT'),
    path('a1calccabosmt/FindTemperarute/', FindTemperarute.as_view(), name='FindTemperarute'),
    path('a1calccabosmt/CalcCabosMT/', CalcCabosMT.as_view(), name='CalcCabosMT')
]
