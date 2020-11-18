from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors,
                     TbTipoItem, TbDisciplina, TbFinalidades, TbChaves)


class ErrorsAdmin(admin.ModelAdmin):
    model = TbErrors
    list_display = ('tool_name', 'tool_version', 'report_user', 'report_desc', 'document_name',
                    'document_os', 'document_file', 'document_ext', 'document_time', 'document_status',
                    'document_reason', 'error_item', 'error_desc', 'error_expected_value', 'task_id')
    list_display_links = ('task_id',)
    list_filter = ('document_id__report_id__register_id__tool_id__tool_name',
                   'document_id__report_id__register_id__tool_id__tool_version')
    search_fields = ('document_id__document_name',)

    def task_id(self, row_error):
        task_id = row_error.document_id.report_id.task_id
        url = reverse("admin:django_celery_results_taskresult_change", args=(task_id.id,))  # model name has to be lowercase
        return format_html('<a href="{}">{}</a>', url, task_id.task_id)

    for key in list_display:
        sequence_id = ''
        if 'tool' in key:
            sequence_id = '.report_id.register_id.tool_id'
        elif 'report' in key:
            sequence_id = '.report_id'
        #elif 'task' in key:
        #    sequence_id = '.report_id.task_id'
        if 'error' not in key and 'task' not in key:
            func = f"""def {key}(self, this_row):
            query_row = this_row.document_id{sequence_id}
            return query_row.{key}
            """
            exec(func)


class ReportsAdmin(admin.ModelAdmin):
    model = TbReports
    list_display = ('tool_name', 'tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                    'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc')
    list_display_links = None
    for key in list_display:
        sequence_id = ''
        if 'tool' in key:
            sequence_id = '.register_id.tool_id'
            func = f"""def {key}(self, this_row):
            query_row = this_row{sequence_id}
            return query_row.{key}
            """
            exec(func)

admin.site.register(TbReports, ReportsAdmin)
admin.site.register(TbErrors, ErrorsAdmin)
admin.site.register(TbTipoItem)
admin.site.register(TbDisciplina)
admin.site.register(TbFinalidades)
admin.site.register(TbChaves)
