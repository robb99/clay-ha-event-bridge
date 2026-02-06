# clay-ha-event-bridge

Event-driven Home Assistant websocket listener + rule engine.

It connects to Home Assistant’s websocket API, subscribes to events (default: `state_changed`), matches them against YAML rules, and executes actions.

## Why

Home Assistant can already do automations, but sometimes you want a lightweight, version-controlled “glue daemon” that can:
- react to HA events without polling
- call HA services (TTS, notify, etc.)
- run local commands
- pull camera snapshots to local disk

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .
```

## Configuration

Copy the example:

```bash
cp config.example.yaml config.yaml
```

Example config:

```yaml
subscribe_event_types:
  - state_changed

rules:
  - name: Front door opens
    match:
      event_type: state_changed
      entity_id: binary_sensor.front_door
      to_state: on
      attributes:
        device_class: door
    actions:
      - type: ha_service
        domain: tts
        service: google_translate_say
        service_data:
          entity_id: media_player.office
          message: "Front door opened"
```

### Supported rule matches

- `event_type`: exact match (required)
- `entity_id`: exact or glob (e.g. `binary_sensor.*door*`)
- `to_state`: compares `new_state.state` as a string
- `attributes`: compares `new_state.attributes[key]` stringified

### Supported actions

- `ha_service`: call `POST /api/services/{domain}/{service}` with `service_data`
- `camera_snapshot`: fetch `/api/camera_proxy/{camera_entity_id}` and save to `out_dir`
- `exec`: run a local command (list of args; no shell)

### Templating

Action fields can include:
- `{{ entity_id }}`
- `{{ from_state }}`
- `{{ to_state }}`
- `{{ now_iso }}`
- `{{ attributes.some_key }}`

## Run

```bash
export HA_URL="http://192.168.1.135:8123"
export HA_TOKEN="your_long_lived_access_token"
python -m clay_ha_event_bridge --config config.yaml run
```

Validate only:

```bash
python -m clay_ha_event_bridge --config config.yaml validate
```

Optional JSONL log file:

```bash
python -m clay_ha_event_bridge --config config.yaml --log-file ./bridge.jsonl run
```

## systemd (Linux VM) example

```ini
[Unit]
Description=Clay HA Event Bridge
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
Environment=HA_URL=http://192.168.1.135:8123
Environment=HA_TOKEN=replace_me
WorkingDirectory=/opt/clay-ha-event-bridge
ExecStart=/opt/clay-ha-event-bridge/.venv/bin/python -m clay_ha_event_bridge --config /opt/clay-ha-event-bridge/config.yaml --log-file /opt/clay-ha-event-bridge/bridge.jsonl run
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```
