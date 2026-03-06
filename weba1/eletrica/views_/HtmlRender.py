from django.views.generic import TemplateView
from .imports_render import *
from .logs import log_view_template_compile_time, list_log_render, log_console_render

COOKIE_KEY_OS = 'OS'
COOKIE_KEY_AREA = 'Area'

@log_view_template_compile_time()
class RenderPanelDevTests(TemplateView):
    template_name = return_html_dev_tests()

# Futuramente as funcionalidades de MaterialsList vão para outro app!
@log_view_template_compile_time()
class RenderMaterialsList(TemplateView):
    template_name = return_html_materials_list()

@log_view_template_compile_time()
class RenderBornesConfigOs(TemplateView):
    template_name = return_html_bornes_config()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['context_functions_os'] = context_bornes_config(os_str=self.request.COOKIES.get(COOKIE_KEY_OS), global_config=False)
        return context

@log_view_template_compile_time()
class RenderEquips(TemplateView):
    template_name = return_html_equips()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(context_equips(os_str=self.request.COOKIES.get(COOKIE_KEY_OS), area_str=self.request.COOKIES.get(COOKIE_KEY_AREA)))
        return context

log_console_render()

