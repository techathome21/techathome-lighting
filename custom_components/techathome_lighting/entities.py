from homeassistant.core import callback
from homeassistant.helpers.entity import Entity, DeviceInfo
from homeassistant.util import slugify
from . import DOMAIN, VERSION
from .model import status

class LightingEntity(Entity):
    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, engine, scope, metric, platform):
        self.engine, self.scope, self.metric = engine, scope, metric
        self._attr_unique_id = f"{scope}:{metric}"
        name = engine.scopes[scope]
        suffix = scope.split(":", 1)[0] + "_" + slugify(scope.split(":", 1)[1]) + "_" if scope.startswith(("area:", "floor:")) else "" if scope == "global" else scope + "_"
        self.entity_id = f"{platform}.{DOMAIN}_{suffix}{metric}"
        self._attr_translation_key = metric
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, scope if scope.startswith(('area:', 'floor:')) else 'global')}, name=f"Tech@Home Lighting - Piso {name}" if scope.startswith('floor:') else f"Tech@Home Lighting - {name}" if scope.startswith('area:') else "Tech@Home Lighting", manufacturer="Tech@Home", sw_version=VERSION, suggested_area=name if scope.startswith('area:') else None)
        if not scope.startswith(('area:', 'floor:')) and scope != 'global':
            self._attr_translation_key = scope + '_' + metric

    @property
    def available(self):
        return self.scope in self.engine.data

    @property
    def extra_state_attributes(self):
        return {"scope": self.scope, "area_id": self.scope[5:] if self.scope.startswith("area:") else None, "area_name": None if self.scope.startswith("floor:") else self.engine.scopes.get(self.scope), "floor_id": self.scope[6:] if self.scope.startswith("floor:") else self.engine.area_floors.get(self.scope[5:]) if self.scope.startswith("area:") else None, "floor_name": self.engine.scopes.get(self.scope) if self.scope.startswith("floor:") else self.engine.scopes.get("floor:" + self.engine.area_floors.get(self.scope[5:], "")) if self.scope.startswith("area:") else None}

    @callback
    def update_from_engine(self):
        self.async_write_ha_state()

    async def async_added_to_hass(self):
        self.engine.listeners.append(self.update_from_engine)
        self.async_on_remove(lambda: self.engine.listeners.remove(self.update_from_engine) if self.update_from_engine in self.engine.listeners else None)

@callback
def setup_dynamic(engine, add, factory, metrics, extra=()):
    seen = set()
    @callback
    def sync():
        # A deleted native scope may later be recreated with the same ID.
        # Keep seen entries for existing areas, even when their last light is removed.
        seen.difference_update({key for key in seen
                                if key[0].startswith(("area:", "floor:"))
                                and key[0] not in engine.structural_scopes})
        new = []
        for scope in engine.scopes:
            for metric in (*metrics, *(extra if scope == 'global' else ()), *(("exists",) if scope == 'exterior' and factory.__name__ == 'LightingBinary' else ())):
                key = (scope, metric)
                if key not in seen:
                    seen.add(key)
                    new.append(factory(engine, scope, metric))
        if new:
            add(new)
    engine.listeners.append(sync)
    sync()
