import os
import subprocess
from datetime import datetime, timezone
from typing import Any, Dict, List

from . import ha
from .logging_jsonl import log_jsonl
from .templating import render_data


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def run_actions(
    actions: List[Dict[str, Any]],
    context: Dict[str, Any],
    base_url: str,
    token: str,
    rule_name: str,
) -> None:
    for action in actions:
        action_type = action.get("type")
        try:
            if action_type == "ha_service":
                service_data = render_data(action.get("service_data", {}), context)
                ha.call_service(base_url, token, action["domain"], action["service"], service_data)
                log_jsonl("info", "ha_service executed", rule_name=rule_name, action_type=action_type)
            elif action_type == "camera_snapshot":
                entity_id = render_data(action["camera_entity_id"], context)
                out_dir = render_data(action["out_dir"], context)
                os.makedirs(out_dir, exist_ok=True)
                filename = f"{entity_id}_{_timestamp()}.jpg"
                path = os.path.join(out_dir, filename)
                img = ha.fetch_camera_snapshot(base_url, token, entity_id)
                with open(path, "wb") as handle:
                    handle.write(img)
                log_jsonl("info", "camera_snapshot saved", rule_name=rule_name, action_type=action_type, entity_id=entity_id)
            elif action_type == "exec":
                command = render_data(action["command"], context)
                subprocess.run(command, check=True)
                log_jsonl("info", "exec completed", rule_name=rule_name, action_type=action_type)
            else:
                raise ValueError(f"Unknown action type: {action_type}")
        except Exception as exc:
            log_jsonl("error", "action failed", rule_name=rule_name, action_type=action_type, error=str(exc))
