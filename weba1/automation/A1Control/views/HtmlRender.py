from django.views.generic import TemplateView
from .logs import log_view_template_compile_time
from .imports_render import *

@log_view_template_compile_time()
class RenderA1Control(TemplateView):
    template_name = return_html_a1control()


@log_view_template_compile_time()
class RenderParam(TemplateView):
    template_name = return_html_param()
