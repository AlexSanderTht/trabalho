from django import template
register = template.Library()

@register.filter(name='update_bar')
def update_bar(value):
    if type(value) != str:
        return str(round(value, 2))
