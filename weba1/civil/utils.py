# Crie aqui as funções úteis aos vários aplicativos
from a1hub.utils import ProgressTask
from celery_progress.backend import ProgressRecorder
from time import sleep
from celery import shared_task
from .models import CadastroAtividadeLote
import openpyxl

class A1Civ(ProgressTask):

    def __call__(self, *args, **kwargs):
        self.progress = ProgressRecorder(self)
        self.start_task()
        return self.run(*args, **kwargs)

    def __init__(self):
        pass
    @staticmethod
    def cad_lote(self):
        CadastroLote = CadastroAtividadeLote.objects.get(id=31)
        excel_file = CadastroLote.ArquivoExcel
        wb = openpyxl.load_workbook(excel_file, data_only=True)
        Dados = []
        worksheet = wb[wb.sheetnames[0]]
        NumeroLinha = 11
        NumeroColuna = 1
        Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)
        while(Cell.value != None):
            DadosLinha = {}
            DadosLinha["Nlinha"] = worksheet.cell(row=NumeroLinha, column=1).value
            DadosLinha["Disciplina"] = worksheet.cell(row=NumeroLinha, column=2).value
            DadosLinha["Status"] = worksheet.cell(row=NumeroLinha, column=3).value
            DadosLinha["CodDoc"] = worksheet.cell(row=NumeroLinha, column=4).value
            DadosLinha["Rev"] = worksheet.cell(row=NumeroLinha, column=5).value
            DadosLinha["QtdDes"] = worksheet.cell(row=NumeroLinha, column=6).value
            DadosLinha["TagRefe"] = worksheet.cell(row=NumeroLinha, column=7).value
            DadosLinha["ComentCliente"] = worksheet.cell(row=NumeroLinha, column=8).value
            DadosLinha["StatusPDMS"] = worksheet.cell(row=NumeroLinha, column=9).value
            DadosLinha["AreaProjeto"] = worksheet.cell(row=NumeroLinha, column=10).value
            DadosLinha["DescObs"] = worksheet.cell(row=NumeroLinha, column=11).value
            DadosLinha["TipoDoc"] = worksheet.cell(row=NumeroLinha, column=12).value
            DadosLinha["Finalidade"] = worksheet.cell(row=NumeroLinha, column=13).value
            DadosLinha["DataEstudo"] = worksheet.cell(row=NumeroLinha, column=14).value
            DadosLinha["RespEstudo"] = worksheet.cell(row=NumeroLinha, column=15).value
            DadosLinha["DataCalculo"] = worksheet.cell(row=NumeroLinha, column=17).value
            DadosLinha["RespCalculo"] = worksheet.cell(row=NumeroLinha, column=18).value
            DadosLinha["DataModelo"] = worksheet.cell(row=NumeroLinha, column=20).value
            DadosLinha["RespModelo"] = worksheet.cell(row=NumeroLinha, column=21).value
            DadosLinha["DataDocumento"] = worksheet.cell(row=NumeroLinha, column=23).value
            DadosLinha["RespDocumento"] = worksheet.cell(row=NumeroLinha, column=24).value
            DadosLinha["DataVerificacao"] = worksheet.cell(row=NumeroLinha, column=26).value
            DadosLinha["RespVerificacao"] = worksheet.cell(row=NumeroLinha, column=27).value
            DadosLinha["DataIntegracao"] = worksheet.cell(row=NumeroLinha, column=29).value
            DadosLinha["RespIntegracao"] = worksheet.cell(row=NumeroLinha, column=30).value
            DadosLinha["DataEmissao"] = worksheet.cell(row=NumeroLinha, column=32).value
            DadosLinha["ResponsavelEmissao"] = worksheet.cell(row=NumeroLinha, column=33).value
            DadosLinha["Status"] = worksheet.cell(row=NumeroLinha, column=34).value
            Dados.append(DadosLinha)
            NumeroLinha += 1
            Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)

            print(DadosLinha)
        #self.new_progress(2)
        #self.update_progress(0, 'Verifica se tem documentos em pendência.')
        #sleep(10)
        #self.update_progress(1, 'Verifica se tem documentos em pendência.')
        #sleep(10)
        #self.update_progress(2, 'Verifica se tem documentos em pendência.')
        pass


@shared_task(bind=True, base=A1Civ, name='import_lote_civ')
def task_civil_lote(self, duration, *args, **kwargs):
    print(duration)
    return self.cad_lote()

