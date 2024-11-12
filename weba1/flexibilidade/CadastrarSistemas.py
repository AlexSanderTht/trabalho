import string
from os import path as ospath
from difflib import SequenceMatcher
import pandas as pd
from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency
from a1hub.utils import Query, return_regex, regex_to_area
from django.db import IntegrityError
from django.utils import timezone
from flexibilidade.models import TbHourPersonFlex, TbPipeFlex, TbSystemFlex,TbPipeFlexHistory, TbPipeFlexTime
from intranet.utils import Person
from tubulacao.models import TbStatus
from tubulacao.utils import Pipe
from a1hub.models import TbPerson, TbTool, TbToolAccess
from .models import TbSystemFlex, TbWorkSystemFlex, TbSystemFlexTime, TbPipeFlex, TbPendencyFlex, TbPendencyFlexLogs
from .models import TbStatusPendencyFlex
from a1hub.utils import env_mail
from datetime import timedelta, datetime
import celery
import pytz
import openpyxl
from celery_progress.backend import ProgressRecorder
from celery import Celery, Task, shared_task
app = Celery()

def ConverterDadosArquivo(Arquivo):
    wb = openpyxl.load_workbook(Arquivo, data_only=True)
    Dados = []
    LinhasUnicas = []
    worksheet = wb[wb.sheetnames[0]]
    NumeroLinha = 2
    Cell = worksheet.cell(row=NumeroLinha, column=3)
    while (Cell.value != None):
        if (worksheet.cell(row=NumeroLinha, column=10).value != "Preenchimento Exemplo"):
            DadosLinha = {}
            DadosLinha["Sistema"] = worksheet.cell(row=NumeroLinha, column=2).value
            DadosLinha["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value

            DadosLinha["TemperaturaProjeto"] = worksheet.cell(row=NumeroLinha, column=4).value
            if(worksheet.cell(row=NumeroLinha, column=4).value == ''): DadosLinha["TemperaturaProjeto"] = None

            DadosLinha["TemperaturaOperacao"] = worksheet.cell(row=NumeroLinha, column=5).value
            if(worksheet.cell(row=NumeroLinha, column=5).value == ''): DadosLinha["TemperaturaOperacao"] = None

            DadosLinha["PressaoProjeto"] = worksheet.cell(row=NumeroLinha, column=6).value
            if(worksheet.cell(row=NumeroLinha, column=6).value == ''): DadosLinha["PressaoProjeto"] = None

            DadosLinha["PressaoOperacao"] = worksheet.cell(row=NumeroLinha, column=7).value
            if(worksheet.cell(row=NumeroLinha, column=7).value == ''): DadosLinha["PressaoOperacao"] = None

            DadosLinha["PressaoHidrostatica"] = worksheet.cell(row=NumeroLinha, column=8).value
            if( worksheet.cell(row=NumeroLinha, column=8).value == ''): DadosLinha["PressaoHidrostatica"] = None

            DadosLinha["Area"] = worksheet.cell(row=NumeroLinha, column=9).value
            if(worksheet.cell(row=NumeroLinha, column=9).value == ''): DadosLinha["Area"] = None

            DadosLinha["Remark"] = worksheet.cell(row=NumeroLinha, column=10).value
            if(worksheet.cell(row=NumeroLinha, column=10).value == ''): DadosLinha["Remark"] = None
            DadosUnicos = {}
            DadosUnicos["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
            if DadosLinha["Linha"] not in LinhasUnicas:
                LinhasUnicas.append(DadosLinha["Linha"])
                Dados.append(DadosLinha)
        NumeroLinha += 1
        Cell = worksheet.cell(row=NumeroLinha, column=3)
    return Dados

@shared_task(bind=True,)
def RetornarDadosArquivo(self, Dados, OS):
    OSLinha = TbServiceOrder.objects.get(tb_so_id=OS);
    # wb = openpyxl.load_workbook(Arquivo, data_only=True)
    # Dados = []
    # LinhasUnicas = []
    # worksheet = wb[wb.sheetnames[0]]
    # NumeroLinha = 2
    # InfoLinhas = []
    # Cell = worksheet.cell(row=NumeroLinha, column=4)
    # while (Cell.value != None):
    #     if (worksheet.cell(row=NumeroLinha, column=11).value != "Preenchimento Exemplo"):
    #         DadosLinha = {}
    #         DadosLinha["Sistema"] = worksheet.cell(row=NumeroLinha, column=2).value
    #         DadosLinha["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
    #         DadosLinha["TemperaturaProjeto"] = worksheet.cell(row=NumeroLinha, column=4).value
    #         DadosLinha["TemperaturaOperacao"] = worksheet.cell(row=NumeroLinha, column=5).value
    #         DadosLinha["PressaoProjeto"] = worksheet.cell(row=NumeroLinha, column=6).value
    #         DadosLinha["PressaoOperacao"] = worksheet.cell(row=NumeroLinha, column=7).value
    #         DadosLinha["PressaoHidrostatica"] = worksheet.cell(row=NumeroLinha, column=8).value
    #         DadosLinha["Area"] = worksheet.cell(row=NumeroLinha, column=9).value
    #         DadosLinha["Remark"] = worksheet.cell(row=NumeroLinha, column=10).value
    #         DadosUnicos = {}
    #         DadosUnicos["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
    #         if DadosLinha["Linha"] not in LinhasUnicas:
    #             LinhasUnicas.append(DadosLinha["Linha"])
    #             Dados.append(DadosLinha)
    #     NumeroLinha += 1
    #     Cell = worksheet.cell(row=NumeroLinha, column=4)
    LinhasPesquisar = []
    InfoLinhas = []
    for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha):
        LinhasPesquisar.append(LinhaFlex)
    progress_recorder = ProgressRecorder(self)
    cont = 0;
    progress_recorder.set_progress(cont, len(Dados), "Processando linha {n} de {tot} ..".format(n=cont, tot=len(Dados)))
    for DadosLinha in Dados:
        cont += 1
        progress_recorder.set_progress(cont, len(Dados), "Processando linha {n} de {tot} ..".format(n=cont, tot=len(Dados)))
        SistemaLinhaArq = DadosLinha['Sistema']
        NomeLinhaArq = DadosLinha['Linha']
        TempProjArq = DadosLinha['TemperaturaProjeto']
        TempOperacaoArq = DadosLinha['TemperaturaOperacao']
        PressaoProjArq = DadosLinha['PressaoProjeto']
        PressaoOperacaoArq = DadosLinha['PressaoOperacao']
        PressaoHidroArq = DadosLinha['PressaoHidrostatica']
        AreaArq = DadosLinha['Area']
        RemarkArq = DadosLinha['Remark']
        InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": OSLinha.tb_so_id, "Erros": {}}
        LinhaPipeFlex = None;
        if len(LinhasPesquisar) > 0:
            for x in LinhasPesquisar:
                if x.tb_pf_tag_flex == NomeLinhaArq:
                    LinhaPipeFlex = x;
                    break;
        if (LinhaPipeFlex):
            InfoLinha["ID"] = LinhaPipeFlex.tb_pf_id
            # SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
            SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_name=SistemaLinhaArq).first()
            if (SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name):  # Checagem Sistema
                InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_id_sf.tb_sf_name,
                                                 "ValorNovo": SistemaLinhaArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_design_temperature != TempProjArq):  # Checagem Temperatura Design
                InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_temperature,
                                                            "ValorNovo": TempProjArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_operation_temperature != TempOperacaoArq):  # Checagem Temperatura Operação
                InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_temperature,
                                                             "ValorNovo": TempOperacaoArq,
                                                             "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_design_pressure != PressaoProjArq):  # Checagem Pressão Projeto
                InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_pressure,
                                                        "ValorNovo": PressaoProjArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_operation_pressure != PressaoOperacaoArq):  # Checagem Pressão Operação
                InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_pressure,
                                                         "ValorNovo": PressaoOperacaoArq,
                                                         "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_test_pressure != PressaoHidroArq):  # Checagem Pressão Hidrostática
                InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_test_pressure,
                                                      "ValorNovo": PressaoHidroArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_area != AreaArq):  # Checagem Área
                InfoLinha["Erros"]["Area"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_area, "ValorNovo": AreaArq,
                                              "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_remark != RemarkArq):  # Checagem Remark
                InfoLinha["Erros"]["Remark"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_remark, "ValorNovo": RemarkArq,
                                                "Status": "Aguardando Aprovação"}
        else:
            LinhasParecidas = ProcuraLinhaSimilar(NomeLinhaArq, 0.85, OSLinha, LinhasPesquisar)
            if (LinhasParecidas is True):
                InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq,
                                                   "Status": "Aguardando Aprovação", "ExisteLinhaParecida": True,
                                                   "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
            else:
                InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Linha Nova",
                                                   "ExisteLinhaParecida": False, "IDLinhaAnterior": "",
                                                   "TagLinhaAnterior": "", "IDOS": ""}
            InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": "", "ValorNovo": SistemaLinhaArq,
                                             "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": "", "ValorNovo": TempProjArq,
                                                        "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": "", "ValorNovo": TempOperacaoArq,
                                                         "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": "", "ValorNovo": PressaoProjArq,
                                                    "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": "", "ValorNovo": PressaoOperacaoArq,
                                                     "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": "", "ValorNovo": PressaoHidroArq,
                                                  "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["Area"] = {"ValorAntigo": "", "ValorNovo": AreaArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["Remark"] = {"ValorAntigo": "", "ValorNovo": RemarkArq, "Status": "VerifLinhaNova"}
            # aguardar comentários Fernando
        InfoLinhas.append(InfoLinha)
    return InfoLinhas

