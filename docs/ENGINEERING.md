# Engineering| Last edited | 2026-12-14T00:19:59+00:00 |

| Document control | Value |
| --- | --- |
| Internal document revision | rev.2 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:16:57+00:00 |
| Status | Development baseline |

Run the offline validator and unittest suite before review. CI checks exact source without production secrets. No third-party runtime is deployed. MIPS assessment: UI not applicable to headless tooling; Identity via GitHub access at repository boundary, operational integration unqualified; Mesh and Open Sync not required for offline validation, future integration assessed per component; Wardveil security and GoreeShield privacy reviews required for applicable changes, operational integration unqualified. No Stable/Anchor eligibility claimed. Rollback via reviewed revert of the relevant change.

## Validation remediation

The baseline accepted ambiguous registry metadata and failed to detect unlisted patch files. New regression tests reproduced eight failures before the fix; all 16 cases passed after correction. Upstream GitHub API returned all four named repositories as non-archived: OpenCloud Apache-2.0, Vikunja AGPL-3.0, snapd GPL-3.0, Plane AGPL-3.0 (repository-level metadata only; not component rights review). No source import or live changes. Existing MIPS and Plane write qualification limits remain.
