from win32com.client import Dispatch
from pythoncom import CoInitialize
import comtypes.client
from os import listdir, path as ospath
from PyPDF2 import PdfFileWriter, PdfFileReader
from celery import shared_task
from a1hub.utils import create_path, zip_path
from celery_progress.backend import ProgressRecorder
from pdf2image import convert_from_path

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
            dsdoc.SaveAs2(dwg_file, 4, True)#dsDocumentSaveAs_R2000_R2002_DWG 4
            dsapp.CloseDocument(dsdoc.GetPathName(), True)
        c += 1
        progress_recorder.set_progress(c, len(list_dir), 'Convertendo arquivos')
    zip_file = zip_path(tmp)
    return zip_file


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def dwg_to_pdf(self, path):
    if self.request.called_directly:
        task = False
    else:
        task = True
    if task:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, 1, 'Abrindo o draftisght')
    CoInitialize()
    dsapp = Dispatch('DraftSight.Application')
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
            name_list = [x.Name for x in dsdoc.GetSheets()[:2]]
            for name in name_list:
                this_pdf = pdf_file.replace('.pdf', f'{name}.pdf')
                dsdoc.GetSheet(name).Activate()
                # alterar todos os textos para o text_type
                settings = dsapp.GetPrintManager()
                settings.SetSheets([name])
                settings.Printer = 'PDF'
                settings.Quality = 2  # Normal 300dpi
                settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
                settings.StyleTable = r'C:\Program Files\Dassault Systemes\DraftSight\Default Files\Print Styles\A1-Engenharia.ctb'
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
    for pdf in list_dir:  # Varre pdf por pdf e insere no book
        if '.pdf' in pdf:
            try:
                pdf_reader = PdfFileReader(ospath.join(path, pdf), strict=False)
                if pdf_reader.isEncrypted:
                    pdf_reader.decrypt('')
                for page in range(pdf_reader.getNumPages()):  # Varre as páginas do pdf em questão
                    book.addPage(pdf_reader.getPage(page))
            except:  # Não mescla caso tenha ocorrido erro, contudo não trava o usuário por conta de um único arquivo
                pass
        c+=1
        progress_recorder.set_progress(c, len(list_dir), 'Criando arquivo agrupado')
    progress_recorder.set_progress(0, 1, 'Salvando arquivo')
    tmp = create_path()
    file_out = ospath.join(tmp, 'pdf_merged.pdf')
    with open(file_out, 'wb') as fh:  # Cria o book na pasta
        book.write(fh)
    zip_file = zip_path(tmp)
    progress_recorder.set_progress(1, 1, 'Salvando arquivo')
    return zip_file


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def convert_pdf_jpeg(self, pdf, modo=False, last_page=None):
    """
    Recebe um pdf e retorna o caminho do arquivo convertido em imagem (JPEG)
    """

    pages = convert_from_path(pdf, poppler_path=poppler_path, single_file=modo, last_page=last_page)  # Converte pdf para imagem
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
def convert_docx_pdf(self, file):
    """
    Função que converte de .docx para .pdf um arquivo por vez
    @input: file, caminho em forma de string do arquivo de entrada
    @output: file, caminho final do arquivo após conversão
    """
    comtypes.CoInitialize()
    word = comtypes.client.CreateObject('Word.Application')
    doc = word.Documents.Open(file)
    file = file.replace('.docx', '.pdf')  # muda a extensão para salvar como pdf
    print(file)
    print(doc)
    doc.SaveAs(file, FileFormat=17)
    doc.Close()
    word.Quit()
    return file
