from django.urls import path
from .views import (a1pro, a1pro_list_options, a1pro_select_insert, a1pro_exclude, a1pro_export_file,
                   a1pro_import_file)

urlpatterns = [
    path('', a1pro, name='a1pro'),
    path('a1pro_list_options', a1pro_list_options, name='a1pro_list_options'),
    path('a1pro_select_insert', a1pro_select_insert, name='a1pro_select_insert'),
    path('a1pro_exclude', a1pro_exclude, name='a1pro_exclude'),
    path('a1pro_export_file', a1pro_export_file, name='a1pro_export_file'),
    path('a1pro_import_file', a1pro_import_file, name='a1pro_import_file')
]
