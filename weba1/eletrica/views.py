# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views import View
from json import loads
# from .tables import Table
from .models import TbAcessoriosOs
from weba1.utils import verify_user, upload
from rest_framework.decorators import api_view


