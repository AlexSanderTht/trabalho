# Crie aqui as funções úteis aos vários aplicativos


from time import sleep
from celery import shared_task
from .models import CadastroAtividadeLote
from .views import CriarAtividadeLote
import openpyxl
from .models import folder,file_name, ArquivoCadastroLote



