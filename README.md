# Tech@Home Lighting

Home Assistant custom integration for automatic, event-driven lighting monitoring by native labels, areas and floors.

**Version:** 1.1.3 · **State:** LAB release candidate; stable release 1.0.2 unchanged · **Declared minimum:** Home Assistant 2026.11.0 · **License:** MIT

## Português

### Instalação através do HACS

1. No HACS, abra o menu e selecione **Repositórios personalizados**.
2. Introduza `https://github.com/techathome21/techathome-lighting` e escolha a categoria **Integration**.
3. Procure **Tech@Home Lighting**, instale a versão publicada e reinicie o Home Assistant.
4. Aceda a **Definições → Dispositivos e Serviços → Adicionar integração** e selecione **Tech@Home Lighting**.

Esta distribuição é feita como repositório personalizado; o projeto não foi submetido ao catálogo oficial HACS. A instalação desta release através do HACS permanece como teste final pendente no LAB.

### Instalação manual e atualização

Copie `custom_components/techathome_lighting` para `/config/custom_components/techathome_lighting`, reinicie o Home Assistant e adicione a integração através da interface. Antes de atualizar, crie uma cópia de segurança, substitua a pasta da integração e reinicie o Core. Não existe configuração YAML.

### Configuração de etiquetas e áreas

- Aplique `Iluminação` diretamente às entidades `light` e `switch` monitorizadas.
- Aplique também `Exterior` aos circuitos exteriores.
- A área da entidade tem precedência sobre a área do dispositivo.
- Não etiquete simultaneamente grupos e respetivos membros, para evitar dupla contagem.
- Entidades desativadas são excluídas. Estados `unknown` e `unavailable` são contabilizados como indisponíveis.

A descoberta e as atualizações são orientadas a eventos; a integração não faz polling nem envia comandos de controlo.

### Entidades e atributos

Existem âmbitos global, interior, exterior e por área. Os sensores expõem `total`, `on`, `off`, `unavailable` e `status`; o âmbito global acrescenta diagnósticos de áreas, entidades sem área e percentagens. Os sensores binários indicam iluminação ativa e, no exterior, a existência de iluminação.

Contrato de Entity ID:

```text
techathome_lighting_<metric>
techathome_lighting_interior_<metric>
techathome_lighting_exterior_<metric>
techathome_lighting_area_<area_id>_<metric>
```

Cada entidade preserva os atributos `scope`, `area_id` e `area_name`. O `area_id` é a identidade estável; `area_name` é apenas a designação apresentada.

Exemplo de cartão Entities:

```yaml
type: entities
title: Iluminação
entities:
  - entity: sensor.techathome_lighting_total
  - entity: sensor.techathome_lighting_on
  - entity: sensor.techathome_lighting_on_percentage
  - entity: binary_sensor.techathome_lighting_exterior_exists
```

### Migração, diagnóstico e limitações

Na primeira configuração da versão 1.0.2, Entity IDs antigos por nome de área são normalizados para o `area_id`, incluindo IDs com sufixo `_2`. Os Unique IDs não mudam. Destinos ocupados e IDs personalizados fora do padrão antigo são preservados; IDs personalizados que coincidam com esse padrão podem ser normalizados. Reveja dashboards e automações que referenciem IDs antigos.

Para diagnosticar: confirme as etiquetas e áreas na interface, verifique os sensores `unavailable` e `no_area`, consulte **Definições → Sistema → Registos** por `techathome_lighting` e recarregue a integração após alterações estruturais inesperadas. Não partilhe cópias de segurança ou registos com credenciais.

O estado textual permanece em português. A estabilidade prolongada, instalações de maior dimensão e a instalação/atualização HACS desta release continuam em avaliação. A versão mínima declarada é 2026.11.0; não é declarada compatibilidade independente com outras versões.

## English

### HACS installation

1. In HACS, open the menu and choose **Custom repositories**.
2. Enter `https://github.com/techathome21/techathome-lighting` and select **Integration**.
3. Find **Tech@Home Lighting**, install the published version, and restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration** and select **Tech@Home Lighting**.

