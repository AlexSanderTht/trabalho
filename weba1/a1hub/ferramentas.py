import  os
from tempfile import NamedTemporaryFile
import zipfile
from pdf2image import convert_from_path

class Ferramentas:
    """
    Conjunto de funções simples e que podem ser úteis para diversas aplicações.
    """
    def __init__(self):
        # Localiza a pasta do projeto.
        self.base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        self.poppler_path = os.path.join(self.base_dir, 'poppler-0.68.0', 'bin')

    def create_path(self, make_dir=True):
        """
        Cria uma pasta temporária.

        Parameters
        -------
        make_dir : bool, optional, default True
            Opção para criar ou não a pasta.

        Returns
        -------
        tmp : str
            Caminho da pasta criada.

        """
        # Cria uma pasta Temp fora do projeto.
        dir = os.path.join(self.base_dir, 'Temp')
        if 'Temp' not in os.listdir(self.base_dir):
            os.mkdir(dir)
        # Cria um nome aleatório que ainda não existe na pasta.
        while True:
            tmp = NamedTemporaryFile(dir=dir).name
            if os.path.split(tmp)[-1] not in os.listdir(os.path.dirname(tmp)):
                break
        # Cria a nova pasta com o nome aleatório.
        if make_dir:
            os.mkdir(tmp)
        return tmp

    def zip_path(self, tmp):
        """
        Compacta uma pasta.

        Parameters
        ----------
        tmp : str
            Caminho da pasta que será compactada.

        """
        zip_file = tmp + '.zip'
        list_dir = [(os.path.join(tmp, x), '') for x in os.listdir(tmp)]
        i = 0
        while i < len(list_dir):
            if os.path.isdir(list_dir[i][0]):
                for file in os.listdir(list_dir[i][0]):
                    # tupla contendo arquivo e pasta onde será salvo.
                    list_dir.append((os.path.join(list_dir[i][0], file),
                                     os.path.join(list_dir[i][1], os.path.basename(list_dir[i][0]))))
            i += 1
        with zipfile.ZipFile(zip_file, 'w', compression=zipfile.ZIP_DEFLATED) as my_zip:
            for file, path in list_dir:
                if os.path.isfile(file):
                    my_zip.write(file, arcname=os.path.join(path, os.path.basename(file)))
        return zip_file

    def ar(self, m):
        if int(m) < 10:
            return "0" + str(int(m))
        else:
            return str(m)

    def convert_pdf_jpeg(self, pdf, modo=None):
        """
        Recebe um pdf e retorna o caminho do arquivo convertido em imagem (JPEG)
        """

        pages = convert_from_path(pdf, poppler_path=self.poppler_path)  # Converte pdf para imagem
        ln = "Sem Cod. Zero";
        err = "OK";
        pg = 0;
        arq_pgs = []  # lista das páginas do arquivo
        done = False  # Variável de controle para documentos já movidos
        for page in pages:
            pg += 1  # Incrementa a página
            fileimg = pdf.replace(pdf[-4:], '.jpeg')  # Cria a imagem da página 'c'
            arq_pgs.append(fileimg)  # Adiciona página às páginas do arquivo
            page.save(fileimg, "JPEG")
            if modo:  # Se o modo for ativado, retorna só a primeira página do arquivo
                return fileimg  # Faz só a primeira página

        return os.path.abspath(pdf)  # Retorna o caminho completo
