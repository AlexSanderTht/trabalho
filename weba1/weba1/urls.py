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
from django.contrib import admin
from django.urls import path, include
from .views import (home, manual, bar, render_task, download, test, robodoc, a1mat_list, a1rev,
                    a1revpdf, a1tip, listdoc, a1verify, a1load, a1list, a1pro, dash,
                    completa_tip, convertdocs, portal_doc)


urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('celery-progress/', include('celery_progress.urls')),
    path('bar/', bar, name='bar'),
    path('render_task/', render_task, name='render_task'),
    path('download/', download, name='download'),
    path('test/', test, name='test'),
    path('manual/', manual),
    path('robodoc/', robodoc, name='robodoc'),
    path('a1mat_list/', a1mat_list, name='a1mat_list'),
    path('a1rev/', a1rev, name='a1rev'),
    path('a1revpdf/', a1revpdf, name='a1revpdf'),
    path('a1tip/', a1tip, name='a1tip'),
    path('listdoc/', listdoc, name='listdoc'),
    path('a1verify/', a1verify, name='a1verify'),
    path('a1load/', a1load, name='a1load'),
    path('a1list/', a1list, name='a1list'),
    path('a1pro/', a1pro, name='a1pro'),
    path('completa_tip/', completa_tip),
    path('convertdocs/', convertdocs, name='convertdocs'),
    path('portal_doc/', portal_doc, name='portal_doc'),
    path('dashboards/', dash, name='a1dashboards'),
]
