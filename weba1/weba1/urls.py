"""weba1 URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views. home, name='home')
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
from django.views.generic import RedirectView
from django.urls import re_path
from .views import MyTest, Home, Manual, AppPage, Test, handler_500, handler_400, handler_403, handler_404, check_session_active
from .views import TaskListView, TaskResultView

urlpatterns = [
    path('', Home.as_view(), name='Login'),
    path('app/', AppPage.as_view()),
    path('admin/', admin.site.urls),
    path('celery-progress/', include('celery_progress.urls')),
    path('app/manual/', Manual.as_view()),
    path('app/test/', Test.as_view(), name='test'),
    path('app/documentacao/', include('documentacao.urls')),
    path('app/engenharia/', include('engenharia.urls')),
    path('app/flexibilidade/', include('flexibilidade.urls')),
    path('app/geral/', include('geral.urls')),
    path('app/dashboards/', include('dashboards.urls')),
    path('app/civil/', include('civil.urls')),
    path('app/eletrica/', include('eletrica.urls', namespace='eletrica')),
    path('app/energia/', include('energia.urls')),
    path('app/a1hub/', include('a1hub.urls')),
    path('app/a1hist/', include('a1hist.urls')),
    path('app/pmo/', include('pmo.urls')),
    path('app/sgq/', include('sgq.urls')),
    path('app/calc_cabos/', include('calc_cabos.urls')),
    re_path(r'^favicon\.ico$', RedirectView.as_view(url='/static/favicon.ico')),
    path('check-session/', check_session_active, name='check_session'),
    path('app/tasks/<int:person_id>/', TaskListView.as_view(), name='task_list'),
    path('app/task-results/', TaskResultView.as_view(), name='task_result'),
    path('app/mytest', MyTest.as_view(), name='mytest'),
    path('app/task-results/', TaskResultView.as_view(), name='task_result')
]

if settings.DEBUG or settings.DEVEL == 'dev':
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


handler404 = "weba1.views.handler_404"
handler500 = 'weba1.views.handler_500'
handler403 = 'weba1.views.handler_403'
handler400 = 'weba1.views.handler_400'
