from datetime import datetime
from os import listdir, path as ospath

from PyPDF2 import PdfFileWriter, PdfFileReader
from a1hub.utils import create_path, zip_path
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from comtypes import CoInitialize, client
from pdf2image import convert_from_path
from pdfrw import PdfReader, PdfWriter
from win32com.client import Dispatch
import pypdfium2 as pdfium


base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
poppler_path = ospath.join(base_dir, 'poppler-0.68.0', 'bin')


def path_format(path):
    """
    Verifica se é um arquivo ou uma pasta.
    """
    if ospath.isfile(path):
        list_dir = [ospath.basename(path)]
        path = ospath.dirname(path)
    elif ospath.isdir(path):
        list_dir = listdir(path)
    else:
        raise Exception('path deve ser um arquivo ou diretório.')
    return list_dir, path


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def dxf_to_dwg(self, path):
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 1, 'Abrindo o draftisght')
    CoInitialize()
    dsapp = Dispatch('DraftSight.Application')
    dsapp.Visible = True
    c = 0
    tmp = create_path()
    list_dir, path = path_format(path)
    progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    for file in list_dir:
        dwg_file = ospath.join(tmp, file).replace(file[-4:], ".dwg")
        file = ospath.join(path, file)
        if 'dxf' in file:
            dsdoc = dsapp.OpenDocument2(file, 0, 0)  # Default, Default.
            name = dsdoc.GetSheets()[0].Name  # Model
            dsdoc.GetSheet(name).Activate()
            dsdoc.SaveAs2(dwg_file, 4, True)  # dsDocumentSaveAs_R2000_R2002_DWG 4
            dsapp.CloseDocument(dsdoc.GetPathName(), True)
        c += 1
        progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    zip_file = zip_path(tmp)
    return zip_file


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def dwg_to_pdf(self, path, model_pass=False, orientation=1):
    if self.request.called_directly:
        task = False
    else:
        task = True
    if task:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, 1, 'Abrindo o draftisght')
    CoInitialize()
    dsapp = Dispatch('DraftSight.Application')
    #dsapp.DisplayAlerts = False
    dsapp.Visible = True
    c = 0
    tmp = create_path()
    list_dir, path = path_format(path)
    pdf_list = []
    if task:
        progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    for file in list_dir:
        book = PdfFileWriter()
        pdf_file = ospath.join(tmp, file).replace(file[-4:], ".pdf")
        pdf_list.append(pdf_file)
        file = ospath.join(path, file)
        if 'dwg' in file:
            dsdoc = dsapp.OpenDocument2(file, 0, 0)  # Default, Default.
            name_list = [x.Name for x in dsdoc.GetSheets()[:1]]
            for name in name_list:
                if name == 'Model':
                    this_pdf = pdf_file.replace('.pdf', f'{name}.pdf')
                    dsdoc.GetSheet(name).Activate()
                    # alterar todos os textos para o text_type
                    settings = dsapp.GetPrintManager()
                    settings.SetSheets([name])
                    settings.Printer = 'PDF'
                    settings.Quality = 4  # Normal 300dpi
                    settings.PaperSize = "ISO_expand_A1_(841.00_x_594.00_MM)"
                    settings.StyleTable = r'C:\Program Files\Dassault Systemes\DraftSight\Default Files\Print Styles\monochrome.ctb'
                    settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
                    settings.Orientation = 0  # Portrait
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
        settings_pdf(pdf_file)  # Configura o pdf para ter os dados de origem na a1engenharia
        if task:
            progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    zip_file = zip_path(tmp)
    if task:
        return zip_file
    else:
        return pdf_list


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def dwg_to_pdf_without_scale(self, path, config_printer=None):
    scaleToFit = False
    PrintOnCenter = False
    if config_printer:
        orientation = config_printer['orientation']
        upper_x = config_printer['x_len']
        upper_y = config_printer['y_len']
        paper_size = config_printer['paper_siz']
        paper_name = config_printer['paper_name']
        if paper_name == 'A0':
            scaleToFit = True
            PrintOnCenter = True
    else:
        orientation = 0
        upper_x = 2384
        upper_y = 1684
        paper_size = 'ISO_full_bleed_A1_(841.00_x_594.00_MM)'

    if self.request.called_directly:
        task = False
    else:
        task = True
    if task:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, 1, 'Abrindo o draftisght')

    CoInitialize()
    dsapp = Dispatch('DraftSight.Application')
    #dsapp.DisplayAlerts = False
    dsapp.Visible = True
    c = 0
    tmp = create_path()
    list_dir, path = path_format(path)
    pdf_list = []
    if task:
        progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    for file in list_dir:
        book = PdfFileWriter()
        pdf_file = ospath.join(tmp, file).replace(file[-4:], ".pdf")
        pdf_list.append(pdf_file)
        file = ospath.join(path, file)
        if 'dwg' in file:
            dsdoc = dsapp.OpenDocument2(file, 0, 0)  # Default, Default.
            name_list = [x.Name for x in dsdoc.GetSheets()[:1]]
            for name in name_list:
                if name == 'Model':
                    this_pdf = pdf_file.replace('.pdf', f'{name}.pdf')
                    dsdoc.GetSheet(name).Activate()
                    # alterar todos os textos para o text_type
                    settings = dsapp.GetPrintManager()
                    settings.SetSheets([name])
                    settings.Printer = 'PDF'
                    settings.Quality = 4  # Normal 300dpi
                    settings.PaperSize = f"{paper_size}"
                    settings.StyleTable = r'C:\Program Files\Dassault Systemes\DraftSight\Default Files\Print Styles\monochrome.ctb'
                    settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
                    settings.Orientation = orientation  # Portrait
                    settings.SetPrintRange(1, '', False, 0.0, 0.0, upper_x, upper_y)
                    # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
                    settings.scaleToFit = scaleToFit
                    settings.PrintOnCenter = PrintOnCenter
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
        settings_pdf(pdf_file)  # Configura o pdf para ter os dados de origem na a1engenharia
        if task:
            progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    zip_file = zip_path(tmp)
    if task:
        return zip_file
    else:
        return pdf_list


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def pdf_merge(self, path):
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 1, 'Agrupando arquivos')
    # Função brabíssima que mescla os PDFs, gerando o book
    book = PdfFileWriter()  # Cria variável do book
    list_dir, path = path_format(path)
    list_dir.sort()
    c=0
    progress_recorder.set_progress(c, len(list_dir), 'Criando arquivo agrupado')
    pasta_pdfs = [f.lower() for f in list_dir]
    for pdf in pasta_pdfs:  # Varre pdf por pdf e insere no book
        if '.pdf' in pdf:
            try:
                pdf_reader = PdfFileReader(ospath.join(path, pdf), strict=False)
                if pdf_reader.isEncrypted:
                    pdf_reader.decrypt('')
                for page in range(pdf_reader.getNumPages()):  # Varre as páginas do pdf em questão
                    book.addPage(pdf_reader.getPage(page))
            except Exception as ex:  # Não mescla caso tenha ocorrido erro, contudo não trava o usuário por conta de um único arquivo
                print(ex)
        c+=1
        progress_recorder.set_progress(c, len(list_dir), 'Criando arquivo agrupado')
    progress_recorder.set_progress(0, 1, 'Salvando arquivo')
    tmp = create_path()
    file_out = ospath.join(tmp, 'pdf_merged.pdf')
    with open(file_out, 'wb') as fh:  # Cria o book na pasta
        book.write(fh)
    settings_pdf(file_out)
    zip_file = zip_path(tmp)
    progress_recorder.set_progress(1, 1, 'Salvando arquivo')
    return zip_file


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


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def convert_pdf_jpeg(self, pdf, modo=False, last_page=None):
    """
    Recebe um pdf e retorna o caminho do arquivo convertido em imagem (JPEG)
    """

    pages = convert_from_path(pdf, poppler_path=poppler_path, single_file=modo, last_page=last_page, dpi=600)  # Converte pdf para imagem
    pg = 0
    arq_pgs = []  # lista das páginas do arquivo
    for page in pages:
        pg += 1  # Incrementa a página
        fileimg = pdf.replace(pdf[-4:], f'_{pg}.jpeg')  # Cria a imagem da página 'c'
        arq_pgs.append(fileimg)  # Adiciona página às páginas do arquivo
        page.save(fileimg, "JPEG")
        if modo: #Se o modo for ativado, retorna só a primeira página do arquivo
            return fileimg #Faz só a primeira página

    return arq_pgs #Retorna o caminho completo

