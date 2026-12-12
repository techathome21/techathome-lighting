from homeassistant.components.binary_sensor import BinarySensorEntity
from .entities import LightingEntity, setup_dynamic

class LightingBinary(LightingEntity, BinarySensorEntity):
    def __init__(self, engine, scope, metric):
        super().__init__(engine, scope, metric, "binary_sensor")

    @property
    def is_on(self):
        if not self.available:
            return None
        data = self.engine.data[self.scope]
        return data["total" if self.metric == "exists" else "on"] > 0

async def async_setup_entry(hass, entry, async_add_entities):
    setup_dynamic(entry.runtime_data, async_add_entities, LightingBinary, ("on",))
