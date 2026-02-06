from clay_ha_event_bridge.rules import event_matches


def _event(entity_id, state, attrs=None):
    return {
        "event_type": "state_changed",
        "data": {
            "entity_id": entity_id,
            "new_state": {"state": state, "attributes": attrs or {}},
        },
    }


def test_event_matches_basic():
    rule = {
        "name": "door",
        "match": {
            "event_type": "state_changed",
            "entity_id": "binary_sensor.front_door",
            "to_state": "on",
            "attributes": {"device_class": "door"},
        },
        "actions": [],
    }
    event = _event("binary_sensor.front_door", "on", {"device_class": "door"})
    assert event_matches(rule, event)


def test_event_matches_glob():
    rule = {
        "name": "glob",
        "match": {"event_type": "state_changed", "entity_id": "binary_sensor.*door*"},
        "actions": [],
    }
    event = _event("binary_sensor.back_door", "off", {})
    assert event_matches(rule, event)


def test_event_mismatch_to_state():
    rule = {
        "name": "state",
        "match": {"event_type": "state_changed", "entity_id": "light.kitchen", "to_state": "on"},
        "actions": [],
    }
    event = _event("light.kitchen", "off", {})
    assert not event_matches(rule, event)


def test_event_mismatch_attribute():
    rule = {
        "name": "attr",
        "match": {
            "event_type": "state_changed",
            "entity_id": "binary_sensor.front_door",
            "attributes": {"device_class": "door"},
        },
        "actions": [],
    }
    event = _event("binary_sensor.front_door", "on", {"device_class": "window"})
    assert not event_matches(rule, event)
