from django.urls import path
from .views import listdoc, robodoc, listdoc_dash, robodoc_dash, up_template, up_template_env, cad_templates
from a1hub.views import download

urlpatterns = [
    path('listdoc/', listdoc, name='listdoc'),
    path('listdoc/bar', download, name='listdoc_bar'),
    path('robodoc/', robodoc, name='robodoc'),
    path('robodoc/bar', download, name='robodoc_bar'),
    path('dashboard/', listdoc_dash, name='dashboards'),
    path('robodoc/dashboard/', robodoc_dash, name='robodoc_dashboards'),
    path('templates_up/', up_template, name='a1templates_up'),
    path('templates_up/env', up_template_env, name='a1templates_up_env'),
    path('templates/', cad_templates, name='a1templates')
]
