# Engineering

| Document control | Value |
| --- | --- |
| Internal document revision | rev.1 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:16:57+00:00 |
| Status | Development baseline |

Run the offline validator and unittest suite before review. CI checks exact source without production secrets. No third-party runtime is deployed. MIPS assessment: UI not applicable to headless tooling; Identity via GitHub access at repository boundary, operational integration unqualified; Mesh and Open Sync not required for offline validation, future integration assessed per component; Wardveil security and GoreeShield privacy reviews required for applicable changes, operational integration unqualified. No Stable/Anchor eligibility claimed. Rollback via reviewed revert of the relevant change.
