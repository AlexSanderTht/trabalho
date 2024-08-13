from datetime import datetime
import ezdxf
from PyPDF2 import PdfFileWriter, PdfFileReader
from comtypes import CoInitialize
from ezdxf.addons import Importer
import os
from pdfrw import PdfReader, PdfWriter
from win32com.client import Dispatch


base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def settings_pdf(inpfn):
    """
    Essa função modifica as caracterísicas do PDF, o deixando no formato da A1Engenharia.
    @input inpfn: STR
        Caminho do pdf a ser configurado.
    @output: None
        Contudo, converte o arquivo selecionado.
    """
    trailer = PdfReader(inpfn)
    trailer.Info.Title = 'Documento de Engenharia gerado pela A1 Engenharia'
    trailer.Info.Producer = "A1 Engenharia"
    trailer.Info.Author = "A1 Engenharia"
    trailer.Info.Creator = "A1 Ferramentas"
    trailer.Info.Subject = "Documento de projeto"
    trailer.Info.Keywords = "Documento Criado Pelo servidor da A1 Engenharia"
    trailer.Info.CreationDate = datetime.strftime(datetime.now(), 'D:%Y%m%d%H%M%SZ')
    trailer.Info.ModDate = datetime.strftime(datetime.now(), 'D:%Y%m%d%H%M%SZ')
    PdfWriter(inpfn, trailer=trailer).write()


def path_format(path):
    """
    Verifica se é um arquivo ou uma pasta.
    """
    if os.path.isfile(path):
        list_dir = [os.path.basename(path)]
        path = os.path.dirname(path)
    elif os.path.isdir(path):
        list_dir = os.listdir(path)
    else:
        raise Exception('path deve ser um arquivo ou diretório.')
    return list_dir, path


def a1cad():
    source = ezdxf.readfile(r'C:\Users\alexandre.heliezel\Desktop\top\Bandeja_P.dxf')

    if 'leito' not in source.blocks:
        print("Bloco 'leito' não definido.")
        exit()

    target = ezdxf.readfile(r'C:\Users\alexandre.heliezel\Desktop\top\SX-WC203XXDP.dxf')

    importer = Importer(source, target)
    importer.import_block('leito')

    msp = target.modelspace()

    msp.add_blockref('leito', insert=(70, 190))
    target.saveas('merged.dxf')

    def dwg_to_pdf(path, model_pass=False):
        CoInitialize()
        dsapp = Dispatch('DraftSight.Application')
        # dsapp.DisplayAlerts = False
        dsapp.Visible = True
        c = 0
        tmp = r'C:\Users\alexandre.heliezel\Desktop\TESTE'
        list_dir, path = path_format(path)
        pdf_list = []
        for file in list_dir:
            book = PdfFileWriter()
            pdf_file = os.path.join(tmp, file).replace(file[-4:], ".pdf")
            pdf_list.append(pdf_file)
            file = os.path.join(path, file)
            if 'dxf' in file:
                dsdoc = dsapp.OpenDocument2(file, 0, 0)  # Default, Default.
                name_list = [x.Name for x in dsdoc.GetSheets()[:1]]
                for name in name_list:
                    if not (model_pass and name == 'Model'):
                        this_pdf = pdf_file.replace('.pdf', f'{name}.pdf')
                        dsdoc.GetSheet(name).Activate()
                        # alterar todos os textos para o text_type
                        settings = dsapp.GetPrintManager()
                        settings.SetSheets([name])
                        settings.Printer = 'PDF'
                        settings.Quality = 4  # Normal 300dpi
                        #settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
                        settings.StyleTable = r'C:\Program Files\Dassault Systemes\DraftSight\Default Files\Print Styles\Grayscale.ctb'
                        settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
                        settings.Orientation = 1  # 0 para Paisagem, 1 para Retrato
                        settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
                        # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
                        settings.scaleToFit = True
                        settings.PrintOnCenter = True
                        settings.PrintSheetLast = True
                        settings.HideGeometryOnSheet = False
                        settings.PrintOut(1, this_pdf)  # N copies.
                        pdf_reader = PdfFileReader(this_pdf)
                        page = pdf_reader.getPage(0)
                        book.addPage(page)
                dsapp.CloseDocument(dsdoc.GetPathName(), True)
                with open(pdf_file, 'wb') as fh:  # Cria o book na pasta
                    book.write(fh)
            c += 1
            return pdf_list

    dwg_to_pdf(path=r'C:\A1Fer\htdocs\a1ferramentas\weba1\a1hub\merged.dxf')


a1cad()

# procurar export draftsight
