import argparse
import asyncio
import os
import sys
from typing import Any, Dict

from .actions import run_actions
from .config import load_config
from .ha import websocket_listen
from .logging_jsonl import log_jsonl, set_log_file
from .rules import event_context, event_matches


DEFAULT_HA_URL = "http://192.168.1.135:8123"


def _handle_event_factory(config: Dict[str, Any], base_url: str, token: str):
    async def handle_event(event: Dict[str, Any]) -> None:
        entity_id = (event.get("data") or {}).get("entity_id")
        event_type = event.get("event_type")
        for rule in config.get("rules", []):
            if event_matches(rule, event):
                ctx = event_context(event)
                log_jsonl("info", "rule matched", event_type=event_type, entity_id=entity_id, rule_name=rule.get("name"))
                run_actions(rule.get("actions", []), ctx, base_url, token, rule.get("name"))

    return handle_event


def cmd_validate(args: argparse.Namespace) -> int:
    set_log_file(args.log_file)
    load_config(args.config)
    log_jsonl("info", "config valid")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    set_log_file(args.log_file)
    config = load_config(args.config)
    token = os.environ.get("HA_TOKEN")
    if not token:
        log_jsonl("error", "HA_TOKEN is required")
        return 2
    base_url = os.environ.get("HA_URL", DEFAULT_HA_URL)
    event_types = config.get("subscribe_event_types") or ["state_changed"]

    handler = _handle_event_factory(config, base_url, token)
    try:
        asyncio.run(websocket_listen(base_url, token, event_types, handler))
    except KeyboardInterrupt:
        log_jsonl("info", "shutdown")
        return 0
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="clay-ha-event-bridge")
    parser.add_argument("--config", required=True, help="Path to config YAML")
    parser.add_argument("--log-file", default=None, help="Append JSONL logs to this file")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run bridge")
    run_p.set_defaults(func=cmd_run)

    val_p = sub.add_parser("validate", help="Validate config")
    val_p.set_defaults(func=cmd_validate)

    return parser


def main(argv=None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    rc = args.func(args)
    raise SystemExit(rc)


if __name__ == "__main__":
    main()
