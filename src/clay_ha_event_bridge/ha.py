import asyncio
import json
import time
from typing import Any, Awaitable, Callable, Dict, Iterable, Optional
from urllib.parse import urlparse

import requests
import websockets

from .logging_jsonl import log_jsonl


EventHandler = Callable[[Dict[str, Any]], Awaitable[None]]


def _ws_url(base_url: str) -> str:
    parsed = urlparse(base_url)
    scheme = "wss" if parsed.scheme == "https" else "ws"
    netloc = parsed.netloc or parsed.path
    path = "/api/websocket"
    return f"{scheme}://{netloc}{path}"


def call_service(base_url: str, token: str, domain: str, service: str, service_data: Optional[Dict[str, Any]] = None) -> None:
    url = f"{base_url}/api/services/{domain}/{service}"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(url, headers=headers, json=service_data or {}, timeout=30)
    if resp.status_code >= 300:
        raise RuntimeError(f"HA service call failed: {resp.status_code} {resp.text}")


def fetch_camera_snapshot(base_url: str, token: str, entity_id: str) -> bytes:
    url = f"{base_url}/api/camera_proxy/{entity_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=30)
    if resp.status_code >= 300:
        raise RuntimeError(f"Camera snapshot failed: {resp.status_code} {resp.text}")
    return resp.content


async def _authenticate(ws, token: str) -> None:
    await ws.send(json.dumps({"type": "auth", "access_token": token}))
    while True:
        msg = json.loads(await ws.recv())
        if msg.get("type") == "auth_ok":
            return
        if msg.get("type") == "auth_invalid":
            raise RuntimeError("Authentication failed")


async def websocket_listen(
    base_url: str,
    token: str,
    event_types: Iterable[str],
    on_event: EventHandler,
) -> None:
    ws_url = _ws_url(base_url)
    backoff = 1
    while True:
        try:
            async with websockets.connect(ws_url) as ws:
                backoff = 1
                await _authenticate(ws, token)

                subscriptions = {}
                sub_id = 1
                for event_type in event_types:
                    await ws.send(json.dumps({"id": sub_id, "type": "subscribe_events", "event_type": event_type}))
                    subscriptions[sub_id] = event_type
                    sub_id += 1

                while True:
                    raw = await ws.recv()
                    msg = json.loads(raw)
                    if msg.get("type") == "event":
                        event = msg.get("event") or {}
                        await on_event(event)
        except Exception as exc:
            log_jsonl("error", "websocket error", error=str(exc))
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)
