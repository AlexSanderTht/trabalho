from rest_framework import serializers
from .models import TbServiceOrder


class DynamicFieldsModelSerializer(serializers.ModelSerializer):
    """
    Permite ao serializer receber como argumento os campos desejados da tabela para controlar os campos enviados ao
    front-end das aplicações.
    Modo de uso:
    class UserSerializer(DynamicFieldsModelSerializer):
        class Meta:
            model = User
            fields = ['id', 'username', 'email']  # Recebido em self.fields

    Leia a documentação: https://www.django-rest-framework.org/api-guide/serializers/#dynamically-modifying-fields
    """

    def __init__(self, *args, **kwargs):
        """
        Ao criar o Serializer essa função será chamada
        @input kwargs:
            contém a chave 'campos', modo de uso:
            UserSerializer(valor_para_encontrar, campos=['campo_01', 'campo_02', 'campo_03'])
        """
        fields = kwargs.pop('fields', None)  # Recebe os campos informados ao estruturar a classe
        super(DynamicFieldsModelSerializer, self).__init__(*args, **kwargs)  # Chama a super classe

        if fields is not None:  # Se a lista de campos existe
            allowed = set(fields)  # Transforma e set para eliminar duplicadas e subtrair da classe
            existing = set(self.fields)  # Transforma e set para eliminar duplicadas e subtrair da classe
            for field_name in existing - allowed:  # Remove do serializer todos os campos que não estão na pesquisa.
                self.fields.pop(field_name)  # Remove um a um


class OsSerializer(DynamicFieldsModelSerializer):
    """
    Cria serializador dinâmico para a tabela TbAcessoriosOs.
    """
    tb_so_num = serializers.UserSerializer(read_only=True)
    tb_so_type = serializers.UserSerializer(read_only=True)

    class Meta:
        model = TbServiceOrder
        fields = [fd.name for fd in TbServiceOrder._meta.get_fields() if 'tb_' in fd.name]  # Todos os campos da tabela
