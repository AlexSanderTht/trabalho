"""weba1 URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from django.conf import settings
from django.contrib import admin
from django.conf.urls.static import static
from .views import (home, manual, bar, render_task, download, robodoc, a1mat_list, a1rev,
                    a1revpdf, a1tip, listdoc, a1list, a1pro, dash, app, a1_hub_worload_wl, up_template_env,
                    completa_tip, convertdocs, robodoc_dash, a1pro_list_options, a1pro_select_insert, a1pro_exclude, a1pro,
                    a1pro_export_file, a1pro_import_file, cad_templates, up_template,a1_hub_worload,a1_hub_dash, a1_hub_powerbi,
                    a1_flex_vao, a1_flex_lira, a1_flex_rigidez, a1_flex_dil, a1_flex_sup, a1flex_calc)

urlpatterns = [
    path('', home),
    path('app/', app),
    path('admin/', admin.site.urls),
    path('celery-progress/', include('celery_progress.urls')),
    path('app/bar/', bar, name='bar'),
    path('app/manual/', manual),
    path('app/robodoc/', robodoc, name='robodoc'),
    path('app/robodoc/bar', download, name='robodoc_bar'),
    path('app/a1mat_list/', a1mat_list, name='a1mat_list'),
    path('app/a1mat_list/bar', download, name='a1mat_list_bar'),
    path('app/a1rev/', a1rev, name='a1rev'),
    path('app/a1rev/bar', download, name='a1rev_bar'),
    path('app/a1revpdf/', a1revpdf, name='a1revpdf'),
    path('app/a1revpdf/bar', download, name='a1revpdf_bar'),
    path('app/a1tip/', a1tip, name='a1tip'),
    path('app/a1tip/bar', download, name='a1tip_bar'),
    path('app/a1list/', a1list, name='a1list'),
    path('app/a1list/bar', download, name='a1list_bar'),
    path('app/convertdocs/', convertdocs, name='convertdocs'),
    path('app/convertdocs/bar', download, name='convertdocs_bar'),
    path('app/listdoc/', listdoc, name='listdoc'),
    path('app/listdoc/bar', download, name='listdoc_bar'),
    path('app/dashboard/', dash, name='dashboards'),
    path('app/robodoc/dashboard/', robodoc_dash, name='robodoc_dashboards'),
    path('app/templates_up/', up_template, name='a1templates_up'),
    path('app/templates_up/env', up_template_env, name='a1templates_up_env'),
    path('app/templates/', cad_templates, name='a1templates'),
    path('app/a1pro/', a1pro, name='a1pro'),
    path('app/a1pro/a1pro_list_options', a1pro_list_options, name='a1pro_list_options'),
    path('app/a1pro/a1pro_select_insert', a1pro_select_insert, name='a1pro_select_insert'),
    path('app/a1pro/a1pro_exclude', a1pro_exclude, name='a1pro_exclude'),
    path('app/a1pro/a1pro_export_file', a1pro_export_file, name='a1pro_export_file'),
    path('app/a1pro/a1pro_import_file', a1pro_import_file, name='a1pro_import_file'),
    path('app/hub_worload/', a1_hub_worload, name='a1hub_workload'),
    path('app/hub_worload/wl', a1_hub_worload_wl, name='a1hub_workload_wl'),
    path('app/hub_dash/', a1_hub_dash, name='a1hub_dash'),
    path('app/hub_powerbi/', a1_hub_powerbi, name='a1hub_powerbi'),
    path('app/a1flex/vao/', a1_flex_vao, name='flex_vao'),
    path('app/a1flex/lira/', a1_flex_lira, name='flex_lira'),
    path('app/a1flex/rigidez/', a1_flex_rigidez, name='flex_rigidez'),
    path('app/a1flex/dil/', a1_flex_dil, name='flex_dil'),
    path('app/a1flex/sup/', a1_flex_sup, name='flex_sup')
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
