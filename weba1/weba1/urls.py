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
from django.urls import path
import sys
sys.path.append('U:/Programas/A1/a1ferramentas')
from views import (home, hello, robodoc, a1rev, 
                   a1tip, a1listas, a1book, flxdoc,
                   a1mat_list, manual)

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('hello/', hello),
    path('robodoc/', robodoc, name='robodoc'),
    path('a1rev/', a1rev, name='a1rev'),
    path('a1tip/', a1tip, name='a1tip'),
    path('a1list/', a1listas, name='a1list'),
    path('a1book/', a1book, name='a1book'),
    path('flxdoc/', flxdoc, name='flxdoc'),
    path('a1mat_list/', a1mat_list, name='a1mat_list'),
    path('manual/', manual),
]
