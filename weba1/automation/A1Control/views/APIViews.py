from django.conf import settings
from django.http import StreamingHttpResponse, FileResponse, JsonResponse
from django.views import View
import os
import time
import uuid
import json
import xml.etree.ElementTree as ET

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status as drf_status

from ..defines_msg import Msg, Status, Code, ProcessingSteps

# Arquivo crítico que deve existir antes de qualquer processamento.
_ARQUIVO_IMPORTANTE = os.path.join(settings.MEDIA_ROOT, 'files', 'template.xlsx')
_OUTPUT_PATH        = r'C:\EIA1Project\htdocs\a1Control\saida.xml'
_OUTPUT_DIR         = os.path.dirname(_OUTPUT_PATH)

# Armazenamento em memória dos jobs pendentes.
# Chave: job_id (UUID string) → Valor: bytes do XML recebido.
_jobs: dict = {}


class A1ControlView(APIView):
    """POST — Valida o XML recebido e registra o job para processamento."""

    def post(self, request):
        # ── 1. Verificação de arquivo importante ──────────────────────────
        if not os.path.isfile(_ARQUIVO_IMPORTANTE):
            return Response(
                {
                    'status': Status.ERROR,
                    'code': Code.TEMPLATE_NOT_FOUND,
                    'mensagem': (
                        f'{Msg.TEMPLATE_NOT_FOUND} '
                        f'{Msg.TEMPLATE_PATH_LABEL.format(path=_ARQUIVO_IMPORTANTE)}'
                    ),
                },
                status=drf_status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # ── 2. Recebe o XML do corpo da requisição ────────────────────────
        xml_bytes = request.body

        if not xml_bytes:
            return Response(
                {
                    'status': Status.ERROR,
                    'code': Code.BODY_VAZIO,
                    'mensagem': Msg.BODY_VAZIO,
                },
                status=drf_status.HTTP_400_BAD_REQUEST,
            )

        # ── 3. Parse do XML ───────────────────────────────────────────────
        try:
            ET.fromstring(xml_bytes)
        except ET.ParseError as exc:
            return Response(
                {
                    'status': Status.ERROR,
                    'code': Code.XML_INVALIDO,
                    'mensagem': Msg.XML_INVALIDO.format(detail=exc),
                },
                status=drf_status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # ── 4. Registra job e retorna job_id ────────────────────────────
        job_id = str(uuid.uuid4())
        _jobs[job_id] = xml_bytes

        return Response(
            {
                'status': Status.OK,
                'job_id': job_id,
            },
            status=drf_status.HTTP_202_ACCEPTED,
        )


class A1ControlProgressView(View):
    """
    GET — Server-Sent Events.
    Simula 7 segundos de processamento, emitindo progresso a cada segundo.
    Ao concluir, grava o saida.xml e emite o evento 'done'.
    """

    def get(self, request, job_id):
        if job_id not in _jobs:
            return JsonResponse(
                {
                    'status': Status.ERROR,
                    'code': Code.JOB_NOT_FOUND,
                    'mensagem': Msg.JOB_NOT_FOUND,
                },
                status=404,
            )

        xml_bytes = _jobs.pop(job_id)

        def stream():
            for percent, msg in ProcessingSteps.STEPS:
                payload = json.dumps({'percent': percent, 'msg': msg})
                yield f'data: {payload}\n\n'
                if percent < 100:
                    time.sleep(1)

            # Grava arquivo de saída
            os.makedirs(_OUTPUT_DIR, exist_ok=True)
            with open(_OUTPUT_PATH, 'wb') as f:
                f.write(xml_bytes)

            yield 'data: done\n\n'

        response = StreamingHttpResponse(stream(), content_type='text/event-stream')
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response


class A1ControlDownloadView(APIView):
    """GET — Serve o saida.xml gerado para download."""

    def get(self, request):
        if not os.path.isfile(_OUTPUT_PATH):
            return Response(
                {
                    'status': Status.ERROR,
                    'code': Code.FILE_NOT_FOUND,
                    'mensagem': Msg.FILE_NOT_FOUND,
                },
                status=drf_status.HTTP_404_NOT_FOUND,
            )
        return FileResponse(
            open(_OUTPUT_PATH, 'rb'),
            as_attachment=True,
            filename='saida.xml',
        )
