"""Minimal Home Assistant doubles for independent regression tests."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _module(name: str) -> ModuleType:
    module = ModuleType(name)
    sys.modules[name] = module
    return module


homeassistant = _module("homeassistant")
core = _module("homeassistant.core")
helpers = _module("homeassistant.helpers")
area_registry = _module("homeassistant.helpers.area_registry")
device_registry = _module("homeassistant.helpers.device_registry")
entity_registry = _module("homeassistant.helpers.entity_registry")
label_registry = _module("homeassistant.helpers.label_registry")
floor_registry = _module("homeassistant.helpers.floor_registry")
event = _module("homeassistant.helpers.event")
util = _module("homeassistant.util")


def callback(function):
    return function


def slugify(value: str) -> str:
    value = value.casefold().replace(" ", "_")
    return re.sub(r"[^a-z0-9_]+", "_", value).strip("_")


core.callback = callback
util.slugify = slugify
event.async_track_state_change_event = lambda hass, entities, callback: lambda: None
entity_registry.async_entries_for_config_entry = lambda registry, entry_id: list(registry.entries)
for registry_module in (area_registry, device_registry, entity_registry, label_registry, floor_registry):
    registry_module.async_get = lambda hass: None

helpers.area_registry = area_registry
helpers.device_registry = device_registry
helpers.entity_registry = entity_registry
helpers.label_registry = label_registry
helpers.floor_registry = floor_registry
homeassistant.core = core
homeassistant.helpers = helpers
homeassistant.util = util


class Registry:
    """Registry double supporting the subset used by the integration."""

    def __init__(self, entries=()):
        self.entries = list(entries)
        self.entities = {entry.entity_id: entry for entry in self.entries}

    def async_get(self, key):
        return self.entities.get(key)

    def async_update_entity(self, old, *, new_entity_id):
        entry = self.entities.pop(old)
        entry.entity_id = new_entity_id
        self.entities[new_entity_id] = entry


class StateMachine:
    def __init__(self, values=None):
        self.values = values or {}

    def get(self, entity_id):
        value = self.values.get(entity_id)
        return None if value is None else SimpleNamespace(state=value)


class Hass:
    def __init__(self, states=None):
        self.states = StateMachine(states)
        self.bus = SimpleNamespace(async_listen=lambda *args: lambda: None)
        self.loop = SimpleNamespace(call_soon=lambda function: function())

