

from weba1.utils import verify_user, upload  # IMPORTANTE PARA UPLOADS
from django.http import HttpResponse, JsonResponse

from django import forms
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404

# Crie as views aqui
class A1CivView(View):
    def get(self, request):
        return render(request, 'error.html')
