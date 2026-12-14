# V1.1.3 — Stable source baseline (2026-12-14)

- Reconcile exclusively owned virtual devices against native area/floor IDs after entity cleanup, including at startup.
- Preserve global, shared, connected, referenced and nonempty devices (including disabled entities).
- Normalize generated area/floor device names without changing user-defined names or existing IDs.
- Manual LAB acceptance: 10/11 passed, T31 partial; see [LAB validation](LAB_VALIDATION_1.1.3.md). Maintainer approved stable promotion; outstanding safety checks remain documented, not represented as passed.

## 1.1.2 — LAB candidate

- Remove integration-owned registry entities for permanently deleted native areas/floors, including leftovers from earlier versions, on refresh/startup.
- Preserve entities for existing scopes, including temporarily unavailable lights and areas without labelled lights.
- Permit rediscovery of a deleted and recreated scope. Rapid deletion/recreation race and empty device registry cleanup require further validation; no automatic device deletion in this candidate.
- Keep existing service classification and metric contract. LAB validation pending.

## 1.1.1 — LAB candidate

- Classify Lighting as a service rather than a helper; keep only the lighting category.
- Preserve the floor aggregation engine and entity contract of 1.1.0.
- No stable release; HA UI and runtime validation pending.

## 1.1.0 — LAB candidate

- Native floor registry discovery and event-driven aggregation by floor ID.
- Five sensors and one binary sensor per registered floor, including empty floors.
- Floor ID/name attributes; existing area IDs and unique IDs unchanged.
- Floor totals include labelled outdoor lighting assigned to that floor; global interior/exterior classification remains unchanged.
- Removed floors become unavailable until registry cleanup; no automatic deletion of entities.
- LAB validation pending; no stable release.

## 1.0.2 — 2026-12-12

First public release, functionally validated in the Tech@Home LAB.

- Automatic lighting discovery using native Home Assistant labels and areas.
- Global, interior, exterior and per-area sensors and diagnostics.
- Event-driven updates without polling.
- Stable area entity IDs based on the internal area ID.
- Automatic registry migration of legacy area entity IDs, including renamed areas and collision suffixes, preserving unique IDs.
- Migration diagnostics and device software version.
- Portuguese, English and French entity name translations; textual states remain Portuguese.
- HACS and Hassfest validation workflows, static checks and independent regression tests.
- Bilingual installation, update, migration, diagnostics and release documentation.

LAB validation: 14 lighting entities, seven areas, 68 integration entities, 42/42 area entity IDs migrated, restart persistence and event updates passed.

Upgrade: back up Home Assistant, review dashboard and automation references, and restart Core after updating. Custom IDs matching the legacy namespace and metric pattern may be renamed; other custom IDs and occupied targets are preserved.

HACS installation and long-term stability in larger installations remain to be verified.

## 1.0.1 — LAB only

- Introduced the area prefix and distinct binary sensor names.
- Initial migration mechanism, superseded by 1.0.2.

## 1.0.0 — LAB only

- Initial lighting aggregation engine and dynamic discovery.
