from rest_framework import serializers

from tubulacao.models import TbStatus, TbServiceOrder
from a1hub.models import TbPerson
from ..models import *

class InfoImportsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Infoimports
        fields = "__all__"

class OutputStressesSerializerString(serializers.Serializer):
        case = serializers.CharField(max_length=256)

class OutputStressesSerializer(serializers.ModelSerializer):
    class Meta:
        model = OutputStress
        fields = "__all__"

class OutputDisplacementsSerializer(serializers.ModelSerializer):
    class Meta:
        model = OutputDisplacements
        fields = "__all__"

class OutputRestraintsSerializer(serializers.ModelSerializer):
    class Meta:
        model = OutputRestraints
        fields = "__all__"

class OutputRestraintsSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = OutputRestraintsSummary
        fields = "__all__"

class IbelDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = IbelData
        fields = "__all__"

class RigidsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputRigids
        fields = "__all__"

class WRC297Serializer(serializers.ModelSerializer):
    class Meta:
        model = InputNozzlesWrc297
        fields = "__all__"

class SifTeesSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputSiftees
        fields = "__all__"

class SifTeesTypesSerializer(serializers.ModelSerializer):
    class Meta:
        model = SifOrTeeType
        fields = "__all__"

class InputUnitsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputUnits
        fields = "__all__"

class InputRestraintsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputRestraints
        fields = "__all__"

class InputRestraintsTypesSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestraintTypes
        fields = "__all__"

class ExpJSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputExpjt
        fields = "__all__"

class InputHangersSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputHangers
        fields = "__all__"

class OutputHangersSerializer(serializers.ModelSerializer):
    class Meta:
        model = OutputHangers
        fields = "__all__"

class InputBendsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputBends
        fields = "__all__"

class InputDisplmntSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputDisplmnt
        fields = "__all__"

class InputReducersSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputReducers
        fields = "__all__"

class InputNodalCoordinatesSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputNodalCoordinates
        fields = "__all__"

class InputRigidsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InputRigids
        fields = "__all__"

class EsforcosAdmissiveisSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAdmissiveismaximossuporte
        fields = "__all__"

class InfoSuporteSerializer(serializers.ModelSerializer):
    class Meta:
        model = InfoSuportePrimario
        fields = "__all__"

## Proposta 1

class PiSerializer(serializers.Serializer):
    pmta = serializers.FloatField()
    classe_sugestao = serializers.IntegerField()
    faixa_aplic_pmta = serializers.ListField(child=serializers.FloatField())
    faixa_aplic_temp = serializers.ListField(child=serializers.FloatField())

## Proposta 1

class VasoPressExtSerializer(serializers.Serializer):
    pa = serializers.FloatField()
    totimo = serializers.CharField()
    lotimo = serializers.CharField()
    aviso = serializers.CharField()
    a = serializers.FloatField()
    b = serializers.FloatField()
    tabela = serializers.CharField()

class VasoPressExtMatTempSerializer(serializers.Serializer):
    nome = serializers.CharField()
    tempmax = serializers.FloatField()
    tempmin = serializers.FloatField()

class VasoPressExtValidacaoSerializer(serializers.Serializer):
    dn = serializers.FloatField()
    spec = serializers.CharField()
    espessura = serializers.FloatField()
    temperatura = serializers.FloatField()
    material = serializers.CharField()
    pvpress = serializers.FloatField()
    pypress = serializers.FloatField()
    pressdif = serializers.FloatField()
    pvtotimo = serializers.FloatField()
    pytotimo = serializers.FloatField()
    totimodif = serializers.FloatField()
    pvlotimo = serializers.CharField()
    pylotimo = serializers.CharField()
    lotimodif = serializers.CharField()



#PROPOSTA 2
class TbPipeFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPipeFlex
        fields = "__all__"

