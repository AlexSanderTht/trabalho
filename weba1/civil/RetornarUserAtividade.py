from .models import *

def RetornarUsuario(UsuarioA1):
    for usr in Usuario.objects.all():
        if(usr.UsuarioLoginA1 == UsuarioA1):
            return usr.Nome

def RetornarUsuarioID(UsuarioA1):
    for usr in Usuario.objects.all():
        if(usr.UsuarioLoginA1 == UsuarioA1):
            return usr.id