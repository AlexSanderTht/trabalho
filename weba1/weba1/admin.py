from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors, 
                     TbTipoItem, TbDisciplina, TbFinalidades, TbChaves,
                     TbListDoc, TbListDocStatus)


class ErrorsAdmin(admin.ModelAdmin):
    model = TbErrors
    list_display = ('tool_name', 'tool_version', 'report_user', 'report_desc', 'document_name',
                    'document_os', 'document_file', 'document_ext', 'document_time', 'document_status',
                    'document_reason', 'error_item', 'error_desc', 'error_expected_value', 'task',
                    'report_id')
    list_display_links = ('task',)
    list_filter = ('document_id__report_id__register_id__tool_id__tool_name',)
    search_fields = ('document_id__document_name', 'document_id__report_id__register_id__tool_id__tool_version')

    def task(self, row_error):
        task_id = row_error.document_id.report_id.task_id
        url = reverse("admin:django_celery_results_taskresult_change", args=(task_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, task_id.task_id)

    def report_id(self, row_error):
        report = row_error.document_id.report_id
        url = reverse("admin:weba1_tbreports_change", args=(report.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, report.id)

    for key in list_display:
        sequence_id = ''
        if 'tool' in key:
            sequence_id = '.report_id.register_id.tool_id'
        elif 'report' in key:
            sequence_id = '.report_id'
        #elif 'task' in key:
        #    sequence_id = '.report_id.task_id'
        if 'error' not in key and 'task' not in key and key != 'report_id':
            func = f"""def {key}(self, this_row):
            query_row = this_row.document_id{sequence_id}
            return query_row.{key}
            """
            exec(func)


class ReportsAdmin(admin.ModelAdmin):
    model = TbReports
    list_display = ('tool_name', 'tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                    'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc',
                    'task')
    list_display_links = ('task',)
    list_filter = ('register_id__tool_id__tool_name',)
    search_fields = ('report_user',)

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
    list_display = ('report', 'tool_name', 'tool_version', 'document_name', 'document_file', 'document_status', 'document_reason',
                    'document_time', 'task')
    list_filter = ('report_id__register_id__tool_id__tool_name', )
    search_fields = ('report_id__id',)
    for key in list_display:
        sequence_id = ''
        if 'tool' in key:
            sequence_id = '.report_id.register_id.tool_id'
            func = f"""def {key}(self, this_row):
                        query_row = this_row{sequence_id}
                        return query_row.{key}
                        """
            exec(func)

    def report(self, row_document):
        report_id = row_document.report_id
        url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, report_id.id)

    def task(self, row_report):
        task_id = row_report.report_id.task_id
        url = reverse("admin:django_celery_results_taskresult_change", args=(task_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, task_id.task_id)


class TbListDocAdmin(admin.ModelAdmin):
    model = TbListDoc
    list_display = ('list_doc_id', 'list_doc_gr', 'list_doc_rev', 'list_doc_disciplina', 'list_doc_status',
                    'list_doc_ttime', 'list_doc_path')
    list_display_links = ('task',)
    list_filter = ('list_doc_id__',)
    search_fields = ('list_doc_id__list_doc_gr')#,'document_id__report_id__register_id__tool_id__tool_version')

    def task(self, row_error):
        task_id = row_error.document_id.report_id.task_id
        url = reverse("admin:django_celery_results_taskresult_change", args=(task_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, task_id.task_id)

    for key in list_display:
        sequence_id = ''

        func = f"""def {key}(self, this_row):
        query_row = this_row.document_id{sequence_id}
        return query_row.{key}
        """
        exec(func)


admin.site.register(TbReports, ReportsAdmin)
admin.site.register(TbErrors, ErrorsAdmin)
admin.site.register(TbDocuments, DocumentsAdmin)
admin.site.register(TbTipoItem)
admin.site.register(TbDisciplina)
admin.site.register(TbFinalidades)
admin.site.register(TbChaves)
admin.site.register(TbListDoc)
admin.site.register(TbListDocStatus)