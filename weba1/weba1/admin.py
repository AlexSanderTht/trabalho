from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors, 
                     TbTipoItem, TbDisciplina, TbFinalidades, TbChaves,
                     TbListDoc, TbListDocStatus)


class ErrorsAdmin(admin.ModelAdmin):
    model = TbErrors
    list_display = ('link_tbdocuments', 'error_item', 'error_desc', 'error_expected_value')
    list_filter = ('error_item',)
    search_fields = ('error_item',)

    def link_tbdocuments(self, row_error):
        row_id = row_error.document_id.id
        # url = reverse("admin:weba1_documents", args=(row_id,))  # model name has to be lowercase
        url = f'/admin/weba1/tbdocuments/?id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbdocuments')


class ReportsAdmin(admin.ModelAdmin):
    model = TbReports
    list_display = ('link_tbdocuments', 'tool_name', 'tool_version', 'report_user', 'report_desc', 'report_time', 'report_duration',
                    'report_length', 'report_ratio_ok', 'report_ratio_error', 'report_ratio_fail', 'report_environment',
                    'task')
    list_display_links = ('task',)
    list_filter = ('register_id__tool_id__tool_name',)
    search_fields = ('report_user',)

    def link_tbdocuments(self, row_report):
        row_id = row_report.id
        #url = reverse("admin:weba1_documents", args=(row_id,))  # model name has to be lowercase
        url = f'/admin/weba1/tbdocuments/?report_id__id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbdocuments')

    def task(self, row_report):
        task_id = row_report.task_id
        url = reverse("admin:django_celery_results_taskresult_change", args=(task_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, task_id.task_id)

    for key in list_display:
        sequence_id = ''
        if 'tool' in key:
            sequence_id = '.register_id.tool_id'
            func = f"""def {key}(self, this_row):
                        query_row = this_row{sequence_id}
                        return query_row.{key}
                        """
            exec(func)

class DocumentsAdmin(admin.ModelAdmin):
    model = TbDocuments
    list_display = ('link_tbreports', 'link_tberrors', 'document_name', 'document_file', 'document_status', 'document_reason',
                    'document_time')
    list_filter = ('document_status',)
    search_fields = ('document_name',)

    def link_tbreports(self, row_document):
        report_id = row_document.report_id.id
        #url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tbreports/?id={report_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbreports')

    def link_tberrors(self, row_document):
        row_id = row_document.id
        # url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tberrors/?document_id__id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tberrors')


class DocumentsAdmin(admin.ModelAdmin):
    model = TbDocuments
    list_display = ('link_tbreports', 'link_tberrors', 'document_name', 'document_file', 'document_status', 'document_reason',
                    'document_time')
    list_filter = ('document_status',)
    search_fields = ('document_name',)

    def link_tbreports(self, row_document):
        report_id = row_document.report_id.id
        #url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tbreports/?id={report_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbreports')

    def link_tberrors(self, row_document):
        row_id = row_document.id
        # url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tberrors/?document_id__id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tberrors')


class TbListDocAdmin(admin.ModelAdmin):
    model = TbDocuments
    list_display = ('link_tbreports', 'link_tberrors', 'document_name', 'document_file', 'document_status', 'document_reason',
                    'document_time')
    list_filter = ('document_status',)
    search_fields = ('document_name',)

    def link_tbreports(self, row_document):
        report_id = row_document.report_id.id
        #url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tbreports/?id={report_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbreports')

    def link_tberrors(self, row_document):
        row_id = row_document.id
        # url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/weba1/tberrors/?document_id__id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tberrors')
    

admin.site.register(TbReports, ReportsAdmin)
admin.site.register(TbErrors, ErrorsAdmin)
admin.site.register(TbDocuments, DocumentsAdmin)
admin.site.register(TbTipoItem)
admin.site.register(TbDisciplina)
admin.site.register(TbFinalidades)
admin.site.register(TbChaves)
admin.site.register(TbListDoc)
admin.site.register(TbListDocStatus)