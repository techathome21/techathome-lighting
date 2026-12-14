"""Regression coverage for the validated aggregation and migration contracts.

These are simulated unit tests. They do not claim to run Home Assistant Core.
"""

from __future__ import annotations

from types import SimpleNamespace

import custom_components.techathome_lighting as integration
from custom_components.techathome_lighting.model import status, summarize

from conftest import Hass, Registry


def item(entity_id, *, area_id=None, device_id=None, labels=(), disabled_by=None):
    return SimpleNamespace(
        entity_id=entity_id,
        domain=entity_id.split(".", 1)[0],
        area_id=area_id,
        device_id=device_id,
        labels=set(labels),
        disabled_by=disabled_by,
    )


def configure_registries(monkeypatch, *, entities, labels, areas, devices=()):
    for area in areas:
        if not hasattr(area, "floor_id"):
            area.floor_id = None
    entity_registry = Registry(entities)
    label_registry = SimpleNamespace(async_list_labels=lambda: list(labels))
    area_registry = SimpleNamespace(async_list_areas=lambda: list(areas))
    device_map = {device.id: device for device in devices}
    device_registry = SimpleNamespace(async_get=lambda key: device_map.get(key))
    monkeypatch.setattr(integration.er, "async_get", lambda hass: entity_registry)
    monkeypatch.setattr(integration.lr, "async_get", lambda hass: label_registry)
    monkeypatch.setattr(integration.ar, "async_get", lambda hass: area_registry)
    monkeypatch.setattr(integration.dr, "async_get", lambda hass: device_registry)
    monkeypatch.setattr(integration.fr, "async_get", lambda hass: SimpleNamespace(async_list_floors=lambda: []))
    monkeypatch.setattr(integration.er, "async_entries_for_config_entry", lambda registry, entry_id: [])
    monkeypatch.setattr(integration.dr, "async_entries_for_config_entry", lambda registry, entry_id: [], raising=False)
    return entity_registry


def test_pure_model_counts_on_off_unknown_and_unavailable():
    result = summarize(
        [("light.a", "on"), ("light.b", "off"), ("switch.c", "unknown"), ("light.d", "unavailable")]
    )
    assert result == {"total": 4, "on": 1, "off": 1, "unavailable": 2}
    assert status(result) == "1 Interruptor Ligado · 2 indisponível(is)"


def test_engine_classifies_global_interior_exterior_areas_and_percentages(monkeypatch):
    entities = [
        item("light.kitchen", area_id="kitchen", labels=("lighting",)),
        item("switch.garden", device_id="garden_device", labels=("lighting", "outside")),
        item("light.unassigned", labels=("lighting",)),
        item("light.ignored", area_id="kitchen", labels=()),
    ]
    configure_registries(
        monkeypatch,
        entities=entities,
        labels=[SimpleNamespace(name="Iluminação", label_id="lighting"), SimpleNamespace(name="Exterior", label_id="outside")],
        areas=[SimpleNamespace(id="kitchen", name="Cozinha"), SimpleNamespace(id="garden", name="Jardim")],
        devices=[SimpleNamespace(id="garden_device", area_id="garden")],
    )
    engine = integration.Engine(Hass({"light.kitchen": "on", "switch.garden": "off", "light.unassigned": "unknown"}), "entry")
    engine.refresh()

    assert engine.data["global"] == {"total": 3, "on": 1, "off": 1, "unavailable": 1}
    assert engine.data["interior"]["total"] == 2
    assert engine.data["exterior"]["total"] == 1
    assert engine.data["area:kitchen"]["on"] == 1
    assert engine.data["area:garden"]["off"] == 1
    assert engine.diagnostics == {
        "areas_total": 2,
        "areas_on": 1,
        "areas_off": 1,
        "areas_unavailable": 0,
        "no_area": 1,
        "on_percentage": 33.3,
        "availability_percentage": 66.7,
    }