@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def convert_pdf_jpeg_2(self, pdf, modo=False):
    pdf_new = pdfium.PdfDocument(pdf)
    arq_pgs = []  # lista das páginas do arquivo
    for n_page in range(0, len(pdf_new)):
        page = pdf_new.get_page(n_page)
        pil_image = page.render(
            scale=3000 / 72
        ).to_pil()
        fileimg = pdf.replace(pdf[-4:], f'_{n_page}.jpeg')  # Cria a imagem da página 'c'
        arq_pgs.append(fileimg)  # Adiciona página às páginas do arquivo
        pil_image.save(fileimg, "JPEG")
        if modo: #Se o modo for ativado, retorna só a primeira página do arquivo
            return fileimg #Faz só a primeira página
    return arq_pgs #Retorna o caminho completo


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def convert_pdf_jpeg_3(self, pdf, modo=False, last_page=None):
    pages = convert_from_path(pdf, poppler_path=poppler_path, single_file=modo, last_page=last_page, dpi=1600)  # Converte pdf para imagem
    pg = 0
    arq_pgs = []  # lista das páginas do arquivo
    for page in pages:
        pg += 1  # Incrementa a página
        fileimg = pdf.replace(pdf[-4:], f'_{pg}.eps')  # Cria a imagem da página 'c'
        arq_pgs.append(fileimg)  # Adiciona página às páginas do arquivo
        page.save(fileimg, "EPS")
        if modo: #Se o modo for ativado, retorna só a primeira página do arquivo
            return fileimg #Faz só a primeira página

    return arq_pgs #Retorna o caminho completo


