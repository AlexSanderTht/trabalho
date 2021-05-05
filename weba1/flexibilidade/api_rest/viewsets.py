from rest_framework import viewsets
from .serialisers import *
from ..models import *
from django.db.models import Q
from rest_framework import generics

class InfoImportsViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')

        if(OS == '*' and Sistema == '*'):
            queryset = Infoimports.objects.all()
            return queryset
        elif (OS == '*' and Sistema != '*'):
            queryset = Infoimports.objects.filter(sistema__contains=Sistema)
            return queryset
        elif (OS != '*' and Sistema == '*'):
            queryset = Infoimports.objects.filter(os__contains=OS)
            return queryset
        else:
            queryset = Infoimports.objects.filter(os__contains=OS).filter(sistema__contains=Sistema)
            return queryset

class PesquisarLinha(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        Linha = self.request.query_params.get('linha')

        if(Linha == '*'):
            queryset = Infoimports.objects.all()
            return queryset
        else:
            Linha=Linha[1:]
            Linhas = IbelData.objects.filter(line_no__contains=Linha)
            Linhas = [x.ddsid for x in Linhas]
            LinhasIDUnico = list(dict.fromkeys(Linhas))
            queryset = []
            for id in LinhasIDUnico:
                infoimp = Infoimports.objects.filter(id=id.id)[0]
                queryset.append(infoimp)

            return queryset

class PesquisarSuporte(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        Suporte = self.request.query_params.get('suporte')

        if(Suporte == '*'):
            queryset = Infoimports.objects.all()
            return queryset
        else:
            query = Q(from_node_name__contains=Suporte)
            query.add(Q(to_node_name__contains=Suporte), Q.OR)
            LinhasTot = IbelData.objects.filter(query)
            print(LinhasTot)
            Linhas = [x.ddsid for x in LinhasTot]
            LinhasIDUnico = list(dict.fromkeys(Linhas))
            queryset = []
            for id in LinhasIDUnico:
                infoimp = Infoimports.objects.filter(id=id.id)[0]
                queryset.append(infoimp)

            return queryset

class ProcurarSistemaViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        queryset = Infoimports.objects.filter(os=OS).filter(sistema=Sistema).filter(revisão=Revisao)
        return queryset

class PesquisarCasosCarga(viewsets.ModelViewSet):
    serializer_class = OutputStressesSerializerString
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputStress.objects.filter(ddsid=InfoImportSelecionado.id)
        listacases = []
        for x in queryset:
            if(( {'case': x.case} in listacases)==False):
                listacases.append({'case': x.case})
        return listacases

class RetornarOutputStresses(viewsets.ModelViewSet):
    serializer_class = OutputStressesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputStress.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset
    
class RetornarOutputDisplacements(viewsets.ModelViewSet):
    serializer_class = OutputDisplacementsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputDisplacements.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputRestraints(viewsets.ModelViewSet):
    serializer_class = OutputRestraintsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputRestraints.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputRestraints(viewsets.ModelViewSet):
    serializer_class = InputRestraintsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputRestraints.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarRestraintTypes(viewsets.ModelViewSet):
    serializer_class = InputRestraintsTypesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = RestraintTypes.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputRestraintsSummary(viewsets.ModelViewSet):
    serializer_class = OutputRestraintsSummarySerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputRestraintsSummary.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarIbelData(viewsets.ModelViewSet):
    serializer_class = IbelDataSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = IbelData.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarRigids(viewsets.ModelViewSet):
    serializer_class = RigidsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputRigids.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarWRC297(viewsets.ModelViewSet):
    serializer_class = WRC297Serializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputNozzlesWrc297.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarSifTees(viewsets.ModelViewSet):
    serializer_class = SifTeesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputSiftees.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarSifTeesTypes(viewsets.ModelViewSet):
    serializer_class = SifTeesTypesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = SifOrTeeType.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarUnits(viewsets.ModelViewSet):
    serializer_class = InputUnitsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputUnits.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarEXPJoint(viewsets.ModelViewSet):
    serializer_class = ExpJSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputExpjt.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputHangers(viewsets.ModelViewSet):
    serializer_class = InputHangersSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputHangers.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputHangers(viewsets.ModelViewSet):
    serializer_class = OutputHangersSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = OutputHangers.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputBends(viewsets.ModelViewSet):
    serializer_class = InputBendsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputBends.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputDisplacements(viewsets.ModelViewSet):
    serializer_class = InputDisplmntSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputDisplmnt.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputReducers(viewsets.ModelViewSet):
    serializer_class = InputReducersSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputReducers.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarNodalCoordinates(viewsets.ModelViewSet):
    serializer_class = InputNodalCoordinatesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputNodalCoordinates.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarRigids(viewsets.ModelViewSet):
    serializer_class = InputRigidsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        queryset = InputRigids.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarAdmissiveisMaximos(viewsets.ModelViewSet):
    serializer_class = EsforcosAdmissiveisSerializer
    def get_queryset(self):
        queryset = TbAdmissiveismaximossuporte.objects.all()
        return queryset