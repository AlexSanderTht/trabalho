from rest_framework import viewsets, generics
from ..models import TbPerson, TbTool, TbToolAccess, TbAccess
from .serializers import *


class A1HubRetornarPerson(viewsets.ModelViewSet):
    serializer_class = UsuariosSerializer
    def get_queryset(self):
        queryset = TbPerson.objects.filter(tb_per_status=1).order_by('tb_per_name')
        return queryset

class A1HubRetornarTools(viewsets.ModelViewSet):
    serializer_class = TbToolsSerializer
    def get_queryset(self):
        queryset = TbTool.objects.all().order_by('tb_tool_name')
        return queryset

class A1HubRetornarToolsAccess(viewsets.ModelViewSet):
    serializer_class = TbToolAccessSerializer
    def get_queryset(self):
        queryset = TbToolAccess.objects.all()
        return queryset

class A1HubRetornarAccess(viewsets.ModelViewSet):
    serializer_class = TbAccessSerializer
    def get_queryset(self):
        queryset = TbAccess.objects.all()
        return queryset