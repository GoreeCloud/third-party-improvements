# Features

| Document control | Value |
| --- | --- |
| Internal document revision | rev.8 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T11:08:50+00:00 |
| Status | Development baseline |

Implemented in the development baseline: three currently registered candidate scope records (expandable to other actively used third-party technologies with evidenced needs), machine-readable registry, offline registry and patch-integrity validator, local ordered patch-series applicability check, synthetic regression tests, CI workflow definition.

Planned: verified upstream fixes, per-component builds, compatibility evidence, upstream monitoring, release packaging and contribution tracking. No actual third-party patches or releases yet.

## Qualification boundary

Offline local patch-series applicability has synthetic integration evidence. Build, runtime, licensing, monitoring and release qualification remain separate.

Gitleaks: original local Git-history CLI compatibility utility; no upstream source patch.

Gitleaks runtime qualification: actual legacy and modern binaries exercised; checkout-scope regression fixed, with pinned modern scanner runtime tests in CI.
