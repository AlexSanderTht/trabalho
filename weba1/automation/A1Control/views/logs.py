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
        start_time = time.perf_counter()

        view_name = cls.__name__

        template_val = getattr(cls, template_attr, None)

        if isinstance(template_val, (list, tuple)):
            template_norm: Union[str, List[str], None] = list(template_val)
        else:
            template_norm = template_val

        end_time = time.perf_counter()
        elapsed_time = end_time - start_time

        entry = {
            view_key: view_name,
            html_key: template_norm,
            "time": elapsed_time
        }

        if include_module:
            entry["MODULE"] = cls.__module__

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

            print(f"View: {v_name:<25} | Template: {str(t_name):<40} | Tempo: {c_time:.6f}s")

        print("-" * 60)
        print(f"Total de Views Registradas: {len(list_log_render)}")
        print(f"Tempo Total de Registro:    {total_time:.6f}s")
        print("-" * 60)
