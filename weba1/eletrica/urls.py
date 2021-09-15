from django.urls import path
from django.conf.urls import url
from .views import (A1Pro, a1pro_list_options, a1pro_select_insert, a1pro_exclude, a1pro_export_file,
                    a1pro_import_file, angular_test, RegisterOs, SearchOs, UpdateOs, DropOs, RegisterArea,
                    ListOptionsArea, ManipulationFormsArea, UpdateArea, DropArea, RegisterSubArea, ListOptionsSubArea,
                    ManipulationFormsSubArea, UpdateSubArea, DropSubArea, PrintDatasOsIndex)

urlpatterns = [
    url(r'^api/tutorials$', angular_test),
    path('a1pro/', A1Pro.as_view(), name='a1pro'),
    path('a1pro/list_options/', a1pro_list_options, name='list_options'),
    path('a1pro/select_insert/', a1pro_select_insert, name='select_insert'),
    path('a1pro/exclude/', a1pro_exclude, name='exclude'),
    path('a1pro/export_file/', a1pro_export_file, name='export_file'),
    path('a1pro/import_file/', a1pro_import_file, name='import_file'),
    path('a1pro/register_os/', RegisterOs.as_view(), name='register'),
    path('a1pro/search_os/', SearchOs.as_view(), name='search_os'),
    path('a1pro/update_os/', UpdateOs.as_view(), name='update_os'),
    path('a1pro/drop_os/', DropOs.as_view(), name='drop_os'),
    path('a1pro/register_area/', RegisterArea.as_view(), name='register_area'),
    path('a1pro/list_options_area/', ListOptionsArea.as_view(), name='list_options_area'),
    path('a1pro/manipulation_forms_area/', ManipulationFormsArea.as_view(), name='manipulation_forms_area'),
    path('a1pro/update_area/', UpdateArea.as_view(), name='update_area'),
    path('a1pro/drop_area/', DropArea.as_view(), name='drop_area'),
    path('a1pro/register_sub_area/', RegisterSubArea.as_view(), name='register_sub_area'),
    path('a1pro/list_options_sub_area/', ListOptionsSubArea.as_view(), name='list_options_sub_area'),
    path('a1pro/manipulation_forms_sub_area/', ManipulationFormsSubArea.as_view(), name='manipulation_forms_sub_area'),
    path('a1pro/update_sub_area/', UpdateSubArea.as_view(), name='update_sub_area'),
    path('a1pro/drop_sub_area/', DropSubArea.as_view(), name='drop_sub_area'),
    path('a1pro/print_os_index/', PrintDatasOsIndex.as_view(), name='print_os_index'),
]
