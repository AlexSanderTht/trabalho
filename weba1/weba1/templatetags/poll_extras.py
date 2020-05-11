from django import template
register = template.Library()

@register.filter(name='update_bar')
def update_bar(value):
    return str(round(value, 2))
