import time
from typing import Any, Callable, List, Dict, Union

list_log_render: List[Dict[str, Any]] = []
VIEW, HTML = "VIEW", "HTML"


def log_view_template_compile_time(registry: List[Dict[str, Any]] = None,
                                   view_key: str = VIEW,
                                   html_key: str = HTML,
                                   template_attr: str = "template_name",
                                   include_module: bool = False, ) -> Callable:
    """
    Log de tempo de compilação/registro de views e templates.
    """
    if registry is None:
        registry = list_log_render

    def decorator(cls):
        # Inicia o cronômetro de alta precisão
        start_time = time.perf_counter()

        # Nome "limpo" da view
        view_name = cls.__name__

        # Pega template_name do jeito que está na classe
        template_val = getattr(cls, template_attr, None)

        # Normaliza (str / list / tuple / None)
        if isinstance(template_val, (list, tuple)):
            template_norm: Union[str, List[str], None] = list(template_val)
        else:
            template_norm = template_val  # str ou None

        # Finaliza o cronômetro
        end_time = time.perf_counter()

        # Calcula o tempo decorrido
        elapsed_time = end_time - start_time

        entry = {
            view_key: view_name,
            html_key: template_norm,
            "time": elapsed_time  # Adiciona o tempo no dicionário
        }

        if include_module:
            entry["MODULE"] = cls.__module__

        # Importantíssimo: cria um dict novo (não reaproveita referência)
        registry.append(entry)

        return cls

    return decorator


def log_console_render(debug: bool = True):
    """
    Retorna o log de renderização de views e templates com o tempo total.
    """
    if debug:
        global list_log_render
        total_time = 0.0

        print("--- Relatório de Registro de Views ---")
        for view_html in list_log_render:
            v_name = view_html.get(VIEW)
            t_name = view_html.get(HTML)
            c_time = view_html.get("time", 0.0)

            total_time += c_time

            # Formata o tempo para 6 casas decimais para conseguirmos visualizar as frações de segundo
            print(f"View: {v_name:<25} | Template: {str(t_name):<40} | Tempo: {c_time:.6f}s")

        print("-" * 60)
        print(f"Total de Views Registradas: {len(list_log_render)}")
        print(f"Tempo Total de Registro:    {total_time:.6f}s")
        print("-" * 60)