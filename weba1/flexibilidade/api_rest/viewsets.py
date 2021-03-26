from rest_framework import viewsets
from LerDadosDB.api.serialisers import *
from LerDadosDB.models import *
from rest_framework import generics

class InfoImportsViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        # print('OS:|',OS,'| Sistema:|',Sistema,'|')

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

class ProcurarSistemaViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        # print('OS:|',OS,'| Sistema:|',Sistema,'|')
        queryset = Infoimports.objects.filter(os=OS).filter(sistema=Sistema).filter(revisão=Revisao)
        return queryset

class PesquisarCasosCarga(viewsets.ModelViewSet):
    serializer_class = OutputStressesSerializerString
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputStress.objects.filter(ddsid=InfoImportSelecionado.id)
        listacases = []
        for x in queryset:
            if(( {'case': x.case} in listacases)==False):
                listacases.append({'case': x.case})
        #print(listacases)
        return listacases

class RetornarOutputStresses(viewsets.ModelViewSet):
    serializer_class = OutputStressesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputStress.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset
    
class RetornarOutputDisplacements(viewsets.ModelViewSet):
    serializer_class = OutputDisplacementsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputDisplacements.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputRestraints(viewsets.ModelViewSet):
    serializer_class = OutputRestraintsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputRestraints.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputRestraints(viewsets.ModelViewSet):
    serializer_class = InputRestraintsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputRestraints.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarRestraintTypes(viewsets.ModelViewSet):
    serializer_class = InputRestraintsTypesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = RestraintTypes.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputRestraintsSummary(viewsets.ModelViewSet):
    serializer_class = OutputRestraintsSummarySerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputRestraintsSummary.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarIbelData(viewsets.ModelViewSet):
    serializer_class = IbelDataSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = IbelData.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarRigids(viewsets.ModelViewSet):
    serializer_class = RigidsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputRigids.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarWRC297(viewsets.ModelViewSet):
    serializer_class = WRC297Serializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputNozzlesWrc297.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarSifTees(viewsets.ModelViewSet):
    serializer_class = SifTeesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputSiftees.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarSifTeesTypes(viewsets.ModelViewSet):
    serializer_class = SifTeesTypesSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = SifOrTeeType.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarUnits(viewsets.ModelViewSet):
    serializer_class = InputUnitsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputUnits.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarEXPJoint(viewsets.ModelViewSet):
    serializer_class = ExpJSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputExpjt.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarInputHangers(viewsets.ModelViewSet):
    serializer_class = InputHangersSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = InputHangers.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset

class RetornarOutputHangers(viewsets.ModelViewSet):
    serializer_class = OutputHangersSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        Sistema = self.request.query_params.get('sistema')
        Revisao = self.request.query_params.get('revisao')
        #print('OS:|',OS,'| Sistema:|',Sistema,'| Revisão: ', Revisao )
        InfoImportSelecionado = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Revisao)[0]
        #print(InfoImportSelecionado.id)
        queryset = OutputHangers.objects.filter(ddsid=InfoImportSelecionado.id)
        return queryset