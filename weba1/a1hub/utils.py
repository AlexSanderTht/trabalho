import  os
from tempfile import NamedTemporaryFile
import zipfile
from pdf2image import convert_from_path

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
POPPLER_PATH = os.path.join(BASE_DIR, 'poppler-0.68.0', 'bin')

def create_path(make_dir=True):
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
    dir = os.path.join(BASE_DIR, 'Temp')
    if 'Temp' not in os.listdir(BASE_DIR):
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

def zip_path(tmp):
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

def ar(m):
    if int(m) < 10:
        return "0" + str(int(m))
    else:
        return str(m)
