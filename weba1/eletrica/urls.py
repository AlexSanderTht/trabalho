from django.urls import path, include
from django.conf.urls import url

from rest_framework import routers
from .api.apiview import *
from .api.viewsets import *
from .views import *
from django.conf.urls.static import static
from django.conf import settings

route = routers.DefaultRouter()
#route.register('a1pro/RetornaEquipOs', RetornaEquipOs, 'A1PRO')
#route.register('a1pro/RetornaAcessorios', RetornaAcessorios, 'Acessorios')


urlpatterns = [
    path('a1pro/', A1Pro.as_view(), name='a1pro'),
    path('a1procontrol/', A1ProControl.as_view(), name='a1procontrol'),
    path('a1procontrol/AllPersonsAcessA1pro/', AllPersonsAcessA1pro.as_view(), name='AllPersonsAcessA1pro'),
    path('a1pro/list_options/', a1pro_list_options, name='list_options'),
    path('a1pro/select_insert/', a1pro_select_insert, name='select_insert'),
    path('a1pro/register_os/', RegisterOs.as_view(), name='register'),
    path('a1pro/search_os/', SearchOs.as_view(), name='search_os'),
    path('a1pro/update_os/', UpdateOs.as_view(), name='update_os'),
    path('a1pro/drop_os/', DropOs.as_view(), name='drop_os'),
    path('a1pro/register_area/', RegisterArea.as_view(), name='register_area'),
    path('a1pro/list_options_area/<int:os>', ListOptionsArea.as_view(), name='list_options_area'),
    path('a1pro/manipulation_forms_area/', ManipulationFormsArea.as_view(), name='manipulation_forms_area'),
    path('a1pro/update_area/', UpdateArea.as_view(), name='update_area'),
    path('a1pro/drop_area/', DropArea.as_view(), name='drop_area'),
    path('a1pro/register_sub_area/', RegisterSubArea.as_view(), name='register_sub_area'),
    path('a1pro/list_options_sub_area/<str:area>/<int:os>/', ListOptionsSubArea.as_view(), name='list_options_sub_area'),
    path('a1pro/manipulation_forms_sub_area/', ManipulationFormsSubArea.as_view(), name='manipulation_forms_sub_area'),
    path('a1pro/update_sub_area/', UpdateSubArea.as_view(), name='update_sub_area'),
    path('a1pro/drop_sub_area/', DropSubArea.as_view(), name='drop_sub_area'),
    path('a1pro/print_os_index/', PrintDatasOsIndex.as_view(), name='print_os_index'),
    path('a1pro/DownloadTemplateCargas/', DownloadTemplateCargas.as_view(), name='DownloadTemplateCargas'),
    path('a1pro/TelaCarga/UploadExcelCargas/<slug:id_task>/', UploadExcelCargas.as_view(), name='UploadExcelCargas'),
    path('a1pro/TelaCarga/DownloadExcelCargas/<slug:id_task>/', DownloadCargasInDb.as_view(), name='DownloadExcelCargas'),
    path('a1pro/AllAcess/', Acessorios.as_view(), name='AllAcessories'),
    path('a1pro/ManipulingAcess/<int:pk>/', ManipulingAcessorios.as_view(), name='ManipulingAcess'),
    path('a1pro/AllFuncs/', Funcao.as_view(), name='AllFuncs'),
    path('a1pro/ManipulingFuncs/<int:pk>/', ManipulingFunc.as_view(), name='ManipulingFunc'),
    path('a1pro/AllFuncsOS/<int:os>', FuncaoPerOS.as_view(), name='FuncaoPerOs'),
    path('a1pro/ManipulingFuncsOS/<int:pk>', ManipulingFuncPerOS.as_view(), name='ManipulingFuncaoPerOs'),
    path('a1pro/AllAcessOS/<int:os>', AcessoriosPerOS.as_view(), name='AcessoriosPerOs'),
    path('a1pro/ManipulingAcessOS/<int:pk>', ManipulingAcessPerOS.as_view(), name='ManipulingAcessPerOs'),
    path('a1pro/AllSinais/', Sinais.as_view(), name='AllSinais'),
    path('a1pro/ManipulingSinais/<int:pk>/', ManipulingSinais.as_view(), name='ManipulingSinais'),
    path('a1pro/AllSinaisOS/<int:os>', SinaisPerOS.as_view(), name='SinaisPerOs'),
    path('a1pro/ManipulingSinaisOS/<int:pk>', ManipulingSinaisPerOS.as_view(), name='ManipulingSinaisPerOs'),
    path('a1pro/Cubiculos/<str:painel>', Cubiculos.as_view(), name='Cubiculos'),
    path('a1pro/Paineis/<int:os>', Paineis.as_view(), name='Paineis'),
    path('a1pro/TelaCarga/', LoadCargas.as_view(), name='LoadCargas'),
    path('a1pro/GetDatasAux/<int:id_eqp>/<str:type_lig>/', GetDatasAux.as_view(), name='GetDatasAux'),
    path('a1pro/RetornaEquipOs/', RetornaEquipOs.as_view(), name='RetornaEquipOs'),
    path('a1pro/RetornaEquipDestOS/', RetornaEquipDestOS.as_view(), name='RetornaEquipDestOS'),
    path('a1pro/RetornaEquipOrigTag/<int:eqp_dest>/', RetornaEquipOrigTag.as_view(), name='A1PRO'),
    path('a1pro/RetornaLigacaoInfo/<int:id_ligacao>/', RetornaLigacaoInfo.as_view(), name='RetornaLigacaoInfo'),
    path('a1pro/RetornaEqpInfo/<int:id_eqp>/', RetornaEqpInfo.as_view(), name='RetornaEqpInfo'),
    path('a1pro/Gavetas/<str:painel>', Gavetas.as_view(), name='Gavetas'),
    path('a1pro/GavPerCub/<str:painel>/<str:cub>', GavPerCub.as_view(), name='GavPerCub'),
    path('a1pro/CubPerGav/<str:painel>/<str:gav>', CubPerGav.as_view(), name='CubPerGav'),
    path('a1pro/GavReserve/<int:pk>', GavReserve.as_view(), name='VerifyReserve'),
    path('a1pro/RegCub/', RegisterCubiculo.as_view(), name='RegCub'),
    path('a1pro/RegGav/', RegisterGav.as_view(), name='RegGav'),
    path('a1pro/DelCub/', DeleteCub.as_view(), name='DelCub'),
    path('a1pro/DelGav/', DeleteGav.as_view(), name='DelGav'),
    path('a1pro/TPartida/', TipoPartida.as_view(), name='TPartida'),
    path('a1pro/ManTP/<int:id>', ManiTP.as_view(), name='ManTP'),
    path('a1pro/MotorStatus/', MotorStatus.as_view(), name='MotorStatus'),
    path('a1pro/ManiStatus/<int:id>', ManiStatus.as_view(), name='ManiStatus'),
    path('a1pro/DatasEqp/', DatasEqp.as_view(), name='DatasEqp'),
    path('a1pro/DeleteEqp/<int:id_eqp>/', DeleteEqp.as_view(), name='DatasEqp'),
    path('a1pro/DeleteLigacao/<int:id_ligacao>/', DeleteLigacao.as_view(), name='DeleteLigacao'),
    path('a1pro/DatasEqpDest/<int:id_eqp>/', DatasEqpDest.as_view(), name='DatasEqpDest'),
    path('a1pro/SearchGav/<str:Tag>/<str:cub_search>/<str:gav_search>/', SearchGav.as_view(), name='SearchGav'),
    path('a1pro/SearchCub/<str:Tag>/<cub_search>/', SearchCub.as_view(), name='SearchCub'),
    path('a1pro/SetupAcessorios/', SetupAcessorios.as_view(), name='SetupAcessorios'),
    path('a1pro/SetupSinais/', SetupSinais.as_view(), name='SetupSinais'),
    path('a1pro/AtualizaAcessorio/', AtualizaAcessorio.as_view(), name='AtualizaAcessorio'),
    path('a1pro/AtualizaSinal/', AtualizaSinal.as_view(), name='AtualizaSinal'),
    path('a1procontrol/AllPersonsA1ProControl/<int:os>', AllPersonsA1ProControl.as_view(), name='AllPersonsA1ProControl'),
    path('a1pro/TelaEquips/', LoadEquipamentos.as_view(), name='Equips'),
    path('a1pro/ClasseIsol/<int:os>', ClasseIsol.as_view(), name='ClassIsol'),
    path('a1pro/MorringsCI/', MorringsCI.as_view(), name='MorringsCI'),
    path('a1pro/FormacaoCabos/<int:os>', FormacaoCabos.as_view(), name='FormacaoCabos'),
    path('a1pro/AllCabosFormados/', AllCabosFormados.as_view(), name='AllCabosFormados'),
    path('a1pro/AcessOsinFTag/<int:os>', AcessOsinFTag.as_view(), name='AcessOsinFTag'),
    path('a1pro/SinaisOsinFTag/<int:os>', SinaisOsinFTag.as_view(), name='SinaisOsinFTag'),
    path('a1pro/VerifyToolsUserA1Pro/', VerifyToolsUserA1Pro.as_view(), name='VerifyToolsUserA1Pro'),
    path('a1pro/SubAreasPerArea/<int:area>', SubAreasPerArea.as_view(), name='SubAreasPerArea'),
    path('a1pro/AcessEquipOs/', AcessEquipOs.as_view(), name='AcessEquipOs'),
    path('a1pro/LigEqps/', LigEqps.as_view(), name='LigEqps'),
    path('a1pro/LigEqpsFunc/<int:id_equip>/', LigEqpsFunc.as_view(), name='LigEqpsFunc'),
    path('', include(route.urls)),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
