from rest_framework import viewsets
from .serialisers import *
from ..models import *
from tubulacao.models import TbStatus
from django.db.models import Q

from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency, TbPerson, TbTool, TbToolAccess

from rest_framework import generics
from ..a1flex_a1tubulacao_pressao_interna import A1PressaoInterna
import json
from json import loads

from ..a1flex_vaso_pressao_externa import PressaoExterna
import openpyxl

##Proposta 1
class VasoPressExtMatTempViewSet(generics.ListAPIView):
    serializer_class = VasoPressExtMatTempSerializer
    def get_queryset(self):
        retornadado = []
        tiposmateriais = []
        for mat in TbVpe.objects.all():
            if mat.mtype not in tiposmateriais:
                tiposmateriais.append(mat.mtype)
        for tipo in tiposmateriais:
            tempmax = TbVpe.objects.filter(mtype=tipo).order_by('-temp').first().temp
            tempmin = TbVpe.objects.filter(mtype=tipo).order_by('temp').first().temp
            if tipo == 'CS2':
                retornadado.append({"nome": 'A335 P11', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A335 P22', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'API 5L Gr. B', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A53 Gr. B', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A106 Gr. B', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'HA1':
                retornadado.append({"nome": 'A312 TP 304', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A358 304', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'HA2':
                retornadado.append({"nome": 'A312 TP 316', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A358 316', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'HA3':
                retornadado.append({"nome": 'A312 TP 304L', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A358 304L', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A240 304L', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'HA4':
                retornadado.append({"nome": 'A312 TP 316L', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A358 316L', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A240 316L', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'HA5':
                retornadado.append({"nome": 'A790 S32205', "tempmin": tempmin, "tempmax": tempmax})
                retornadado.append({"nome": 'A790 S32750', "tempmin": tempmin, "tempmax": tempmax})
            elif tipo == 'NFT2':
                retornadado.append({"nome": 'B862 Gr. 2', "tempmin": tempmin, "tempmax": tempmax})
        return retornadado

class VasoPressExtViewSet(generics.ListAPIView):
    serializer_class = VasoPressExtSerializer
    def get_queryset(self):
        do = float(self.request.query_params.get('do'))
        t = float(self.request.query_params.get('t'))
        temperatura = float(self.request.query_params.get('temperatura'))
        material = self.request.query_params.get('material')
        p = float(self.request.query_params.get('p'))
        l = float(self.request.query_params.get('l'))
        resultado = PressaoExterna(do, t, material, temperatura, l, p)
        retornodado = [{"pa": resultado.pa, "totimo": resultado.totimo, "lotimo": resultado.lotimo, "aviso": resultado.aviso, "a": resultado.a, "b": resultado.b, "tabela": resultado.tabela}]
        return retornodado

class VasoPressExtValidacao(generics.ListAPIView):
    serializer_class = VasoPressExtValidacaoSerializer
    def get_queryset(self):
        Arquivo = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/Tabelas/Vlidação_press_ext.xlsx"
        wb = openpyxl.load_workbook(Arquivo, data_only=True)
        worksheet = wb[wb.sheetnames[0]]
        LinhaInicial = 3
        Cell = worksheet.cell(row=LinhaInicial, column=3)
        DadosPlaniha = []
        while (Cell.value != None):
            Cell1 = worksheet.cell(row=LinhaInicial, column=1)
            Cell2 = worksheet.cell(row=LinhaInicial, column=4)
            Cell3 = worksheet.cell(row=LinhaInicial, column=5)
            Cell4 = worksheet.cell(row=LinhaInicial, column=6)
            Cell5 = worksheet.cell(row=LinhaInicial, column=11)
            Cell6 = worksheet.cell(row=LinhaInicial, column=12)
            Cell7 = worksheet.cell(row=LinhaInicial, column=13)
            Cell8 = worksheet.cell(row=LinhaInicial, column=14)
            Cell9 = worksheet.cell(row=LinhaInicial, column=15)
            Cell10 = worksheet.cell(row=LinhaInicial, column=16)
            Cell11 = worksheet.cell(row=LinhaInicial, column=17)
            Cell12 = worksheet.cell(row=LinhaInicial, column=18)
            Cell13 = worksheet.cell(row=LinhaInicial, column=19)
            DadosPlaniha.append({"dn": Cell.value, "spec": Cell1.value, "espessura": Cell2.value,
                                 "temperatura": Cell3.value, "material": Cell4.value, "pvpress": Cell5.value,
                                 "pypress": Cell6.value, "pressdif": Cell7.value, "pvtotimo": Cell8.value,
                                 "pytotimo": Cell9.value, "totimodif": Cell10.value, "pvlotimo": Cell11.value,
                                 "pylotimo": Cell12.value, "lotimodif": Cell13.value})
            LinhaInicial += 1
            Cell = worksheet.cell(row=LinhaInicial, column=3)
        return DadosPlaniha

from ..utils import Flexibilidade, PendFlex, SysFlexCtrl, DashBoardsFlex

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

class RetornaInfoSuporte(viewsets.ModelViewSet):
    serializer_class = InfoSuporteSerializer
    def get_queryset(self):
        IDSSID = self.request.query_params.get('IDSistema')
        IDSSID = Infoimports.objects.filter(id=IDSSID).first()
        Suportes = InputRestraints.objects.filter(ddsid=IDSSID);
        ArrIDS = []
        for x in Suportes:
            if(x.res_tag):
                if(x.res_tag.isnumeric()):
                    Linha = IbelData.objects.filter(rest_ptr=x.rest_ptr).first()
                    ArrIDS.append({"ID": x.res_tag, "Nome": x.node_name, "Linha": Linha.line_no, "Diametro": Linha.diameter, "Material": Linha.material_name})
            elif("}" in x.node_name):
                IDSP = x.node_name.split('}')
                if(len(IDSP) > 0):
                    if(IDSP[0].isnumeric()):
                        Linha = IbelData.objects.filter(rest_ptr=x.rest_ptr).first()
                        ArrIDS.append(
                            {"ID": IDSP[0], "Nome": x.node_name, "Linha": Linha.line_no, "Diametro": Linha.diameter,
                             "Material": Linha.material_name})


        for id in ArrIDS:
            SuporteInfo = InfoSuportePrimario.objects.filter(ddsid=IDSSID, IDCaesar=id["ID"]).first()
            if(SuporteInfo is None):
                SupNovo = InfoSuportePrimario(IDCaesar=id["ID"], ddsid=IDSSID, Diametro=id["Diametro"], Linha=id["Linha"], Material=id["Material"], Nome=id["Nome"])
                SupNovo.save()

        queryset = InfoSuportePrimario.objects.filter(ddsid=IDSSID)

        return queryset

## Proposta 1

class PiViewSet(generics.ListAPIView):
    serializer_class = PiSerializer
    def get_queryset(self):
        identificador = self.request.query_params.get('id')
        if (identificador == 'tubo' or identificador == 'faixa_aplic_tubo'):
            norma_dimen = self.request.query_params.get('norma_dimen')
            material_t = json.loads(self.request.query_params.get('material_t'))
            nps01 = self.request.query_params.get('nps01')
            nps02 = self.request.query_params.get('nps02')
            sch = self.request.query_params.get('sch')
            tempmax = float(self.request.query_params.get('tempmax'))
            pressaomax = float(self.request.query_params.get('pressaomax'))
            espcorrosao = float(self.request.query_params.get('espcorrosao'))
            resultado = A1PressaoInterna(nps01, nps02, tempmax, pressaomax, espcorrosao, norma_dimensional=norma_dimen, material=material_t, sch_entrada=sch)
            
            if identificador == 'tubo':
                claudio = resultado.calcula_pmta_tubo()
                retornodado = [{'pmta': claudio, 'classe_sugestao': 0, 'faixa_aplic_pmta': [0], 'faixa_aplic_temp': [0]}]
                return retornodado
                ################################################################################################
                #   ADICIONAR FEATURE "SUGESTÃO DA FERRAMENTA" APÓS IMPLEMENTAÇÃO DO PMTA FLANGE
                ################################################################################################

                # if sch == 'Sugestão da ferramenta':
                #     r1 = resultado.calcula_pmta_tubo
                #     print(r1)
                #     return r1
                # else:
                #     retornodado = [{'pmta_tubo': resultado.calcula_pmta_tubo}]
                #     return retornodado
            elif identificador == 'faixa_aplic_tubo':
                faixa_aplic_pmta, faixa_aplic_temp = resultado.calc_faixa_aplicacao(identificador)
                retornando = [{'pmta': False, 'classe_sugestao': False, 'faixa_aplic_pmta': faixa_aplic_pmta, 'faixa_aplic_temp': faixa_aplic_temp}]
                return retornando

        elif (identificador == 'flange' or identificador == 'faixa_aplic_flange'):
            norma_fl = self.request.query_params.get('norma_flange')
            material_fl = self.request.query_params.get('material_fl')
            nps01 = self.request.query_params.get('nps01')
            nps02 = self.request.query_params.get('nps02')
            classe_p = self.request.query_params.get('classe_p')
            tempmax = float(self.request.query_params.get('tempmax'))
            pressaomax = float(self.request.query_params.get('pressaomax'))
            espcorrosao = float(self.request.query_params.get('espcorrosao'))
            resultado = A1PressaoInterna(nps01, nps02, tempmax, pressaomax, espcorrosao, norma_flange=norma_fl, classe_pressao_entrada=classe_p, material_flange=material_fl)
            
            if identificador == 'flange':
                if classe_p == 'Sugestão da ferramenta':
                    pmta, classe_sugestao = resultado.calcula_flange_classe_pressao()
                    retornodado = [{'pmta': pmta, 'classe_sugestao': classe_sugestao, 'faixa_aplic_pmta': [0], 'faixa_aplic_temp': [0]}]
                else:
                    pmta = resultado.calcula_flange_classe_pressao()
                    retornodado = [{'pmta': pmta, 'classe_sugestao': 0, 'faixa_aplic_pmta': [0], 'faixa_aplic_temp': [0]}]
                return retornodado
            elif identificador == 'faixa_aplic_flange':
                faixa_aplic_pmta, faixa_aplic_temp = resultado.calc_faixa_aplicacao(identificador)
                retornando = [{'pmta': False, 'classe_sugestao': False, 'faixa_aplic_pmta': faixa_aplic_pmta, 'faixa_aplic_temp': faixa_aplic_temp}]
                return retornando
        elif identificador == 'faixa_aplic_igual':
            norma_dimen = self.request.query_params.get('norma_dimen')
            material_t = json.loads(self.request.query_params.get('material_t'))
            nps01 = self.request.query_params.get('nps01')
            nps02 = self.request.query_params.get('nps02')
            sch = self.request.query_params.get('sch')
            tempmax = float(self.request.query_params.get('tempmax'))
            pressaomax = float(self.request.query_params.get('pressaomax'))
            espcorrosao = float(self.request.query_params.get('espcorrosao'))
            norma_fl = self.request.query_params.get('norma_flange')
            material_fl = self.request.query_params.get('material_fl')
            classe_p = self.request.query_params.get('classe_p')
            resultado = A1PressaoInterna(nps01, nps02, tempmax, pressaomax, espcorrosao, norma_dimensional=norma_dimen, material=material_t, sch_entrada=sch, norma_flange=norma_fl, classe_pressao_entrada=classe_p, material_flange=material_fl)
            faixa_aplic_pmta, faixa_aplic_temp = resultado.calc_faixa_aplicacao(identificador)
            retornando = [{'pmta': False, 'classe_sugestao': False, 'faixa_aplic_pmta': faixa_aplic_pmta, 'faixa_aplic_temp': faixa_aplic_temp}]
            return retornando

#PROPOSTA 2
class RetornaTodosInfoImportsViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        queryset = Infoimports.objects.all()
        return queryset

class RetornaPipeFlexPorOS(viewsets.ModelViewSet):
    serializer_class = P2LinhasListaSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        ArrRet = []

        dash = DashBoardsFlex(OS)
        plan_pipe, header_pipe = dash.flex_dash_table_pipe()

        for x in plan_pipe:
            ArrRet.append({"Sistema": x[0], "Linha": x[1], "Remark": x[2], "Status": x[3], "Area": x[4]})
        DadosRetornar = sorted(ArrRet, key=lambda k: k['Sistema'])
        return DadosRetornar

class P2RetornaSistemasPorOS(generics.ListAPIView):
    serializer_class = P2SistemasListaSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        dash = DashBoardsFlex(OS)
        plan_sis, header_sis = dash.flex_dash_table_sis()
        ArrRet = []
        for x in plan_sis:
            if(x[0] != "TOTAL"):
                ArrRet.append({"Sistema": x[0], "Revisao": x[1], "QtdLinhas": x[2], "QtdLinhasCalculadas": x[3], "RespProjetista": x[4], "RespFlexibilidade": x[5], "Retrabalho": x[6],
                        "DataF1": x[7], "DataF2": x[8], "DataF3": x[9], "DataF4": x[10], "Status": x[11], "Horas": x[12], "ConexaoSistema": x[13], "Link": x[14]})
        DadosRetornar = sorted(ArrRet, key=lambda k: k['Sistema'])
        return DadosRetornar

class P2RetornaDadosLinha(generics.ListAPIView):
    serializer_class = P2DadosLinhaSerializer
    def get_queryset(self):
        ID = self.request.query_params.get('ID')
        ArrRet = []
        Linha = TbPipeFlex.objects.filter(tb_pf_id=ID).first()
        if(Linha):
            LinhaAdd = {}
            LinhaAdd["Sistema"] = Linha.tb_pf_id_sf.tb_sf_name
            LinhaAdd["TemperaturaProjeto"] = Linha.tb_pf_design_temperature
            LinhaAdd["TemperaturaOperacao"] = Linha.tb_pf_operation_temperature
            LinhaAdd["PressaoProjeto"] = Linha.tb_pf_design_pressure
            LinhaAdd["PressaoOperacao"] = Linha.tb_pf_operation_pressure
            LinhaAdd["PressaoHidro"] = Linha.tb_pf_test_pressure
            LinhaAdd["Area"] = Linha.tb_pf_area
            LinhaAdd["Remark"] = Linha.tb_pf_remark
            LinhaAdd["Tag"] = Linha.tb_pf_tag_flex
            LinhaAdd["IDLinha"] = Linha.tb_pf_id
            ArrRet.append(LinhaAdd)
        return ArrRet

class RetornaLinhasSistema(generics.ListAPIView):
    serializer_class = P2DadosLinhaSerializer
    def get_queryset(self):
        IDSistema = self.request.query_params.get('ID')
        ArrRet = []
        Linhas = TbPipeFlex.objects.filter(tb_pf_id_sf=IDSistema)
        for Linha in Linhas:
            LinhaAdd = {}
            LinhaAdd["Sistema"] = Linha.tb_pf_id_sf.tb_sf_name
            LinhaAdd["TemperaturaProjeto"] = Linha.tb_pf_design_temperature
            LinhaAdd["TemperaturaOperacao"] = Linha.tb_pf_operation_temperature
            LinhaAdd["PressaoProjeto"] = Linha.tb_pf_design_pressure
            LinhaAdd["PressaoOperacao"] = Linha.tb_pf_operation_pressure
            LinhaAdd["PressaoHidro"] = Linha.tb_pf_test_pressure
            LinhaAdd["Area"] = Linha.tb_pf_area
            LinhaAdd["Remark"] = Linha.tb_pf_remark
            LinhaAdd["Tag"] = Linha.tb_pf_tag_flex
            LinhaAdd["IDLinha"] = Linha.tb_pf_id
            ArrRet.append(LinhaAdd)
        return ArrRet

class RetornaLinhasOS(viewsets.ModelViewSet):
    serializer_class = TbPipeFlexSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('OS')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        LinhasRet = TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OS)
        return LinhasRet

class P2RetornaHistoricosOS(viewsets.ModelViewSet):
    serializer_class = P2PipeHistorySerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('OS')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        HistRet = TbPipeFlexHistory.objects.filter(PipeFlex_id__tb_pf_id_sf__tb_sf_id_so=OS)
        return HistRet

class P2RetornaStatus(viewsets.ModelViewSet):
    serializer_class = P2StatusSerializer
    def get_queryset(self):
        return TbStatus.objects.all()

class RetornaSistemasOS(viewsets.ModelViewSet):
    serializer_class = P2SistemasSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbSystemFlex.objects.filter(tb_sf_id_so=OS)
        return ObjsRetornar

class RetornaWorkSystemFlexOS(viewsets.ModelViewSet):
    serializer_class = P2WorkSystemFlexSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf__tb_sf_id_so=OS)
        return ObjsRetornar

class RetornaSystemFlexTimeOS(viewsets.ModelViewSet):
    serializer_class = P2SystemFlexTimeSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbSystemFlexTime.objects.filter(tb_sft_id_sf__tb_sf_id_so=OS)
        return ObjsRetornar

class RetornaHourPersonFlexOS(viewsets.ModelViewSet):
    serializer_class = P2HourPersonFlexSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbHourPersonFlex.objects.filter(tb_hpf_id_sf__tb_sf_id_so=OS)

        for hour in ObjsRetornar:
            hour.tb_hpf_hour = round(hour.tb_hpf_hour, 2)
        return ObjsRetornar

class RetornaPerson(viewsets.ModelViewSet):
    serializer_class = P2PersonSerializer
    def get_queryset(self):

        ObjsRetornar = TbPerson.objects.filter(tb_per_status=1).order_by('tb_per_name')
        return ObjsRetornar

class RetornaPersonTodas(viewsets.ModelViewSet):
    serializer_class = P2PersonSerializer
    def get_queryset(self):

        ObjsRetornar = TbPerson.objects.order_by('tb_per_name')
        return ObjsRetornar

class RetornaPipeFlexTime(viewsets.ModelViewSet):
    serializer_class = P2PipeFlexTimeSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbPipeFlexTime.objects.filter(tb_pft_id_so=OS)
        return ObjsRetornar

class P2RetornaPersonFlex(viewsets.ModelViewSet):
    serializer_class = P2PersonSerializer
    def get_queryset(self):
        tool = TbTool.objects.get(tb_tool_name='A1FlexCtrl')
        #Atenção para o filtro tb_to_ac_id_acc=2 abaixo
        Usuarios = TbToolAccess.objects.filter(tb_to_ac_id_tool = tool, tb_to_ac_id_acc__lte=2).values_list('tb_to_ac_id_per', flat=True).distinct()
        ObjsRetornar = TbPerson.objects.filter(tb_per_id__in=Usuarios, tb_per_status=1).order_by('tb_per_name')
        return ObjsRetornar

class P2RetornaPersonRequisicao(viewsets.ModelViewSet):
    serializer_class = P2PersonSerializer
    def get_queryset(self):
        tool = TbTool.objects.get(tb_tool_name='A1FlexCtrl')
        #Atenção para o filtro tb_to_ac_id_acc=2 abaixo
        Usuarios = TbToolAccess.objects.filter(tb_to_ac_id_tool = tool).values_list('tb_to_ac_id_per', flat=True).distinct()
        ObjsRetornar = TbPerson.objects.filter(tb_per_id__in=Usuarios, tb_per_status=1).order_by('tb_per_name') 
        return ObjsRetornar

class RetornaArquivosReportSistema(viewsets.ModelViewSet):
    serializer_class = P2ArquivosReportSerializer
    def get_queryset(self):
        IDSis = self.request.query_params.get('IDSIS')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSis)
        ObjsRetornar = FilesReportFlex.objects.filter(tb_frf_sys=Sistema)
        return ObjsRetornar

class RetornaStatusPendencyFlex(viewsets.ModelViewSet):
    serializer_class = P2StatusPendencyFlexSerializer
    def get_queryset(self):
        ObjsRetornar = TbStatusPendencyFlex.objects.all()
        return ObjsRetornar

class RetornaPendencyFlexLogsOS(viewsets.ModelViewSet):
    serializer_class = P2PendencyFlexLogsSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_id_so=OS)
        return ObjsRetornar

class RetornaPendencyFlexOS(viewsets.ModelViewSet):
    serializer_class = P2PendencyFlexSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbPendencyFlex.objects.filter(tb_pdf_id_sf__tb_sf_id_so=OS)
        return ObjsRetornar

class P2RetornaSoStatusFlex(viewsets.ModelViewSet):
    serializer_class = P2FlexSoStatusSerializer
    def get_queryset(self):
        ObjsRetornar = TbFlexSoStatus.objects.all()
        return ObjsRetornar

class P2RetornaActiveOSFlex(viewsets.ModelViewSet):
    serializer_class = P2FlexActiveSOSerializer
    def get_queryset(self):
        ObjsRetornar = TbFlexActiveSO.objects.all()
        return ObjsRetornar

class P2RetornaServiceOrder(viewsets.ModelViewSet):
    serializer_class = P2ServiceOrderSerializer
    def get_queryset(self):
        ObjsRetornar = TbServiceOrder.objects.all().order_by("-tb_so_open_date")
        return ObjsRetornar

class P2RetornaActiveOSFlexFilt(viewsets.ModelViewSet):
    serializer_class = P2FlexActiveSOSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbFlexActiveSO.objects.filter(tb_faso_os=OS)
        return ObjsRetornar

class P2RetornaFlexUserOS(viewsets.ModelViewSet):
    # Retorna os usuários da OS atual com o id da OS
    serializer_class = P2FlexUserOSSerializer
    def get_queryset(self):
        IDActOS = self.request.query_params.get('actos')
        AcOS = TbFlexActiveSO.objects.get(tb_faso_id=IDActOS)
        ObjsRetornar = TbFlexUserOS.objects.filter(tb_flx_uos_aos_id=AcOS)
        return ObjsRetornar
        
class P2RetornaFlexUserOS2(viewsets.ModelViewSet):
    # Retorna os usuários da OS atual com o numero da OS
    serializer_class = P2FlexUserOSSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('OS')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        IDActOS = TbFlexActiveSO.objects.get(tb_faso_os=OS)
        AcOS = TbFlexActiveSO.objects.get(tb_faso_id=IDActOS.tb_faso_id)
        ObjsRetornar = TbFlexUserOS.objects.filter(tb_flx_uos_aos_id=AcOS, tb_flx_uos_user__tb_per_status=1).order_by('tb_flx_uos_user__tb_per_name') # Só pega as pessoas que estão ativas
        return ObjsRetornar

class P2RetornaFlexUserOSIDOS(viewsets.ModelViewSet):
    serializer_class = P2FlexUserOSSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('OS')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        IDActOS = TbFlexActiveSO.objects.get(tb_faso_os=OS)
        AcOS = TbFlexActiveSO.objects.get(tb_faso_id=IDActOS.tb_faso_id)
        ObjsRetornar = TbFlexUserOS.objects.filter(tb_flx_uos_aos_id=AcOS, tb_flx_uos_admin=1)
        return ObjsRetornar

class P2RetornaStatusOS(viewsets.ModelViewSet):
    serializer_class = P2FlexSoStatusSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        AcOS = TbFlexActiveSO.objects.get(tb_faso_os=OS)
        ObjsRetornar = TbFlexSoStatus.objects.filter(tb_flex_so_st_id=AcOS.tb_faso_id_stt_os.tb_flex_so_st_id)
        return ObjsRetornar

class P2IdentificadorAtividadeFlex(viewsets.ModelViewSet):
    serializer_class = P2IdentificadorAtividadeFlexSerializer
    def get_queryset(self):
        ObjsRetornar = TbAtividadesIdentificador.objects.order_by('tb_atv_ident_identif', 'tb_atv_ident_descritivo')
        return ObjsRetornar

class P2AtividadesFlex(viewsets.ModelViewSet):
    serializer_class = P2AtividadeFlexSerializer
    def get_queryset(self):
       


        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbAtividadesFlex.objects.filter(tb_atvflex_os=OS).order_by('tb_atvflex_identificador__tb_atv_ident_identif', 'tb_atvflex_serialnumber')
        return ObjsRetornar

class P2AtividadesFlexControlOS(viewsets.ModelViewSet):
    # Para mostrar o número de atividades já criadas na OS
    serializer_class = P2AtividadeFlexControlOSSerializer
    def get_queryset(self):

        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        Atividades = TbAtividadesFlex.objects.filter(tb_atvflex_os=OS, tb_atvflex_revisao=0) #  Só queremos a primeira revisão "tb_atvflex_revisao=0" para trazer valores únicos
    
        return Atividades

class P2AtividadesFlexDash(viewsets.ModelViewSet):
    # Para mostrar o número de atividades realizadas
    serializer_class = P2AtividadeFlexDashSerializer
    def get_queryset(self):

        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        atividades = TbAtividadesFlex.objects.filter(tb_atvflex_os=OS, tb_atvflex_revisao=0) #  Só queremos a primeira revisão "tb_atvflex_revisao=0" para trazer valores únicos

        # Contagem de quantas atividades já foram desenvolvidas até o momento.

        id_criterios = [15, 19]
        id_estudos = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 20]
        id_lista_molas  = [17, 21]
        id_lista_linhas = [13, 22]
        id_lista_juntas = [16, 23]
        id_memoriais = [18, 24]

        numero_criterios = 0
        numero_estudos = 0
        numero_lista_molas = 0
        numero_lista_linhas = 0
        numero_lista_juntas = 0
        numero_memoriais = 0

        for item in atividades:
            if item.tb_atvflex_identificador.tb_atv_ident_id in id_criterios:
                numero_criterios += 1
                continue

            elif item.tb_atvflex_identificador.tb_atv_ident_id in id_estudos:
                numero_estudos += 1
                continue

            elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_molas:
                numero_lista_molas += 1
                continue

            elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_linhas:
                numero_lista_linhas += 1
                continue

            elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_juntas:
                numero_lista_juntas += 1
                continue

            elif item.tb_atvflex_identificador.tb_atv_ident_id in id_memoriais:
                numero_memoriais += 1
    
        return [{'criterios': numero_criterios, 'estudos': numero_estudos, 'lista_molas': numero_lista_molas, 'lista_linhas': numero_lista_linhas, 'lista_juntas': numero_lista_juntas, 'memoriais': numero_memoriais}]


class P2StatusAtividadeFlex(viewsets.ModelViewSet):
    serializer_class = P2StatusAtividadeFlexSerializer
    def get_queryset(self):
        ObjsRetornar = TbAtividadesFlexStatus.objects.all()
        return ObjsRetornar

class P2ArquivosAtividadeFlex(viewsets.ModelViewSet):
    serializer_class = P2ArquivosAtividadeFlexSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbAtividadesFlexArquivos.objects.filter(tb_atvflex_arq_id_atvflex__tb_atvflex_os=OS)
        return ObjsRetornar

class P2AtividadeFlexHourPerson(viewsets.ModelViewSet):
    serializer_class = P2AtividadeFlexHourPersonSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbAtivFlexHourPerson.objects.filter(tb_atvflex_hper_atividade__tb_atvflex_os=OS)
        return ObjsRetornar

class P2AtividadeFlexVinculoPorAtividade(viewsets.ModelViewSet):
    serializer_class = P2AtividadeVinculoSerializer
    def get_queryset(self):
        IDAtividadeFlex = self.request.query_params.get('IDAtividade')
        Atividade = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividadeFlex)
        ObjsRetornar = TbVinculoAtividadeSistema.objects.filter(tb_vc_at_sis_atividade_id=Atividade)
        return ObjsRetornar

class P2AtividadeFlexSistemasR0(viewsets.ModelViewSet):
    serializer_class = P2SistemasSerializer
    def get_queryset(self):
        NUMOS = self.request.query_params.get('os')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        ObjsRetornar = TbSystemFlex.objects.filter(tb_sf_id_so=OS, tb_sf_rev=0)
        return ObjsRetornar

class P2ArquivosAtividadeFlexPorSistema(viewsets.ModelViewSet):
    serializer_class = P2ArquivosAtividadeFlexSerializer
    def get_queryset(self):
        IDSistema = self.request.query_params.get('IDSistema')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema);
        SistemaR0Filt = TbSystemFlex.objects.filter(tb_sf_name=Sistema.tb_sf_name, tb_sf_id_so = Sistema.tb_sf_id_so, tb_sf_rev=0)
        if(len(SistemaR0Filt) == 1):
            SistemaR0 = SistemaR0Filt.first()
            Vinculos = TbVinculoAtividadeSistema.objects.filter(tb_vc_at_sis_sistema_id=SistemaR0).values("tb_vc_at_sis_atividade_id")
            ObjsRetornar = TbAtividadesFlexArquivos.objects.filter(tb_atvflex_arq_id_atvflex__in=Vinculos)
        else:
            ObjsRetornar = TbAtividadesFlexArquivos.objects.none()
        return ObjsRetornar

class CasoDeCargaInim(generics.ListAPIView):
    serializer_class = CasoDeCargaInimSerializer
    def get_queryset(self):
        retornadado = []
        IDInim = self.request.query_params.get('IDInim')
        InfoImp = Infoimports.objects.get(id=IDInim)
        Valores = OutputStress.objects.filter(ddsid=InfoImp).order_by('case').values('case').distinct()
        for mat in Valores:
            retornadado.append({"Caso": mat['case'] })
        return retornadado

class InfoImportsViewSetPorOS(viewsets.ModelViewSet):
    serializer_class = InfoImportsSerializer
    def get_queryset(self):
        OS = self.request.query_params.get('os')
        queryset = Infoimports.objects.filter(os__contains=OS)
        return queryset

class InfoImportsAgendaViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsAgendaSerializer
    def get_queryset(self):
        queryset = InfoimportsAgenda.objects.all()
        return queryset

class InfoImportsAgendaSetImportViewSet(viewsets.ModelViewSet):
    serializer_class = InfoImportsAgendaSerializer
    def get_queryset(self):
        IdAgenda = self.request.query_params.get('IdAgenda')
        Agenda = InfoimportsAgenda.objects.get(InfoImportsAgenda_id=IdAgenda)
        Agenda.InfoImportsAgenda_DataEfetuado = datetime.today()
        Agenda.InfoImportsAgenda_Operacao = "Importado"
        Agenda.save()
        queryset = InfoimportsAgenda.objects.all()
        return queryset

class TbItensTabelaRelatorioViewSet(viewsets.ModelViewSet):
    serializer_class = TbItensTabelaRelatorioSerializer
    def get_queryset(self):
        IDSistema = self.request.query_params.get('IDSistema')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema);
        queryset = TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=Sistema.tb_sf_id_inim, tb_itr_id_sistema=Sistema)
        return queryset

class TbItensTabelaRelatorioInfoImportsViewSet(viewsets.ModelViewSet):
    serializer_class = TbItensTabelaRelatorioSerializer
    def get_queryset(self):
        IDInfoImports = self.request.query_params.get('IDInfoImports')
        InfoImp = Infoimports.objects.get(id=IDInfoImports);
        queryset = TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=InfoImp)
        return queryset
