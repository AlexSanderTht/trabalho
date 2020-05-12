from django import template
from django.http import FileResponse
register = template.Library()

@register.filter(name='update_bar')
def update_bar(value):
    if type(value) != str:
        return str(round(value, 2))

@register.filter(name='download')
def download(report):
    if report:
        return FileResponse(open(report, 'rb'), content_type='application/zip')