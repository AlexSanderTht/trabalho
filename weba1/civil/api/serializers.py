from rest_framework import serializers
from Controle_Atividades.models  import *

class AtividadesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Atividade
        fields = "__all__"

class TipoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDocumentoAtividade
        fields = "__all__"

class EstudosSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConceitoEstudo
        fields = "__all__"

class CalculosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculo
        fields = "__all__"

class ModelosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modelo
        fields = "__all__"

class DocumentosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documento
        fields = "__all__"

class StatusEstudoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusConceitoEstudo
        fields = "__all__"

class StatusCalculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusCalculo
        fields = "__all__"

class StatusModeloSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusModelo
        fields = "__all__"

class StatusDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusDocumento
        fields = "__all__"

class TiposFinalidadeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinalidadeAtividade
        fields = "__all__"

class TiposDisciplinaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disciplina
        fields = "__all__"

class VerificacoesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Verificacao
        fields = "__all__"

class StatusVerificacoesSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusVerificacao
        fields = "__all__"

class ProjetoReferenciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjetoReferencia
        fields = "__all__"

class ComentariosSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComentarioAtividade
        fields = "__all__"

class HoldsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hold
        fields = "__all__"

class OSSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrdemServico
        fields = "__all__"

class StatusAtividadeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusAtividade
        fields = "__all__"

class UsuariosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = "__all__"

class LVEVerificacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = LVEVerificacao
        fields = "__all__"

class ItemLVEVerificacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemLVEVerificacao
        fields = "__all__"

class DetalhesPreenchimentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetalhesPreenchimento
        fields = "__all__"

class PreenchimentoLVESerializer(serializers.ModelSerializer):
    class Meta:
        model = PreenchimentoLVE
        fields = "__all__"

class IntegracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Integracao
        fields = "__all__"

class DisciplinaIntegracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DisciplinaIntegracao
        fields = "__all__"

class StatusIntegracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusIntegracao
        fields = "__all__"

class UsersSerializer(serializers.Serializer):
   Nome = serializers.CharField()
   Email = serializers.CharField()
   Usuario = serializers.CharField()
   Iniciais = serializers.CharField()

class StatusIntegracaoFiltroSerializer(serializers.Serializer):
   Status = serializers.CharField()

class ItemIntegracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemIntegracao
        fields = "__all__"

class ArquivosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arquivos
        fields = "__all__"

class ArquivosIntegracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArquivosIntegracao
        fields = "__all__"