def convert_pdf_png(self, pdf, modo=False, last_page=None):
    """
    Recebe um pdf e retorna o caminho do arquivo convertido em imagem (JPEG)
    """

    pages = convert_from_path(pdf, poppler_path=poppler_path, single_file=modo, last_page=last_page, dpi=1200)  # Converte pdf para imagem
    pg = 0
    arq_pgs = []  # lista das páginas do arquivo
    for page in pages:
        pg += 1  # Incrementa a página
        fileimg = pdf.replace(pdf[-4:], f'_{pg}.jpeg')  # Cria a imagem da página 'c'
        arq_pgs.append(fileimg)  # Adiciona página às páginas do arquivo
        page.save(fileimg, "JPEG")
        if modo: #Se o modo for ativado, retorna só a primeira página do arquivo
            return fileimg #Faz só a primeira página

    return arq_pgs #Retorna o caminho completo


@shared_task(bind=True, max_retries=2, default_retry_delay=25)
def convert_docx_pdf(self, file):
    """
    Função que converte de .docx para .pdf um arquivo por vez
    @input: file, caminho em forma de string do arquivo de entrada
    @output: file, caminho final do arquivo após conversão
    """
    CoInitialize()
    word = client.CreateObject('Word.Application')
    doc = word.Documents.Open(file)
    file = file.replace('.docx', '.pdf')  # muda a extensão para salvar como pdf
    doc.SaveAs(file, FileFormat=17)
    doc.Close()
    word.Quit()
    return file


@shared_task(bind=True, max_retries=2, default_retry_delay=25)
def convert_xlsx_pdf(self, file):
    """
    Função que converte de .docx para .pdf um arquivo por vez
    @input: file, caminho em forma de string do arquivo de entrada
    @output: file, caminho final do arquivo após conversão
    """
    CoInitialize()
    exc = client.CreateObject('Excel.Application')
    exc.Interactive = False
    exc.Visible = False
    workbook = exc.Workbooks.open(file)
    file = file.replace('.xlsx', '.pdf')  # muda a extensão para salvar como pdf
    workbook.ActiveSheet.ExportAsFixedFormat(0, file)
    workbook.Close()
    exc.Quit()
    return file


def convert_files_to_pdf(path_file: str):

    extention_file = path_file.split('.')[-1]
    if extention_file == 'pdf':
        return path_file
    elif extention_file == 'docx':
        file = convert_docx_pdf(file=path_file)
        return file
    elif extention_file == 'xlsx':
        file = convert_xlsx_pdf(file=path_file)
        return file
    elif extention_file == 'dwg':
        file = dwg_to_pdf(path_file)#convert_dwg_to_pdf(path_file)
        return file
    return None

