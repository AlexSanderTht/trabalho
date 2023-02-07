from .models import (TbArea, TbSubArea, TbAcessoriosOs)
from a1hub.serializers import DynamicFieldsModelSerializer


class AcessoriosSerializer(DynamicFieldsModelSerializer):
    """
    Cria serializador dinâmico para a tabela TbAcessoriosOs.
    """
    class Meta:
        model = TbAcessoriosOs
        fields = [field.name for field in TbAcessoriosOs._meta.get_fields()]  # Todos os campos da tabela
