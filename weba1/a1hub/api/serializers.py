from rest_framework import serializers
from ..models import TbPerson, TbTool, TbToolAccess, TbAccess

class UsuariosSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPerson
        fields = "__all__"

class TbToolsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbTool
        fields = "__all__"

class TbToolAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbToolAccess
        fields = "__all__"

class TbAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAccess
        fields = "__all__"