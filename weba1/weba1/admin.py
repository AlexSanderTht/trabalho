from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from documentacao.models import (TbTools, TbRegisters, TbReports, TbDocuments, TbErrors,
                                 TbTipoItem, TbDisciplina, TbFinalidades, TbChaves, TbTemplates,
                                 TbListDoc, TbListDocStatus, TbHistory, TbCrops, TbProjects)


class ErrorsAdmin(admin.ModelAdmin):
    model = TbErrors
    list_display = ('link_tbdocuments', 'error_item', 'error_desc', 'error_key', 'error_value', 'error_expected_value')
    list_filter = ('error_item',)
    search_fields = ('error_item',)

    def link_tbdocuments(self, row_error):
        row_id = row_error.document_id.id
        # url = reverse("admin:weba1_documents", args=(row_id,))  # model name has to be lowercase
        url = f'/admin/documentacao/tbdocuments/?id={row_id}'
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
        url = f'/admin/documentacao/tbdocuments/?report_id__id={row_id}'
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
    list_display = ('link_tbreports', 'link_tberrors','link_tblistdoc', 'document_name', 'document_file', 'document_os',
                    'document_status', 'document_reason', 'document_disciplina', 'document_type', 'document_act',
                    'document_rev', 'document_time', 'document_dtime')
    list_filter = ('document_status',)
    search_fields = ('document_name',)

    def link_tbreports(self, row_document):
        report_id = row_document.report_id.id
        #url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/documentacao/tbreports/?id={report_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbreports')

    def link_tberrors(self, row_document):
        row_id = row_document.id
        # url = reverse("admin:weba1_tbreports_change", args=(report_id.id,))  # model name has to be lowercase
        url = f'/admin/documentacao/tberrors/?document_id__id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tberrors')

    def link_tblistdoc(self, row_document):
        doc_id = row_document.id
        url = f'/admin/documentacao/tblistdoc/?list_doc_id={doc_id}'
        return format_html('<a href="{}">{}</a>', url, 'tblistdoc')


class TbListDocAdmin(admin.ModelAdmin):
    
    model = TbListDoc
    list_display = ('link_tbdocuments','list_doc_gr', 'list_doc_path', 'list_doc_date', 'list_doc_auth')

    list_filter = ('list_doc_gr',)
    search_fields = ('list_doc_id__document_name',)#,'document_id__report_id__register_id__tool_id__tool_version')

    def link_tbdocuments(self, row_list_doc): #
        row_id = row_list_doc.list_doc_id.id #Recebe o ID do documento, na tabela listdoc
        url = f'/admin/documentacao/tbdocuments/?id={row_id}'
        return format_html('<a href="{}">{}</a>', url, 'tbdocuments')


class HistoryAdmin(admin.ModelAdmin):
    model = TbListDoc
    list_display = ('id', 'history_document_name', 'history_document_act', 'history_document_rev', 'history_document_os',
                    'history_document_disciplina', 'history_document_type', 'history_date')
    list_filter = ('history_document_act',)
    search_fields = ('history_document_name',)


class TemplatesAdmin(admin.ModelAdmin):
    model = TbTemplates
    list_display = ('id', 'template_ambiente', 'template_os', 'template_path', 'template_nome','template_user',
                    'template_tipo_item','template_data')
    list_filter = ('template_ambiente',)


class CropsAdmin(admin.ModelAdmin):
    model = TbCrops
    list_display = ('id', 'crop_id','crop_atributo', 'crop_x1','crop_x2','crop_y1','crop_y2')
    list_filter = ('crop_atributo',)
    search_fields = ('crop_id__template_nome',)


class ProjAdmin(admin.ModelAdmin):
    model = TbCrops
    list_display = ('projeto_nome','projeto_cod')


admin.site.register(TbReports, ReportsAdmin)
admin.site.register(TbErrors, ErrorsAdmin)
admin.site.register(TbDocuments, DocumentsAdmin)
admin.site.register(TbTipoItem)
admin.site.register(TbDisciplina)
admin.site.register(TbFinalidades)
admin.site.register(TbChaves)
admin.site.register(TbListDoc,TbListDocAdmin)
admin.site.register(TbListDocStatus)
admin.site.register(TbHistory, HistoryAdmin)
admin.site.register(TbTemplates,TemplatesAdmin)
admin.site.register(TbCrops,CropsAdmin)
admin.site.register(TbProjects,ProjAdmin)

