from django.views.generic import TemplateView
from .logs import log_view_template_compile_time


@log_view_template_compile_time()
class A1ControlIndex(TemplateView):
    template_name = 'automation/A1Control/A1Control.html'


@log_view_template_compile_time()
class A1ControlParam(TemplateView):
    template_name = 'automation/A1Control/param.html'
