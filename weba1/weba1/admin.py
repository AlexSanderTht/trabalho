from django.contrib import admin

from .models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors, 
                     TbTipoItem, TbDisciplina, TbFinalidades, TbChaves,
                     TbListDocCad, TbListDocGrs, TbListDocDocs)

admin.site.register(TbTools)
admin.site.register(TbRegisters)
admin.site.register(TbReports)
admin.site.register(TbDocuments)
admin.site.register(TbErrors)
admin.site.register(TbTipoItem)
admin.site.register(TbDisciplina)
admin.site.register(TbFinalidades)
admin.site.register(TbChaves)
admin.site.register(TbListDocCad)
admin.site.register(TbListDocGrs)
admin.site.register(TbListDocDocs)