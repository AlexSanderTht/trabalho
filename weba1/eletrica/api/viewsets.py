from docutils.nodes import status
from rest_framework import viewsets, generics
from rest_framework.response import Response
from .serializers import *
from ..models import *
from django.db.models import F
from rest_framework.decorators import api_view
from rest_framework import status

class RetornaEquipOs(viewsets.ModelViewSet):
    serializer_class = EquipEletricSerializer

    def get_queryset(self):
        OsA1Pro = self.request.query_params.get('OSA1PRO')
        AreaA1Pro = self.request.query_params.get('AREAA1PRO')
        TipoEquip = self.request.query_params.get('TIPOEQUIP')
        TbAr = TbArea.objects.get(tb_area_nome=AreaA1Pro, tb_area_id_os_p__tb_os_p_num=OsA1Pro)
        QsetLiga = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_sub_area__tb_sub_area_id_area=TbAr,
                                            tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=TipoEquip).values('tb_lig_id_orig_eq_ele__tb_eq_ele_id')
        pk_ids = [i['tb_lig_id_orig_eq_ele__tb_eq_ele_id'] for i in QsetLiga]
        QsetEquip = TbEquipEletric.objects.filter(pk__in=pk_ids)
        return QsetEquip






