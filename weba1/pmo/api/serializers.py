
from rest_framework import serializers
from ..models import *


class PoolWaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPoolWave
        fields = "__all__"


class PoolWaveDependencySerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPoolWaveDependency
        fields = "__all__"
