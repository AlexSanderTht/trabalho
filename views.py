# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse
from a1ferramentas_a1robodoc import check_files


def hello(requests):
    return HttpResponse("Oieeeeeeeeeeeeeeeeee")


def robodoc(requests):
    check_files()
    return HttpResponse('Pode deixar!')
