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

class AcessorioSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAcessorios
        fields = '__all__'

class FuncaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbFuncaoGeral
        fields = '__all__'

class FuncaoPerOSSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbFuncaoOs
        fields = '__all__'

class AcessoriosPerOSSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAcessoriosOs
        fields = '__all__'

class SinaisSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbSinais
        fields = '__all__'

class SinaisPerOSSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbSinaisOs
        fields = '__all__'

class PaineisSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbEquipEletric
        fields = '__all__'

class CubiculosSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbCub
        fields = '__all__'

class GavetasSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbGav
        fields = '__all__'

class TipoPartidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbTipoPartida
        fields = '__all__'

class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbStatus
        fields = '__all__'