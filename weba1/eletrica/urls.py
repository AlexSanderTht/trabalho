from django.urls import path
from django.conf.urls import url, include
from .views import (A1Pro, a1pro_list_options, a1pro_select_insert, a1pro_exclude, a1pro_export_file,
                    a1pro_import_file, angular_test)

urlpatterns = [
    url(r'^api/tutorials$', angular_test),
    path('a1pro/', A1Pro.as_view(), name='a1pro'),
    path('list_options/', a1pro_list_options, name='list_options'),
    path('select_insert/', a1pro_select_insert, name='select_insert'),
    path('exclude/', a1pro_exclude, name='exclude'),
    path('export_file/', a1pro_export_file, name='export_file'),
    path('import_file/', a1pro_import_file, name='import_file')
]
