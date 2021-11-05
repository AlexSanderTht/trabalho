from rest_framework import viewsets, generics
from ..models import *
from a1hub.utils import TbServiceOrder
from .serializers import *

class RetornaPollWave(viewsets.ModelViewSet):
    serializer_class = PoolWaveSerializer

    def get_queryset(self):
        OS = 2121 #self.request.query_params.get('os')
        OrdemSer = TbServiceOrder.objects.get(tb_so_num=OS)
        queryset = TbPoolWave.objects.filter(tb_pow_id_so=OrdemSer.pk)
        return queryset
