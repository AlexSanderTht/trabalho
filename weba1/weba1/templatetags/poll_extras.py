from django import template
from flexibilidade.utils import PendFlex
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

@register.simple_tag(name='verify_tool', takes_context=True)
def verify_tool(context):
    return context.request.session['user_info']

@register.filter(name='limit_string')
def limit_string(value, limit=60):
    if type(value) is str:
        if len(value) > limit:
            value = value[:limit] + ' ...' 
    return value

@register.filter(name='underline_off')
def underline_off(value):
    """
    Retira underlines das strings recebidas, além de deixar a primeira letra maiúscula
    """
    return value[0].upper() + value[1:].replace('_', ' ')
    
@register.simple_tag(name='query')
def query(app, table, **kwargs):
    mod = __import__(f'{app}.models', fromlist=[table])
    table = getattr(mod, table)
    return table.objects.filter(**kwargs)
    
@register.filter(name='new_req')
def new_req(req):
    """
    Alternativa às requisições por AJAX, facilitando o back-end ao cadastrar novas requisições de flex
    @param:
        req: list
        Contém os valores: (id_sys_flex, isometrico, arquivo_pd2c, observacao, demanda, login)
    """
    return PendFlex.request_flex_request(req)


@register.filter(name='new_req')
def new_req(req):
    """
    Alternativa às requisições por AJAX, facilitando o back-end ao cadastrar novas requisições de flex
    @param:
        req: list
        Contém os valores: (id_sys_flex, isometrico, arquivo_pd2c, observacao, demanda, login)
    """
    return PendFlex.request_flex_request(req)
