# Tech@Home Lighting V1.1.3 — Stable

## Português

### Destaques

- Descoberta automática, orientada a eventos, de entidades `light` e `switch` com a etiqueta `Iluminação`.
- Agregação global, interior, exterior, por área e por piso nativo do Home Assistant.
- Identificadores persistentes baseados nos IDs nativos de áreas e pisos.
- Reconciliação segura de âmbitos eliminados, limitada a entidades e dispositivos pertencentes à integração.
- Sem polling, sem YAML e sem envio de comandos aos circuitos monitorizados.

### Instalação

Adicione `https://github.com/techathome21/techathome-lighting` ao HACS como repositório personalizado da categoria **Integration**, instale a versão publicada, reinicie o Home Assistant e adicione **Tech@Home Lighting** em **Definições → Dispositivos e Serviços**. O projeto não pertence ao catálogo oficial HACS. Em alternativa, copie `custom_components/techathome_lighting` para `/config/custom_components/`.

### Atualização e rollback

Crie uma cópia de segurança antes da atualização. A V1.1.3 preserva os Unique IDs e o contrato de entidades; reveja referências antigas a Entity IDs por nome de área após a migração iniciada na V1.0.2. Para rollback, restaure a cópia da pasta da integração e reinicie o Home Assistant.

### Validação e limitações

O relatório [LAB_VALIDATION_1.1.3.md](LAB_VALIDATION_1.1.3.md) regista 10 de 11 casos aprovados e T31 parcial. A instalação/atualização desta release através do HACS, a estabilidade prolongada e instalações de maior dimensão permanecem por validar. Os estados textuais continuam em português.

## English

### Highlights

- Automatic, event-driven discovery of `light` and `switch` entities carrying the `Iluminação` label.
- Global, indoor, outdoor, per-area, and native-floor aggregation.
- Persistent identifiers based on native Home Assistant area and floor IDs.
- Safe reconciliation of deleted scopes, limited to integration-owned entities and devices.
- No polling, YAML configuration, or control commands to monitored circuits.

### Installation

Add `https://github.com/techathome21/techathome-lighting` to HACS as a custom **Integration** repository, install the published version, restart Home Assistant, and add **Tech@Home Lighting** under **Settings → Devices & services**. The project is not part of the default HACS catalog. Alternatively, copy `custom_components/techathome_lighting` into `/config/custom_components/`.

### Update and rollback

Create a backup before updating. V1.1.3 preserves Unique IDs and the entity contract; review references to legacy area-name Entity IDs after the migration introduced in V1.0.2. To roll back, restore the previous integration directory and restart Home Assistant.

### Validation and limitations

[LAB_VALIDATION_1.1.3.md](LAB_VALIDATION_1.1.3.md) records 10 of 11 passed cases and a partial T31 result. HACS installation/update of this release, long-term stability, and larger installations remain to be validated. Textual status values remain Portuguese.
