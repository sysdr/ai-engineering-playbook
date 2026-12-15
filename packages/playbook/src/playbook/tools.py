"""Turn plain Python functions into tool schemas a model can call (Chapter 27).

    @tool
    def order_status(order_id: int) -> str:
        "Look up one order by its number. Use when the customer gives an order number."
"""
from __future__ import annotations
import inspect
import json
import typing

_JSON = {int: "integer", float: "number", str: "string", bool: "boolean"}


def _param(t) -> dict:
    origin = typing.get_origin(t)
    if origin is typing.Literal:
        return {"type": "string", "enum": list(typing.get_args(t))}
    if origin in (list, tuple):
        (inner,) = typing.get_args(t)[:1] or (str,)
        return {"type": "array", "items": _param(inner)}
    return {"type": _JSON.get(t, "string")}


class Tool:
    def __init__(self, fn):
        self.fn, self.name = fn, fn.__name__
        self.description = inspect.cleandoc(fn.__doc__ or "")
        hints = typing.get_type_hints(fn)
        sig = inspect.signature(fn)
        props, required = {}, []
        for p in sig.parameters.values():
            props[p.name] = _param(hints.get(p.name, str))
            if p.default is inspect.Parameter.empty:
                required.append(p.name)
        self.parameters = {"type": "object", "properties": props, "required": required}

    def schema(self) -> dict:
        return {"type": "function", "function": {
            "name": self.name, "description": self.description, "parameters": self.parameters}}

    def __call__(self, **kwargs):
        return self.fn(**kwargs)


def tool(fn) -> Tool:
    return Tool(fn)


def run_tool(tools: dict[str, Tool], name: str, args: dict) -> str:
    """Errors go back to the model as text it can act on, never as a crash."""
    if name not in tools:
        return f"ERROR: no tool named {name!r}. Available: {', '.join(tools)}"
    try:
        out = tools[name](**args)
    except TypeError as e:
        return f"ERROR: bad arguments for {name}: {e}"
    except Exception as e:  # noqa: BLE001 - the model needs to see it
        return f"ERROR: {name} failed: {e}"
    return out if isinstance(out, str) else json.dumps(out, default=str)