Distribution currently uses a custom repository; the project has not been submitted to the default HACS catalog. Installing this release through HACS remains a final LAB acceptance test.

### Manual installation and update

Copy `custom_components/techathome_lighting` to `/config/custom_components/techathome_lighting`, restart Home Assistant, and add the integration in the UI. Before an update, create a backup, replace the integration directory, and restart Core. No YAML configuration is used.

### Labels and areas

- Apply `Iluminação` directly to monitored `light` and `switch` entities.
- Also apply `Exterior` to outdoor circuits.
- The entity area takes precedence over its device area.
- Do not label both groups and their members, to avoid double counting.
- Disabled entities are excluded. `unknown` and `unavailable` states count as unavailable.

Discovery and updates are event-driven. The integration does not poll and does not send control commands.

### Entities, migration, and support

Global, indoor, outdoor, and per-area scopes provide `total`, `on`, `off`, `unavailable`, and `status` sensors. Global diagnostics add area counts, unassigned entities, and percentages. Binary sensors report active lighting and outdoor-lighting existence. Every entity exposes `scope`, `area_id`, and `area_name`.

Version 1.0.2 normalizes legacy area-name Entity IDs to stable area IDs, including `_2` suffixes, without changing Unique IDs. Occupied targets and custom IDs outside the legacy pattern are preserved. Review dashboard and automation references after upgrading.

For diagnosis, verify labels and areas, inspect the `unavailable` and `no_area` diagnostics, and search Home Assistant logs for `techathome_lighting`. Entity names are available in Portuguese, English, and French; textual status values remain Portuguese.

Long-term stability, larger installations, and HACS installation/update of this release remain under evaluation. The declared minimum is Home Assistant 2026.11.0; compatibility with other versions is not independently claimed.

## Development and releases

The repository includes independent simulated regression tests plus Python, JSON, HACS, and Hassfest validation. See [RELEASING.md](RELEASING.md) for the manual semantic-versioning process and [CHANGELOG.md](CHANGELOG.md) for release history.

## 1.1.0 — LAB

Cada piso nativo HA recebe cinco sensores (`total`, `on`, `off`, `unavailable`, `status`) e um binary sensor `on`. IDs: `sensor.techathome_lighting_floor_<floor_id>_<metric>` e `binary_sensor.techathome_lighting_floor_<floor_id>_on` (ID normalizado por slugify). Atributos `scope: floor:<floor_id>`, `floor_id`, `floor_name`. Pisos vazios têm contagem zero; pisos removidos ficam indisponíveis. A iluminação exterior atribuída a um piso também conta nesse piso, sem alterar os totais globais interior/exterior. As áreas sem piso continuam contabilizadas nos âmbitos anteriores. Instalação manual da branch LAB; não é uma release HACS.

### 1.1.1 — LAB correction
Classificação da integração: `service`, categoria `lighting`. Instalar manualmente a partir de `lab/v1.1.1` e reiniciar o Core. O motor de pisos e o contrato de entidades da 1.1.0 permanecem inalterados. Validação real da instalação e apresentação na interface pendente.

### 1.1.2 — LAB lifecycle
A limpeza usa o ID da config entry, o domínio da integração e o Unique ID do sensor para remover apenas entidades de áreas/pisos inexistentes no registo nativo. Não remove dispositivos físicos, nem entidades por indisponibilidade temporária ou retirada de etiquetas. Dispositivos virtuais vazios podem permanecer nesta versão; a sua remoção não é forçada. Antes de testar, criar backup. Instalar a branch `lab/v1.1.2` manualmente; sem release estável.

### 1.1.3 — LAB Device Lifecycle
After entity cleanup, remove only empty virtual devices with one integration-owned area/floor identifier and exclusive config-entry ownership, no physical connections or dependent devices, and a deleted native scope. Existing devices retain IDs and user-defined names; generated names follow the native registry. LAB only, backup before upgrading in place. Branch `lab/v1.1.3`.

LAB acceptance (2026-12-14): [validation report](LAB_VALIDATION_1.1.3.md). Stable 1.0.2 unchanged.
