from clay_ha_event_bridge.templating import render_data, render_template


def test_render_template_simple():
    context = {"entity_id": "light.kitchen", "state": "on"}
    assert render_template("{{entity_id}} is {{state}}", context) == "light.kitchen is on"


def test_render_template_missing():
    context = {"entity_id": "light.kitchen"}
    assert render_template("Hello {{missing}}", context) == "Hello {{missing}}"


def test_render_data_nested():
    context = {"attributes": {"device_class": "door"}, "state": "on"}
    data = {"msg": "{{attributes.device_class}} {{state}}"}
    assert render_data(data, context) == {"msg": "door on"}
