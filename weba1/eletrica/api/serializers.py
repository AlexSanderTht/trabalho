from rest_framework import serializers
from ..models import *


class EquipEletricSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbEquipEletric
        fields = "__all__"


class LigacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbLigacao
        fields = '__all__'
