from django.urls import path
from .views import ListDoc, RoboDoc, listdoc_dash, robodoc_dash, up_template, up_template_env, cad_templates
from a1hub.views import DownLoad

urlpatterns = [
    path('', DownLoad.as_view(), name='download'),
    path('listdoc/', ListDoc.as_view(), name='listdoc'),
    path('robodoc/', RoboDoc.as_view(), name='robodoc'),
    path('dashboard/', listdoc_dash, name='dashboards'),
    path('robodoc/dashboard/', robodoc_dash, name='robodoc_dashboards'),
    path('templates_up/', up_template, name='a1templates_up'),
    path('templates_up/env', up_template_env, name='a1templates_up_env'),
    path('templates/', cad_templates, name='a1templates')
]
