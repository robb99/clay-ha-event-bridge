from __future__ import annotations

from typing import Any, Dict, List

import yaml


_ALLOWED_ACTION_TYPES = {"ha_service", "camera_snapshot", "exec"}


def _expect(condition: bool, msg: str) -> None:
    if not condition:
        raise ValueError(msg)


def _is_str(x: Any) -> bool:
    return isinstance(x, str)


def _validate_rule(rule: Dict[str, Any]) -> None:
    _expect(_is_str(rule.get("name")), "rule.name must be a string")

    match = rule.get("match")
    _expect(isinstance(match, dict), f"rule {rule.get('name')}: match must be an object")
    _expect(_is_str(match.get("event_type")), f"rule {rule.get('name')}: match.event_type is required")

    if "entity_id" in match:
        _expect(_is_str(match["entity_id"]), f"rule {rule.get('name')}: match.entity_id must be a string")
    if "to_state" in match:
        _expect(_is_str(match["to_state"]), f"rule {rule.get('name')}: match.to_state must be a string")
    if "attributes" in match:
        _expect(isinstance(match["attributes"], dict), f"rule {rule.get('name')}: match.attributes must be an object")

    actions = rule.get("actions")
    _expect(isinstance(actions, list) and actions, f"rule {rule.get('name')}: actions must be a non-empty list")

    for action in actions:
        _expect(isinstance(action, dict), f"rule {rule.get('name')}: action must be an object")
        action_type = action.get("type")
        _expect(action_type in _ALLOWED_ACTION_TYPES, f"rule {rule.get('name')}: unsupported action type: {action_type}")

        if action_type == "ha_service":
            _expect(_is_str(action.get("domain")), f"rule {rule.get('name')}: ha_service.domain required")
            _expect(_is_str(action.get("service")), f"rule {rule.get('name')}: ha_service.service required")
            if "service_data" in action:
                _expect(isinstance(action["service_data"], dict), f"rule {rule.get('name')}: ha_service.service_data must be an object")

        if action_type == "camera_snapshot":
            _expect(_is_str(action.get("camera_entity_id")), f"rule {rule.get('name')}: camera_snapshot.camera_entity_id required")
            _expect(_is_str(action.get("out_dir")), f"rule {rule.get('name')}: camera_snapshot.out_dir required")

        if action_type == "exec":
            cmd = action.get("command")
            _expect(isinstance(cmd, list) and all(_is_str(p) for p in cmd), f"rule {rule.get('name')}: exec.command must be a list of strings")


def load_config(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    _expect(isinstance(data, dict), "config root must be an object")

    subscribe_event_types = data.get("subscribe_event_types", ["state_changed"])
    _expect(isinstance(subscribe_event_types, list) and all(_is_str(x) for x in subscribe_event_types), "subscribe_event_types must be a list of strings")

    rules = data.get("rules")
    _expect(isinstance(rules, list) and rules, "rules must be a non-empty list")
    for rule in rules:
        _expect(isinstance(rule, dict), "each rule must be an object")
        _validate_rule(rule)

    return {
        "subscribe_event_types": subscribe_event_types,
        "rules": rules,
    }
