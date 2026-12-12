# Tech@Home Lighting

Home Assistant custom integration for automatic lighting monitoring by labels and areas.

## Português

Versão 1.0.2 — validada funcionalmente no LAB Tech@Home em 12/12/2026.

Instalação manual: copiar `custom_components/techathome_lighting` para `/config/custom_components/`, reiniciar o Home Assistant e adicionar Tech@Home Lighting em Definições → Dispositivos e Serviços. Para HACS, adicionar este repositório personalizado na categoria Integration.

Aplicar a etiqueta `Iluminação` diretamente às entidades `light` e `switch`; aplicar também `Exterior` às exteriores. A área da entidade tem precedência sobre a do dispositivo. Não etiquetar simultaneamente grupos e membros. Entidades desativadas são excluídas; estados desconhecidos ou indisponíveis são contabilizados como indisponíveis. Sem YAML, polling ou comandos de controlo.

Sensores globais, interiores, exteriores e por área disponibilizam total, ligados, desligados, indisponíveis e estado textual. Sensores binários indicam iluminação ativa e existência de exterior. Diagnóstico global inclui áreas, disponibilidade, percentagem ligada e entidades sem área.

IDs: `sensor.techathome_lighting_<metric>`, `sensor.techathome_lighting_interior_<metric>`, `sensor.techathome_lighting_exterior_<metric>`, `sensor.techathome_lighting_area_<area_id>_<metric>`. Atributos: `scope`, `area_id`, `area_name`.

## English

Version 1.0.2 — functional LAB validation completed on 2026-12-12.

Manual installation: copy `custom_components/techathome_lighting` to `/config/custom_components/`, restart Home Assistant and add Tech@Home Lighting under Devices & services. For HACS, add this repository as a custom Integration repository.

Apply the `Iluminação` label directly to light/switch entities and additionally `Exterior` to outdoor lighting. Entity area takes precedence over device area. Do not label both groups and their members. Disabled entities are excluded; unknown or unavailable states count as unavailable. No YAML, polling or control commands.

Global, indoor, outdoor and area scopes expose total, on, off, unavailable and textual status sensors. Binary sensors indicate active lighting and outdoor lighting existence. Global diagnostics include area counts, availability, on percentage and entities without areas. Entity names are translated into PT/EN/FR; textual status remains Portuguese.

## Upgrade / Atualização

Back up Home Assistant and restart Core after replacing files. Area entity IDs are normalized using registry unique IDs, independently of renamed areas. Unique IDs remain unchanged. Custom IDs outside the legacy naming pattern and occupied targets are preserved; custom IDs matching the pattern may be renamed. Review dashboard and automation references. Removed scopes become unavailable until reload; device display names may require reload or manual adjustment.

LAB results: 14 lighting entities, 7 areas, 68 generated entities, 42/42 area IDs migrated, restart persistence and event updates passed. Long-term stability, larger installations and HACS installation remain to be verified.
