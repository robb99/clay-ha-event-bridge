import re
from typing import Any, Dict

_PATTERN = re.compile(r"\{\{\s*([a-zA-Z0-9_\.]+)\s*\}\}")


def _lookup(context: Dict[str, Any], key: str) -> Any:
    parts = key.split(".")
    current: Any = context
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def render_template(template: str, context: Dict[str, Any]) -> str:
    def repl(match: re.Match) -> str:
        key = match.group(1)
        value = _lookup(context, key)
        if value is None:
            return match.group(0)
        return str(value)

    return _PATTERN.sub(repl, template)


def render_data(obj: Any, context: Dict[str, Any]) -> Any:
    if isinstance(obj, str):
        return render_template(obj, context)
    if isinstance(obj, list):
        return [render_data(item, context) for item in obj]
    if isinstance(obj, dict):
        return {key: render_data(value, context) for key, value in obj.items()}
    return obj
