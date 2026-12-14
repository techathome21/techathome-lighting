from homeassistant.core import callback
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er, label_registry as lr, floor_registry as fr
from homeassistant.helpers.event import async_track_state_change_event
from .model import summarize
from homeassistant.util import slugify
import logging

_LOGGER = logging.getLogger(__name__)

DOMAIN = "techathome_lighting"
VERSION = "1.1.3"
PLATFORMS = ["sensor", "binary_sensor"]

async def async_setup_entry(hass, entry):
    _LOGGER.info("Tech@Home Lighting %s setup", VERSION)
    migrate_area_entity_ids(hass, entry)
    engine = Engine(hass, entry.entry_id)
    entry.runtime_data = engine
    engine.refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    engine.start()
    return True

@callback
def migrate_area_entity_ids(hass, entry):
    """Normalize integration-owned area IDs using registry identity, not display names."""
    import re

    registry = er.async_get(hass)
    counts = dict(migrated=0, unchanged=0, preserved=0, conflicts=0, failed=0)
    for item in list(er.async_entries_for_config_entry(registry, entry.entry_id)):
        if item.platform != DOMAIN or not item.unique_id.startswith("area:"):
            continue
        scope, metric = item.unique_id.rsplit(":", 1)
        area_id = scope[5:]
        domain = item.entity_id.split(".", 1)[0]
        allowed = {"total", "on", "off", "unavailable", "status"} if domain == "sensor" else {"on"} if domain == "binary_sensor" else set()
        if not area_id or metric not in allowed:
            continue
        target = f"{domain}.{DOMAIN}_area_{slugify(area_id)}_{metric}"
        old = item.entity_id
        if old == target:
            counts["unchanged"] += 1
            continue
        # Legacy names derive from display names, which may have changed since creation.
        # Normalize only IDs matching our namespace and metric; preserve other custom IDs.
        if not re.fullmatch(rf"{domain}\.{DOMAIN}_[a-z0-9_]+_{metric}(?:_\d+)?", old):
            counts["preserved"] += 1
            _LOGGER.warning("Lighting migration: preserving custom ID %s", old)
            continue
        if registry.async_get(target) is not None or hass.states.get(target) is not None:
            counts["conflicts"] += 1
            _LOGGER.warning("Lighting migration: %s -> %s blocked (occupied)", old, target)
            continue
        try:
            registry.async_update_entity(old, new_entity_id=target)
        except (ValueError, KeyError):
            counts["failed"] += 1
            _LOGGER.exception("Lighting migration: failed %s -> %s", old, target)
        else:
            counts["migrated"] += 1
            _LOGGER.info("Lighting migration: %s -> %s", old, target)
    _LOGGER.warning("Tech@Home Lighting %s migration summary: %s", VERSION, counts)


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        entry.runtime_data.stop()
        return True
    return False

