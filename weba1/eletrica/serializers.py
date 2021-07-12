from rest_framework import serializers
from .models import (TbArea, TbSubArea, TbAcessoriosOs)
from a1hub.serializers import DynamicFieldsModelSerializer


class AcessoriosSerializer(DynamicFieldsModelSerializer):
    class Meta:
        model = TbAcessoriosOs
        fields = ('tb_acess_os_id', 'tb_acess_os_id_os_p', 'description', 'tb_acess_os_id_acess')

