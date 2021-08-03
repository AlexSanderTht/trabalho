import string
from os import path as ospath
from difflib import SequenceMatcher
import pandas as pd
from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency
from a1hub.utils import Query, return_regex, regex_to_area
from django.db import IntegrityError
from django.utils import timezone
from flexibilidade.models import TbHourPersonFlex, TbPipeFlex, TbSystemFlex,TbPipeFlexHistory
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
    Cell = worksheet.cell(row=NumeroLinha, column=4)
    while (Cell.value != None):
        if (worksheet.cell(row=NumeroLinha, column=11).value != "Preenchimento Exemplo"):
            DadosLinha = {}
            DadosLinha["Sistema"] = worksheet.cell(row=NumeroLinha, column=2).value
            DadosLinha["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
            DadosLinha["TemperaturaProjeto"] = worksheet.cell(row=NumeroLinha, column=4).value
            DadosLinha["TemperaturaOperacao"] = worksheet.cell(row=NumeroLinha, column=5).value
            DadosLinha["PressaoProjeto"] = worksheet.cell(row=NumeroLinha, column=6).value
            DadosLinha["PressaoOperacao"] = worksheet.cell(row=NumeroLinha, column=7).value
            DadosLinha["PressaoHidrostatica"] = worksheet.cell(row=NumeroLinha, column=8).value
            DadosLinha["Area"] = worksheet.cell(row=NumeroLinha, column=9).value
            DadosLinha["Remark"] = worksheet.cell(row=NumeroLinha, column=10).value
            DadosUnicos = {}
            DadosUnicos["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
            if DadosLinha["Linha"] not in LinhasUnicas:
                LinhasUnicas.append(DadosLinha["Linha"])
                Dados.append(DadosLinha)
        NumeroLinha += 1
        Cell = worksheet.cell(row=NumeroLinha, column=4)
    return Dados

@celery.task(bind=True,)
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
    Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_sf_rev'))
    progress_recorder = ProgressRecorder(self)
    cont = 0;
    progress_recorder.set_progress(cont, len(Dados), "Processando..")
    for DadosLinha in Dados:
        cont += 1
        progress_recorder.set_progress(cont, len(Dados), "Processando..")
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
            SistemaLinhaArquivo = next(x for x in Sistemas if x.tb_sf_name == SistemaLinhaArq)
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




def CheckLinhas(self):
    progress_recorder = ProgressRecorder(self)
    cont = 0;
    progress_recorder.set_progress(cont, len(self.DadosLinhas), "Processando..")
    self.InfoLinhas = []
    for DadosLinha in self.DadosLinhas:
        cont += 1
        progress_recorder.set_progress(cont, len(self.DadosLinhas), "Processando..")
        SistemaLinhaArq = DadosLinha['Sistema']
        NomeLinhaArq = DadosLinha['Linha']
        if (len(self.LinhasOS) == 0):
            for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.OSLinha):
                self.LinhasPesquisar.append(LinhaFlex)
            # self.LinhasPesquisar = list(TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_pf_id_sf__tb_sf_rev'))
            self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
        TempProjArq = DadosLinha['TemperaturaProjeto']
        TempOperacaoArq = DadosLinha['TemperaturaOperacao']
        PressaoProjArq = DadosLinha['PressaoProjeto']
        PressaoOperacaoArq = DadosLinha['PressaoOperacao']
        PressaoHidroArq = DadosLinha['PressaoHidrostatica']
        AreaArq = DadosLinha['Area']
        RemarkArq = DadosLinha['Remark']
        InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": self.OSLinha.tb_so_id, "Erros": {}}
        # Início Verificacoes
        # LinhaPipeFlex = TbPipeFlex.objects.filter(tb_pf_tag_flex=NomeLinhaArq, tb_pf_id_sf__tb_sf_id_so=OSLinha).order_by('-tb_pf_id_sf__tb_sf_rev').first()
        LinhaPipeFlex = None;
        if len(self.LinhasPesquisar) > 0:
            for x in self.LinhasPesquisar:
                if x.tb_pf_tag_flex == NomeLinhaArq:
                    LinhaPipeFlex = x;
                    break;
        if (LinhaPipeFlex):
            InfoLinha["ID"] = LinhaPipeFlex.tb_pf_id
            # SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
            SistemaLinhaArquivo = next(x for x in self.Sistemas if x.tb_sf_name == SistemaLinhaArq)
            if (
                    SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name):  # Checagem Sistema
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
            LinhasParecidas = self.ProcuraLinhaSimilar(NomeLinhaArq, 0.85, self.OSLinha)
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
        self.InfoLinhas.append(InfoLinha)


def CheckLinha(self, DadosLinha):
    OS = DadosLinha['OS']
    if (self.OSLinha is None):
        self.OSLinha = TbServiceOrder.objects.get(tb_so_id=OS)
    SistemaLinhaArq = DadosLinha['Sistema']
    NomeLinhaArq = DadosLinha['Linha']
    if (len(self.LinhasOS) == 0):
        for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.OSLinha):
            self.LinhasPesquisar.append(LinhaFlex)
        # self.LinhasPesquisar = list(TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_pf_id_sf__tb_sf_rev'))
        self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
    TempProjArq = DadosLinha['TemperaturaProjeto']
    TempOperacaoArq = DadosLinha['TemperaturaOperacao']
    PressaoProjArq = DadosLinha['PressaoProjeto']
    PressaoOperacaoArq = DadosLinha['PressaoOperacao']
    PressaoHidroArq = DadosLinha['PressaoHidrostatica']
    AreaArq = DadosLinha['Area']
    RemarkArq = DadosLinha['Remark']
    InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": self.OSLinha.tb_so_id, "Erros": {}}
    # Início Verificacoes
    # LinhaPipeFlex = TbPipeFlex.objects.filter(tb_pf_tag_flex=NomeLinhaArq, tb_pf_id_sf__tb_sf_id_so=OSLinha).order_by('-tb_pf_id_sf__tb_sf_rev').first()
    LinhaPipeFlex = None;
    if len(self.LinhasPesquisar) > 0:
        for x in self.LinhasPesquisar:
            if x.tb_pf_tag_flex == NomeLinhaArq:
                LinhaPipeFlex = x;
                break;
    if (LinhaPipeFlex):
        InfoLinha["ID"] = LinhaPipeFlex.tb_pf_id
        # SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
        SistemaLinhaArquivo = next(x for x in self.Sistemas if x.tb_sf_name == SistemaLinhaArq)
        if (
                SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name):  # Checagem Sistema
            InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_id_sf.tb_sf_name,
                                             "ValorNovo": SistemaLinhaArq, "Status": "Aguardando Aprovação"}
        if (LinhaPipeFlex.tb_pf_design_temperature != TempProjArq):  # Checagem Temperatura Design
            InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_temperature,
                                                        "ValorNovo": TempProjArq, "Status": "Aguardando Aprovação"}
        if (LinhaPipeFlex.tb_pf_operation_temperature != TempOperacaoArq):  # Checagem Temperatura Operação
            InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_temperature,
                                                         "ValorNovo": TempOperacaoArq, "Status": "Aguardando Aprovação"}
        if (LinhaPipeFlex.tb_pf_design_pressure != PressaoProjArq):  # Checagem Pressão Projeto
            InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_pressure,
                                                    "ValorNovo": PressaoProjArq, "Status": "Aguardando Aprovação"}
        if (LinhaPipeFlex.tb_pf_operation_pressure != PressaoOperacaoArq):  # Checagem Pressão Operação
            InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_pressure,
                                                     "ValorNovo": PressaoOperacaoArq, "Status": "Aguardando Aprovação"}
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
        LinhasParecidas = self.ProcuraLinhaSimilar(NomeLinhaArq, 0.85, self.OSLinha)
        if (LinhasParecidas is True):
            InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq,
                                               "Status": "Aguardando Aprovação", "ExisteLinhaParecida": True,
                                               "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
        else:
            InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Linha Nova",
                                               "ExisteLinhaParecida": False, "IDLinhaAnterior": "",
                                               "TagLinhaAnterior": "", "IDOS": ""}
        InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": "", "ValorNovo": SistemaLinhaArq, "Status": "VerifLinhaNova"}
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
    return InfoLinha


