import fnmatch
from datetime import datetime, timezone
from typing import Any, Dict


def _get_to_state(event: Dict[str, Any]) -> Dict[str, Any]:
    data = event.get("data") or {}
    to_state = data.get("new_state") or data.get("to_state") or {}
    return to_state or {}


def _get_entity_id(event: Dict[str, Any]) -> str:
    data = event.get("data") or {}
    return data.get("entity_id") or ""


def event_matches(rule: Dict[str, Any], event: Dict[str, Any]) -> bool:
    match = rule.get("match") or {}
    if match.get("event_type") and match["event_type"] != event.get("event_type"):
        return False

    entity_id = _get_entity_id(event)
    if match.get("entity_id"):
        if not fnmatch.fnmatch(entity_id, match["entity_id"]):
            return False

    to_state = _get_to_state(event)
    if match.get("to_state") is not None:
        if str(to_state.get("state", "")) != str(match.get("to_state")):
            return False

    attributes = match.get("attributes") or {}
    if attributes:
        to_attrs = to_state.get("attributes") or {}
        for key, expected in attributes.items():
            if key not in to_attrs:
                return False
            if str(to_attrs.get(key)) != str(expected):
                return False

    return True


def event_context(event: Dict[str, Any]) -> Dict[str, Any]:
    data = event.get("data") or {}
    to_state = data.get("new_state") or data.get("to_state") or {}
    from_state = data.get("old_state") or data.get("from_state") or {}
    return {
        "now_iso": datetime.now(timezone.utc).isoformat(),
        "event_type": event.get("event_type"),
        "entity_id": data.get("entity_id"),
        "to_state": to_state.get("state"),
        "from_state": from_state.get("state"),
        "state": to_state.get("state"),
        "attributes": (to_state.get("attributes") or {}),
    }
