# Architecture

| Document control | Value |
| --- | --- |
| Internal document revision | rev.2 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:24:53+00:00 |
| Status | Development baseline |

Each top-level component owns its upstream reference and future scoped patches. The central registry is JSON (standard-library parsing; no external YAML dependency). Candidate records cannot contain admitted source pins or patches. Admitted records require exact 40-character Git commit, version, license-review evidence reference and patch digest list. Validate offline before review. Ordered local patch applicability is checked using the exact commit in a disposable Git index. Persistent patch application, upstream source authentication, and component builds remain unqualified.
