from django.views import View
from django.http import JsonResponse
import json

# Vanilla Django class-based JSON endpoints para o A1Control.
# Diferente do DRF, estas views tratam diretamente o HttpRequest/HttpResponse.
# Roadmap: migrar para DRF APIView conforme o app crescer.