class Engine:
    def __init__(self, hass, entry_id):
        self.hass = hass
        self.entry_id = entry_id
        self.structural_scopes = set()
        self.listeners = []
        self.unsubs = []
        self.state_unsub = None
        self.pending = None
        self.scopes = {}
        self.rows = {}
        self.data = {}

    @callback
    def start(self):
        for event in ("entity_registry_updated", "device_registry_updated", "area_registry_updated", "floor_registry_updated", "label_registry_updated", "homeassistant_started"):
            self.unsubs.append(self.hass.bus.async_listen(event, self.schedule))
        self.refresh()

    @callback
    def stop(self):
        for unsub in self.unsubs:
            unsub()
        if self.state_unsub:
            self.state_unsub()
        if self.pending:
            self.pending.cancel()
        self.listeners.clear()

    @callback
    def schedule(self, event):
        if event.event_type == "entity_registry_updated":
            eid = event.data.get("entity_id", "")
            if not eid.startswith(("light.", "switch.")):
                return
        if self.pending is None:
            self.pending = self.hass.loop.call_soon(self.refresh)

    @callback
    def refresh(self):
        self.pending = None
        labels = {l.name.strip().casefold(): l.label_id for l in lr.async_get(self.hass).async_list_labels()}
        illumination = labels.get("iluminação")
        exterior = labels.get("exterior")
        areas = {a.id: a for a in ar.async_get(self.hass).async_list_areas()}
        floors = {f.floor_id: f.name for f in fr.async_get(self.hass).async_list_floors()}
        self.structural_scopes = {"area:" + aid for aid in areas} | {"floor:" + fid for fid in floors}
        self.cleanup_obsolete()
        self.sync_devices(areas, floors)
        devices = dr.async_get(self.hass)
        rows = {}
        scopes = {"global": "Global", "interior": "Interior", "exterior": "Exterior"}
        scopes.update({"floor:" + fid: name for fid, name in floors.items()})
        self.area_floors = {aid: a.floor_id for aid, a in areas.items() if a.floor_id in floors}
        for e in er.async_get(self.hass).entities.values():
            if e.domain not in ("light", "switch") or e.disabled_by is not None or not illumination or illumination not in e.labels:
                continue
            device = devices.async_get(e.device_id) if e.device_id else None
            area = e.area_id or (device.area_id if device else None)
            if area not in areas:
                area = None
            outside = exterior is not None and exterior in e.labels
            rows[e.entity_id] = (area, outside)
            if area:
                scopes["area:" + area] = areas[area].name
        if set(rows) != set(self.rows) or self.state_unsub is None:
            if self.state_unsub:
                self.state_unsub()
            self.state_unsub = async_track_state_change_event(self.hass, list(rows), self.state_changed) if rows else None
        self.rows = rows
        self.scopes = scopes
        self.calculate()

    @callback
    def cleanup_obsolete(self):
        """Remove only our registry entries whose native area/floor no longer exists."""
        registry = er.async_get(self.hass)
        for item in list(er.async_entries_for_config_entry(registry, self.entry_id)):
            if item.platform != DOMAIN or item.domain not in ("sensor", "binary_sensor"):
                continue
            scope, sep, metric = item.unique_id.rpartition(":")
            if not sep or not scope.startswith(("area:", "floor:")):
                continue
            allowed = {"total", "on", "off", "unavailable", "status"} if item.domain == "sensor" else {"on"}
            if metric not in allowed or scope in self.structural_scopes:
                continue
            registry.async_remove(item.entity_id)
            _LOGGER.info("Removed obsolete Lighting entity %s (%s)", item.entity_id, scope)

    @callback
    def sync_devices(self, areas, floors):
        """Reconcile exclusively owned virtual devices with native registries."""
        registry = dr.async_get(self.hass)
        entities = er.async_get(self.hass)
        for device in list(dr.async_entries_for_config_entry(registry, self.entry_id)):
            # Never touch shared devices, physical connections or mixed identifiers.
            if device.config_entries != {self.entry_id} or device.connections:
                continue
            if len(device.identifiers) != 1:
                continue
            domain, scope = next(iter(device.identifiers))
            if domain != DOMAIN or not scope.startswith(("area:", "floor:")):
                continue
            if scope not in self.structural_scopes:
                # Include disabled entities and entities from any integration.
                if any(item.device_id == device.id for item in entities.entities.values()):
                    continue
                # Preserve devices referenced by other devices.
                if any(other.via_device_id == device.id for other in registry.devices.values()):
                    continue
                registry.async_remove_device(device.id)
                _LOGGER.info("Removed obsolete Lighting device %s (%s)", device.id, scope)
            else:
                name = floors[scope[6:]] if scope.startswith("floor:") else areas[scope[5:]].name
                target = f"Tech@Home Lighting - {name}"
                # name_by_user is deliberately not changed.
                if device.name != target:
                    registry.async_update_device(device.id, name=target)

    @callback
    def state_changed(self, event):
        old, new = event.data.get("old_state"), event.data.get("new_state")
        if old is None or new is None or old.state != new.state:
            self.calculate()

    @callback
    def calculate(self):
        buckets = {key: [] for key in self.scopes}
        for eid, (area, outside) in self.rows.items():
            state = self.hass.states.get(eid)
            row = (eid, state.state if state else "unknown")
            buckets["global"].append(row)
            buckets["exterior" if outside else "interior"].append(row)
            if area:
                buckets["area:" + area].append(row)
                if floor := self.area_floors.get(area):
                    buckets["floor:" + floor].append(row)
        self.data = {key: summarize(rows) for key, rows in buckets.items()}
        self.members = {key: [eid for eid, _ in rows] for key, rows in buckets.items()}
        area_keys = [k for k in buckets if k.startswith("area:")]
        g = self.data["global"]
        self.diagnostics = {
            "areas_total": len(area_keys),
            "areas_on": sum(self.data[k]["on"] > 0 for k in area_keys),
            "areas_off": sum(self.data[k]["off"] == self.data[k]["total"] for k in area_keys),
            "areas_unavailable": sum(self.data[k]["unavailable"] > 0 for k in area_keys),
            "no_area": sum(area is None for area, _ in self.rows.values()),
            "on_percentage": round(100*g["on"]/g["total"], 1) if g["total"] else 0,
            "availability_percentage": round(100*(g["total"]-g["unavailable"])/g["total"], 1) if g["total"] else 0,
        }
        for listener in tuple(self.listeners):
            listener()