def ProcuraLinhaSimilar(NomeLinha, Porcentagem, OS, LinhasPesquisar):
    PossuiLinhaParecida = False;
    for Linha in LinhasPesquisar:
        ratio = SequenceMatcher(None, NomeLinha, Linha.tb_pf_tag_flex).ratio()
        if (ratio > Porcentagem):
            PossuiLinhaParecida = True
            break;
    return PossuiLinhaParecida


def AjustarLinha(self, DadosLinha, Person):
    if (self.OSLinha is None):
        self.OSLinha = TbServiceOrder.objects.get(tb_so_id=DadosLinha["IDOS"])
    self.contador += 1;
    if (len(self.Sistemas) == 0):
        self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
    # Criar histórico com versão, dados da linha, data e responsável alteração
    LinhasCriarHistorico = []
    br_tz = pytz.timezone('America/Sao_Paulo')
    try:
        if (DadosLinha['ID'] != None):
            Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['ID'])
        if (DadosLinha['IDOS'] != None):
            OS = self.OSLinha
        for Erro in DadosLinha['Erros']:
            if Erro == "NomeLinha":
                if (DadosLinha['Erros'][Erro]['Status'] == "Linha Nova"):
                    Linha = TbPipeFlex()
                    Linha.tb_pf_id_st = self.StatusF0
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
                    for sis in self.Sistemas:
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
                            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas,
                                                     tb_wsf_calc_lines=TotalLinhas)
                            WSFNV.save()
                    else:
                        SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo'], tb_sf_id_so=OS,
                                                tb_sf_rev=0)
                        SistNovo.save()
                        StatusZero = self.StatusF0
                        FlexTime = TbSystemFlexTime()
                        FlexTime.tb_sft_id_st = StatusZero
                        FlexTime.tb_sft_id_sf = SistNovo
                        FlexTime.tb_sft_time_update = datetime.now(br_tz)
                        FlexTime.save()
                        Linha.tb_pf_id_sf = SistNovo
                        WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
                        WSFNV.save()
                    Linha.save()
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
                    Linha.tb_pf_remark += ", " + DadosLinha['Erros']['Remark']['ValorNovo']
                    # Quando mudar somente o remark, concatenar sem criar histórico
                elif Erro == "Sistema":
                    if DadosLinha['ID'] not in LinhasCriarHistorico:
                        LinhasCriarHistorico.append(DadosLinha['ID'])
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
                                                tb_sf_id_so=OS.tb_so_id, tb_sf_rev=0)
                        SistNovo.save()
                        StatusZero = self.StatusF0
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
        return str(e)