def ProcuraLinhaSimilar(NomeLinha, Porcentagem, OS, LinhasPesquisar):
    PossuiLinhaParecida = False;
    for Linha in LinhasPesquisar:
        ratio = SequenceMatcher(None, NomeLinha, Linha.tb_pf_tag_flex).ratio()
        if (ratio > Porcentagem):
            PossuiLinhaParecida = True
            break;
    return PossuiLinhaParecida

@shared_task(bind=True,)
def AjustarLinhas(self, DadosLinhas, Username, IDOS):
    Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
    progress_recorder = ProgressRecorder(self)
    cont = 0;
    progress_recorder.set_progress(cont, len(DadosLinhas), "Processando linha {n} de {tot} ..".format(n=cont, tot=len(DadosLinhas)))
    OSLinha = TbServiceOrder.objects.get(tb_so_id=IDOS)
    StatusZero = TbStatus.objects.get(tb_st_work_status="Aguardando Tubulação (F0)")
    Erros = []
    for DadosLinha in DadosLinhas:
        Sistemas = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_sf_rev')
        cont += 1;
        progress_recorder.set_progress(cont, len(DadosLinhas),"Processando linha {n} de {tot} ..".format(n=cont, tot=len(DadosLinhas)))
        # Criar histórico com versão, dados da linha, data e responsável alteração
        LinhasCriarHistorico = []
        br_tz = pytz.timezone('America/Sao_Paulo')
        try:
            if (DadosLinha['ID'] != None):
                Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['ID'])
            if (DadosLinha['IDOS'] != None):
                OS = OSLinha
            for Erro in DadosLinha['Erros']:
                if Erro == "NomeLinha":
                    if (DadosLinha['Erros'][Erro]['Status'] == "Linha Nova"):
                        Linha = TbPipeFlex()
                        Linha.tb_pf_id_st = StatusZero
                        Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo'];
                        try:
                            pp = Pipe(DadosLinha['Erros'][Erro]['ValorNovo'], OS.tb_so_id);
                            PipeMain, PipePart = pp.select_id_pipe()
                        except:
                            PipePart = None
                        if PipePart:
                            Linha.tb_pf_id_pp = PipePart
                        Linha.tb_pf_design_temperature = DadosLinha['Erros']['TemperaturaProjeto']['ValorNovo']
                        Linha.tb_pf_operation_temperature = DadosLinha['Erros']['TemperaturaOperacao']['ValorNovo']
                        Linha.tb_pf_design_pressure = DadosLinha['Erros']['PressaoProjeto']['ValorNovo']
                        Linha.tb_pf_operation_pressure = DadosLinha['Erros']['PressaoOperacao']['ValorNovo']
                        Linha.tb_pf_test_pressure = DadosLinha['Erros']['PressaoHidro']['ValorNovo']
                        Linha.tb_pf_remark = DadosLinha['Erros']['Remark']['ValorNovo']
                        Linha.tb_pf_area = DadosLinha['Erros']['Area']['ValorNovo']
                        IDSIS = None
                        for sis in Sistemas:
                            if (sis.tb_sf_name == DadosLinha['Erros']['Sistema']['ValorNovo']):
                                IDSIS = sis.tb_sf_id;
                                break;
                        # Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo']).order_by('-tb_sf_rev').first()
                        # if Sist:
                        if IDSIS:
                            Linha.tb_pf_id_sf = TbSystemFlex.objects.get(tb_sf_id=IDSIS)
                            WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Linha.tb_pf_id_sf).first()
                            if (WorkSystemFlexNovo):
                                WorkSystemFlexNovo.tb_wsf_total_lines += 1
                                WorkSystemFlexNovo.save()
                            else:
                                TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))

                                WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas+1,
                                                         tb_wsf_calc_lines=TotalLinhas+1)

                                WSFNV.save()
                        else:
                            SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo'], tb_sf_id_so=OS,
                                                    tb_sf_rev=0)
                            SistNovo.save()
                            FlexTime = TbSystemFlexTime()
                            FlexTime.tb_sft_id_st = StatusZero
                            FlexTime.tb_sft_id_sf = SistNovo
                            FlexTime.tb_sft_time_update = datetime.now(br_tz)
                            FlexTime.save()
                            Linha.tb_pf_id_sf = SistNovo
                            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
                            WSFNV.save()
                        Linha.save()
                        PipeFlexTime = TbPipeFlexTime()
                        PipeFlexTime.tb_pft_id_st = StatusZero
                        PipeFlexTime.tb_pft_id_pf = Linha
                        PipeFlexTime.tb_pft_time_update = datetime.now(br_tz)
                        PipeFlexTime.tb_pft_id_so = OS
                        PipeFlexTime.save()
                        if Linha.tb_pf_id not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(Linha.tb_pf_id)
                    else:
                        Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['Erros'][Erro]['IDLinhaAnterior'])
                        Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                        if Linha.tb_pf_id not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(Linha.tb_pf_id)
                elif DadosLinha['Erros'][Erro]['Status'] == "Aprovado":
                    if (Erro == "Remark" and len(DadosLinha['Erros']) == 1):
                        if(DadosLinha['Erros']['Remark']['ValorNovo'] != None):
                            if(Linha.tb_pf_remark is None):
                                Linha.tb_pf_remark = DadosLinha['Erros']['Remark']['ValorNovo']
                            else:
                                Linha.tb_pf_remark += ", " + DadosLinha['Erros']['Remark']['ValorNovo']
                            Linha.save()
                            if DadosLinha['ID'] not in LinhasCriarHistorico:
                                LinhasCriarHistorico.append(DadosLinha['ID'])
                        # Quando mudar somente o remark, concatenar sem criar histórico
                    elif Erro == "Sistema":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Sist = None
                        Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id,
                                                           tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo']).order_by(
                            '-tb_sf_rev').first()
                        if Sist:
                            SistAntigo = Linha.tb_pf_id_sf
                            WorkSystemFlexAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistAntigo)
                            WorkSystemFlexAntigo.tb_wsf_total_lines -= 1
                            WorkSystemFlexAntigo.tb_wsf_calc_lines -= 1
                            WorkSystemFlexAntigo.save();
                            Linha.tb_pf_id_sf = Sist
                            Linha.save()
                            WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Sist).first()
                            if (WorkSystemFlexNovo):
                                WorkSystemFlexNovo.tb_wsf_total_lines += 1
                                WorkSystemFlexAntigo.tb_wsf_calc_lines += 1
                                WorkSystemFlexNovo.save()
                            else:
                                TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))
                                WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas,
                                                         tb_wsf_calc_lines=TotalLinhas)
                                WSFNV.save()
                        else:
                            SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo'],
                                                    tb_sf_id_so=OS, tb_sf_rev=0)
                            SistNovo.save()
                            FlexTime = TbSystemFlexTime()
                            FlexTime.tb_sft_id_st = StatusZero
                            FlexTime.tb_sft_id_sf = SistNovo
                            FlexTime.tb_sft_time_update = datetime.now(br_tz)
                            FlexTime.save()
                            Linha.tb_pf_id_sf = SistNovo
                            Linha.save()
                            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
                            WSFNV.save()
                    elif Erro == "TemperaturaProjeto":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_design_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "TemperaturaOperacao":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_operation_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoProjeto":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_design_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoOperacao":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_operation_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoHidro":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_test_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "Remark":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_remark = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "Area":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_area = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
            for ID in LinhasCriarHistorico:
                if(ID):
                    Linha = TbPipeFlex.objects.get(tb_pf_id=ID)
                    Historico = TbPipeFlexHistory()
                    Historico.PipeFlex = Linha
                    Historico.NomeLinha = Linha.tb_pf_tag_flex
                    Historico.Sistema = Linha.tb_pf_id_sf.tb_sf_name
                    Historico.TemperaturaProjeto = Linha.tb_pf_design_temperature
                    Historico.TemperaturaOperacao = Linha.tb_pf_operation_temperature
                    Historico.PressaoProjeto = Linha.tb_pf_design_pressure
                    Historico.PressaoOperacao = Linha.tb_pf_operation_pressure
                    Historico.PressaoHidrostatica = Linha.tb_pf_test_pressure
                    Historico.Remark = Linha.tb_pf_remark
                    Historico.Area = Linha.tb_pf_area
                    Historico.Responsavel = Person
                    Historico.DataAlteracao = datetime.now(br_tz)
                    Historico.save()
        except IntegrityError as e:
            Erros.append(str(e))
    return Erros
