from django.contrib import admin

from .models import TbTools, TbRegisters, TbReports, TbDocuments, TbErrors

admin.site.register(TbTools)
admin.site.register(TbRegisters)
admin.site.register(TbReports)
admin.site.register(TbDocuments)
admin.site.register(TbErrors)