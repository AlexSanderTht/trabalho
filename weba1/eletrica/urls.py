from django.urls import path
from .views import (A1Pro, a1pro_list_options, a1pro_select_insert, a1pro_exclude, a1pro_export_file,
                   a1pro_import_file, react_test)

router = routers.DefaultRouter()
router.register(r'todos', react_test, 'todo')

urlpatterns = [
    path('a1pro/', A1Pro.as_view(), name='a1pro'),
    path('a1pro/list_options', a1pro_list_options, name='list_options'),
    path('a1pro/select_insert', a1pro_select_insert, name='select_insert'),
    path('a1pro/exclude', a1pro_exclude, name='exclude'),
    path('a1pro/export_file', a1pro_export_file, name='export_file'),
    path('a1pro/import_file', a1pro_import_file, name='import_file')
]
