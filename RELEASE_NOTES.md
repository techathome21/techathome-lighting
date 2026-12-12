# Tech@Home Lighting V1.0.2

The first official release of Tech@Home Lighting provides event-driven monitoring of Home Assistant lighting circuits using native labels and areas.

## Highlights

- Automatic discovery of enabled `light` and `switch` entities labelled `Iluminação`.
- Global, indoor, outdoor, and per-area totals, state counts, status sensors, and diagnostics.
- Outdoor classification through the optional `Exterior` label.
- Local push/event-driven updates with no polling and no YAML configuration.
- Stable per-area identities based on internal Home Assistant area IDs.
- Registry migration for legacy per-area entity IDs, including `_2` collision suffixes, while preserving unique IDs and unrelated custom IDs.
- Portuguese, English, and French entity-name translations.

## Requirements

- Home Assistant 2026.11.0 (declared minimum; compatibility with other versions is not independently claimed).
- HACS custom repository installation or manual installation.

## Installation

In HACS, add `https://github.com/techathome21/techathome-lighting` as a custom repository in the **Integration** category, install **Tech@Home Lighting**, restart Home Assistant, and add the integration under **Settings → Devices & services**.

For a manual installation, copy `custom_components/techathome_lighting` into the Home Assistant `/config/custom_components/` directory, restart Home Assistant, and add the integration in the UI.

Apply the `Iluminação` label directly to monitored `light` and `switch` entities. Also apply `Exterior` to outdoor circuits.

## LAB validation evidence

The Tech@Home integrator reported validation on 12 December 2026 with 14 lighting circuits (13 indoor and 1 outdoor), 7 monitored areas, 8 logical devices, and 68 generated entities. All 42 legacy per-area entity IDs were migrated (35 sensors and 7 binary sensors), with no observed migration errors. UI setup, dynamic discovery and reclassification, event updates, area renames, restart persistence, and migration were reported successful.

These results are historical evidence supplied by Tech@Home; they were not independently executed by Codex on a real Home Assistant instance.

## Upgrade and migration notes

Back up Home Assistant before updating and restart Core after installation. Area entity IDs are normalized to the stable `techathome_lighting_area_<area_id>_<metric>` contract. Unique IDs are preserved. Occupied targets and custom entity IDs outside the legacy pattern are preserved. Review dashboards and automations for references to previous entity IDs.

## Known limitations

- Long-term stability and larger installations remain under evaluation.
- Textual status sensor values remain in Portuguese.
- A final installation/update from this GitHub release through HACS remains a LAB acceptance step.

