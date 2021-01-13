from django import template
import json
register = template.Library()

@register.filter(name='update_bar')
def update_bar(value):
    if type(value) != str:
        return str(round(value, 2))

@register.filter(name='to_json')
def to_json(value):
    return json.dumps(value)

@register.filter(name='format')
def format(value):
    return value.replace(' ', '%')