def test_engine_handles_no_exterior_and_no_labelled_entities(monkeypatch):
    configure_registries(
        monkeypatch,
        entities=[item("light.a")],
        labels=[SimpleNamespace(name="Iluminação", label_id="lighting")],
        areas=[],
    )
    engine = integration.Engine(Hass({"light.a": "on"}), "entry")
    engine.refresh()
    assert engine.data["global"]["total"] == 0
    assert engine.data["exterior"]["total"] == 0
    assert engine.diagnostics["on_percentage"] == 0
    assert engine.diagnostics["availability_percentage"] == 0


def test_engine_refreshes_after_label_area_and_area_name_changes(monkeypatch):
    entity = item("light.office")
    area = SimpleNamespace(id="stable-office-id", name="Escritório")
    configure_registries(
        monkeypatch,
        entities=[entity],
        labels=[SimpleNamespace(name="Iluminação", label_id="lighting"), SimpleNamespace(name="Exterior", label_id="outside")],
        areas=[area],
    )
    engine = integration.Engine(Hass({"light.office": "on"}), "entry")
    engine.refresh()
    assert engine.data["global"]["total"] == 0

    entity.labels = {"lighting", "outside"}
    entity.area_id = "stable-office-id"
    area.name = "Gabinete"
    engine.refresh()
    assert engine.data["exterior"]["on"] == 1
    assert engine.data["area:stable-office-id"]["on"] == 1
    assert engine.scopes["area:stable-office-id"] == "Gabinete"


def migration_entry(entity_id, unique_id="area:kitchen:total"):
    return SimpleNamespace(entity_id=entity_id, unique_id=unique_id, platform=integration.DOMAIN)


def run_migration(monkeypatch, entries, occupied_states=None):
    registry = Registry(entries)
    monkeypatch.setattr(integration.er, "async_get", lambda hass: registry)
    monkeypatch.setattr(integration.er, "async_entries_for_config_entry", lambda registry, entry_id: list(registry.entries))
    hass = Hass(occupied_states)
    integration.migrate_area_entity_ids(hass, SimpleNamespace(entry_id="entry"))
    return registry


def test_migration_normalizes_legacy_and_suffix_ids_preserving_unique_ids(monkeypatch):
    first = migration_entry("sensor.techathome_lighting_cozinha_total")
    second = migration_entry("sensor.techathome_lighting_sala_total_2", "area:living-room:total")
    binary = migration_entry("binary_sensor.techathome_lighting_quarto_on_2", "area:bedroom:on")
    registry = run_migration(monkeypatch, [first, second, binary])
    assert first.entity_id == "sensor.techathome_lighting_area_kitchen_total"
    assert second.entity_id == "sensor.techathome_lighting_area_living_room_total"
    assert binary.entity_id == "binary_sensor.techathome_lighting_area_bedroom_on"
    assert first.unique_id == "area:kitchen:total"
    assert second.unique_id == "area:living-room:total"
    assert binary.unique_id == "area:bedroom:on"
    assert set(registry.entities) == {first.entity_id, second.entity_id, binary.entity_id}


def test_migration_preserves_custom_ids_and_protects_collisions(monkeypatch):
    custom = migration_entry("sensor.my_custom_lighting_total")
    collision = migration_entry("sensor.techathome_lighting_cozinha_total", "area:occupied:total")
    target = migration_entry("sensor.techathome_lighting_area_occupied_total", "global:total")
    run_migration(monkeypatch, [custom, collision, target])
    assert custom.entity_id == "sensor.my_custom_lighting_total"
    assert collision.entity_id == "sensor.techathome_lighting_cozinha_total"


def test_migration_is_idempotent(monkeypatch):
    entry = migration_entry("sensor.techathome_lighting_cozinha_total")
    registry = run_migration(monkeypatch, [entry])
    first_id = entry.entity_id
    monkeypatch.setattr(integration.er, "async_get", lambda hass: registry)
    integration.migrate_area_entity_ids(Hass(), SimpleNamespace(entry_id="entry"))
    assert entry.entity_id == first_id

