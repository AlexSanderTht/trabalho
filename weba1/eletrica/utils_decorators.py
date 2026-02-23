# Decoradores para o contexto elétrica.

import functools
import inspect
import functools
import inspect


def trace_caller(header_prefix: str = "X-Caller"):
    """
    Decorator para injetar headers de rastreio de caller:
      - X-Caller-Function
      - X-Caller-Module
      - X-Caller-Qualname
      - X-Celery-Task (se existir self.name)
      - X-Celery-Task-Id (se existir self.request.id)

    Ele injeta isso em kwargs['headers_extra'] (dict).
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            function_name = func.__name__
            qualname = func.__qualname__
            module = func.__module__

            headers = {
                f"{header_prefix}-Function": function_name,
                f"{header_prefix}-Qualname": qualname,
                f"{header_prefix}-Module": module,
            }

            if args:
                self_obj = args[0]
                task_name = getattr(self_obj, "name", None)
                if task_name:
                    headers["X-Celery-Task"] = str(task_name)

                request = getattr(self_obj, "request", None)
                task_id = getattr(request, "id", None) if request else None
                if task_id:
                    headers["X-Celery-Task-Id"] = str(task_id)

            headers_extra = kwargs.get("headers_extra")
            if headers_extra is None:
                kwargs["headers_extra"] = headers
            else:
                merged = dict(headers)
                merged.update(headers_extra)
                kwargs["headers_extra"] = merged

            return func(*args, **kwargs)
        return wrapper
    return decorator
