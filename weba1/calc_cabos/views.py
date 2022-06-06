from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload


class A1CalcCabos(View):
    @verify_user(tool='A1CalcCabos')
    def get(self, request):
        return render(request, 'calc_cabos/a1calccabos.html')