class P2SistemasListaSerializer(serializers.Serializer):
    Sistema = serializers.CharField()
    Revisao = serializers.CharField()
    QtdLinhas = serializers.CharField()
    QtdLinhasCalculadas = serializers.CharField()
    RespProjetista = serializers.CharField()
    RespFlexibilidade = serializers.CharField()
    Retrabalho = serializers.CharField()
    DataF1 = serializers.CharField()
    DataF2 = serializers.CharField()
    DataF3 = serializers.CharField()
    DataF4 = serializers.CharField()
    Status = serializers.CharField()
    Horas = serializers.FloatField()
    ConexaoSistema = serializers.CharField()
    Link = serializers.CharField()

class P2LinhasListaSerializer(serializers.Serializer):
    Sistema = serializers.CharField()
    Linha = serializers.CharField()
    Remark = serializers.CharField()
    Status = serializers.CharField()
    Area = serializers.CharField()

class P2DadosLinhaSerializer(serializers.Serializer):
    Sistema = serializers.CharField()
    TemperaturaProjeto = serializers.FloatField()
    TemperaturaOperacao = serializers.FloatField()
    PressaoProjeto = serializers.FloatField()
    PressaoOperacao = serializers.FloatField()
    PressaoHidro = serializers.FloatField()
    Area = serializers.CharField()
    Remark = serializers.CharField()
    Tag = serializers.CharField()
    IDLinha = serializers.IntegerField()

class P2StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbStatus
        fields = "__all__"

class P2SistemasSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbSystemFlex
        fields = "__all__"

class P2WorkSystemFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbWorkSystemFlex
        fields = "__all__"

class P2SystemFlexTimeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbSystemFlexTime
        fields = "__all__"

class P2HourPersonFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbHourPersonFlex
        fields = "__all__"

class P2PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPerson
        fields = ['tb_per_id', 'tb_per_id_cg', 'tb_per_id_proth', 'tb_per_status', 'tb_per_id_ldap', 'tb_per_name', 'tb_per_initials']

class P2PipeFlexTimeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPipeFlexTime
        fields = "__all__"

class P2PipeHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPipeFlexHistory
        fields = "__all__"

class P2ArquivosReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = FilesReportFlex
        fields = "__all__"

class P2StatusPendencyFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbStatusPendencyFlex
        fields = "__all__"

class P2PendencyFlexLogsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPendencyFlexLogs
        fields = "__all__"

class P2PendencyFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbPendencyFlex
        fields = "__all__"

class P2FlexSoStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbFlexSoStatus
        fields = "__all__"

class P2FlexActiveSOSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbFlexActiveSO
        fields = "__all__"

class P2ServiceOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbServiceOrder
        fields = "__all__"

class P2FlexUserOSSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbFlexUserOS
        fields = "__all__"

class P2StatusAtividadeFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtividadesFlexStatus
        fields = "__all__"

class P2ArquivosAtividadeFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtividadesFlexArquivos
        fields = "__all__"

class P2IdentificadorAtividadeFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtividadesIdentificador
        fields = "__all__"

class P2AtividadeFlexSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtividadesFlex
        fields = "__all__"

class P2AtividadeFlexControlOSSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtividadesFlex
        fields = ['tb_atvflex_identificador', 'tb_atvflex_idr0']

class P2AtividadeFlexDashSerializer(serializers.Serializer):
    criterios =  serializers.IntegerField()
    estudos =  serializers.IntegerField()
    lista_molas =  serializers.IntegerField()
    lista_linhas =  serializers.IntegerField()
    lista_juntas =  serializers.IntegerField()
    memoriais =  serializers.IntegerField()

class P2AtividadeFlexHourPersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbAtivFlexHourPerson
        fields = "__all__"

class P2AtividadeVinculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbVinculoAtividadeSistema
        fields = "__all__"

class CasoDeCargaInimSerializer(serializers.Serializer):
    Caso = serializers.CharField(max_length=100)

class InfoImportsAgendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = InfoimportsAgenda
        fields = "__all__"

class TbItensTabelaRelatorioSerializer(serializers.ModelSerializer):
    class Meta:
        model = TbItensTabelaRelatorio
        fields = "__all__"