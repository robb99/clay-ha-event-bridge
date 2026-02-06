import json
import sys
from datetime import datetime, timezone
from typing import IO, Optional


LEVELS = {"debug", "info", "warning", "error"}

_stream: IO[str] = sys.stdout


def set_log_file(path: Optional[str]) -> None:
    """If path is provided, append JSONL logs to that file instead of stdout."""
    global _stream
    if not path:
        _stream = sys.stdout
        return
    _stream = open(path, "a", encoding="utf-8")


def log_jsonl(level: str, msg: str, **fields) -> None:
    if level not in LEVELS:
        level = "info"

    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "msg": msg,
        "event_type": fields.pop("event_type", None),
        "entity_id": fields.pop("entity_id", None),
        "rule_name": fields.pop("rule_name", None),
        "action_type": fields.pop("action_type", None),
        "error": fields.pop("error", None),
    }
    payload.update(fields)

    _stream.write(json.dumps(payload, ensure_ascii=True) + "\n")
    _stream.flush()
