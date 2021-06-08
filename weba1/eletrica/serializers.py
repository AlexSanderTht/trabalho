from rest_framework import serializers
from .models import TbAcessoriosOs


class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAcessoriosOs
        fields = ('tb_acess_os_id', 'tb_acess_os_id_os_p', 'description', 'tb_acess_os_id_acess')
