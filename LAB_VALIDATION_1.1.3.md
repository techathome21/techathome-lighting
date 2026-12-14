# Tech@Home Lighting 1.1.3 — LAB validation

Date: 2026-12-14. Status: stable source promotion approved by maintainer on 2026-12-14; original LAB results preserved.

Manual acceptance results reported by the LAB operator:

| Test | Result |
|---|---|
| T23 Upgrade in place | Pass |
| T24 Orphan device cleanup at startup | Pass |
| T25 Generated device naming | Pass |
| T26 Floor creation | Pass |
| T27 Floor deletion, direct registry lookup | Pass |
| T28 Sequential recreation, same native ID | Pass |
| T29 Floor rename, stable entity/device IDs | Pass |
| T30 Area creation/deletion, physical lighting retained | Pass |
| T31 Protection of other devices | Partial |
| T32 Final counter regression | Pass |
| T33 Home Card 0.2.1 compatibility | Pass (operator confirmation) |

10/11 passed; one partial. Final LAB: 80 entities, 10 associated devices, 2 floors, 14 lighting circuits (13 interior, 1 exterior), 2 on, 12 off, zero unassigned/unavailable, 100% availability. Floor totals 6 and 8, one on each. Floor creation/deletion/recreation: 80 → 86 → 80 → 86 entities, 10 → 11 → 10 → 11 devices. Deleted virtual device lookup returned no identifiers. Area deletion retained all 14 lighting circuits, with one temporarily unassigned; reassignment restored baseline. Floor rename preserved entity and device IDs.

Outstanding: explicit shared-device, disabled-entity and dependent-device protection tests; rapid deletion/recreation race; custom device name preservation; automated regression/CI on this revision; HACS installation/update and larger deployments. No independent live environment access or automated test execution is claimed here.

Original recommendation was to complete outstanding safety checks before promotion. The maintainer subsequently approved stable publication on 2026-12-14. This is a release decision, not additional test evidence. Preserve the previous v1.0.2 tag for rollback. HACS installation, CI and remaining safety checks are not independently confirmed.
