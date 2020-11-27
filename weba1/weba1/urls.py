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
from .views import (home, app,  manual, bar, download, test, robodoc, a1mat_list, a1rev,
                    a1revpdf, a1tip, listdoc, a1verify, a1load, a1list, a1pro,
                    completa_tip, convertdocs, portal_doc)


urlpatterns = [
    path('', home),
    path('app/', app),
    path('admin/', admin.site.urls),
    path('celery-progress/', include('celery_progress.urls')),
    path('app/bar/', bar, name='bar'),
    path('app/download/', download, name='download'),
    path('app/test/', test, name='test'),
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
    path('app/listdoc/', listdoc, name='listdoc'),
    path('app/a1verify/', a1verify, name='a1verify'),
    path('app/a1load/', a1load, name='a1load'),
    path('app/a1list/', a1list, name='a1list'),
    path('app/a1list/bar', download, name='a1list_bar'),
    path('app/a1pro/', a1pro, name='a1pro'),
    path('app/completa_tip/', completa_tip),
    path('app/convertdocs/', convertdocs, name='convertdocs'),
    path('app/portal_doc/', portal_doc, name='portal_doc'),
]
