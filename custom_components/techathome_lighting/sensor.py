from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import EntityCategory
from .entities import LightingEntity, setup_dynamic
from .model import status

METRICS = ("total", "on", "off", "unavailable", "status")
EXTRA = ("areas_total", "areas_on", "areas_off", "areas_unavailable", "no_area", "on_percentage", "availability_percentage")

class LightingSensor(LightingEntity, SensorEntity):
    def __init__(self, engine, scope, metric):
        super().__init__(engine, scope, metric, "sensor")
        if metric in ("unavailable", "areas_unavailable", "no_area", "availability_percentage"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if metric.endswith("percentage"):
            self._attr_native_unit_of_measurement = "%"

    @property
    def native_value(self):
        if not self.available:
            return None
        if self.metric in EXTRA:
            return self.engine.diagnostics[self.metric]
        data = self.engine.data[self.scope]
        return status(data) if self.metric == "status" else data[self.metric]

async def async_setup_entry(hass, entry, async_add_entities):
    setup_dynamic(entry.runtime_data, async_add_entities, LightingSensor, METRICS, EXTRA)
