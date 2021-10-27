from django.test import TestCase
from requests import get
# Create your tests here.
from requests.auth import HTTPBasicAuth
from time import sleep
from .a1ferramentas_a1listdoc import A1FerListDoc
from .a1ferramentas_a1robodoc import A1FerRobodoc
import shutil
class TestConectionToGreendocs(TestCase):
    def test_verifica_conexao_com_o_greendocs(self):
        respota = get(f"https://greendocs.a1.ind.br", timeout=15, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        sleep(.8)
        self.assertIs(respota.status_code, 200)

class TestListDoc(TestCase):

    def test_gera_ld(self):
        try:
            shutil.rmtree(r'C:\List_Doc\temp')
            shutil.rmtree(r'C:\reports\temp')
        except:
            print("não foi possivel excluir")
        path = r'C:\A1fer\htdocs\Testes A1Fer\Listdoc_\Teste.zip'
        num_os = '2121'
        tipo = '30029'
        ambiente = 'greendocs.a1.ind.br'
        user = 'Test'
        ObjRobodoc = A1FerListDoc(num_os, tipo, path, ambiente, user, 'gera')
        ObjRobodoc.gera_ld()

class TestRobodoc(TestCase):
    def test_check_files(self):
        user = {'RoboDoc': 3, 'username': 'doglas.anjos', 'name': 'dasdaf', 'initials': 'dqa'}
        # user = ('robodoc', 'A1 teste', 'sea')
        tipo_item = 30029
        projeto = 30020
        path = r'C:\A1fer\htdocs\Testes A1Fer\Robodoc_\0001-EXT-TESTE.pdf'
        path2 = r'C:\A1fer\htdocs\Testes A1Fer\Robodoc_\0002-EXT-TESTE.xls'
        rb = A1FerRobodoc(user, True, tipo_item=tipo_item, projeto=projeto, path=path)
        rb.upload_files(user, 'False')
        rb = A1FerRobodoc(user, True, tipo_item=tipo_item, projeto=projeto, path=path2)
        rb.upload_files(user, 'False')
        #task_check_files.delay(user, True, tipo_item=tipo_item, projeto=projeto, path=path)