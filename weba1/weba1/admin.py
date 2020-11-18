from django.contrib import admin

from .models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors,
                     TbTipoItem, TbDisciplina, TbFinalidades, TbChaves)


class ErrorsAdmin(admin.ModelAdmin):
    model = TbErrors
    list_display = ('id', 'tool_name', 'tool_version', 'report_user', 'report_desc', 'document_name',
                    'document_os', 'document_file', 'document_ext', 'document_time', 'document_status',
                    'document_reason', 'error_item', 'error_desc', 'error_expected_value', 'task_id')
    for key in list_display:
        sequence_id = ''
        if 'task' in key:
            sequence_id = '.report_id.task_id'
        if 'tool' in key:
            sequence_id = '.report_id.register_id.tool_id'
        if 'report' in key:
            sequence_id = '.report_id'
        if 'error' not in key:
            func = f"""def {key}(self, this_row):
            query_row = this_row.document_id{sequence_id}
            return query_row.{key}
            """
            exec(func)


class ReportsAdmin(admin.ModelAdmin):
    model = TbReports
    list_display = ('id', 'tool_name', 'tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                    'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc')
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
