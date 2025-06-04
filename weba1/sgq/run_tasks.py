import os
import django

# Defina o módulo de configurações do Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weba1.weba1.settings')

# Inicialize o Django
django.setup()

# Agora, importe a função transferir_areas do seu tasks.py
from .tasks import transferir_dados

# Execute a função
transferir_dados()
