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
import sys
sys.path.append(r'C:\A1Fer\htdocs\a1ferramentas')
from views import (home, manual, bar, robodoc, a1mat_list, a1rev, bar2)


urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('bar/', bar, name='bar'),
    path('manual/', manual),
    path('robodoc/', robodoc, name='robodoc'),
    path('a1mat_list/', a1mat_list, name='a1mat_list'),
    path('a1rev/', a1rev, name='a1rev'),
    path('bar2/', bar2, name='bar2'),
    path('celery-progress/', include('celery_progress.urls')),
]
