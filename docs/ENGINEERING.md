# Engineering

| Document control | Value |
| --- | --- |
| Internal document revision | rev.7 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T11:08:50+00:00 |
| Status | Development baseline |

Run the offline validator and unittest suite before review. CI checks exact source without production secrets. No third-party runtime is deployed. MIPS assessment: UI not applicable to headless tooling; Identity via GitHub access at repository boundary, operational integration unqualified; Mesh and Open Sync not required for offline validation, future integration assessed per component; Wardveil security and GoreeShield privacy reviews required for applicable changes, operational integration unqualified. No Stable/Anchor eligibility claimed. Rollback via reviewed revert of the relevant change.

## Validation remediation

The baseline accepted ambiguous registry metadata and failed to detect unlisted patch files. New regression tests reproduced eight failures before the fix; all 16 cases passed after correction. At the original four-scope baseline, upstream GitHub API returned all four then-registered repositories as non-archived: OpenCloud Apache-2.0, Vikunja AGPL-3.0, snapd GPL-3.0, Plane AGPL-3.0 (repository-level metadata only; not component rights review). No source import or live changes. At that checkpoint, MIPS and Plane write qualification limits remained.

## Patch-series qualification

Seven synthetic Git integration cases cover actual ordered applicability, exact result tree, preservation of a dirty source checkout, wrong ordering/base, missing pin, changed bytes, unknown and candidate scopes. Combined with the previous 16 cases, 23 tests pass locally. Git uses an isolated temporary repository and environment with file-only transport. No real upstream source or patch is admitted, no production effect. Git and Python remain existing dependencies. Rollback: revert the feature PR; no persistent source checkout changes to undo.

Documentation correction: a prior metadata edit accidentally appended an edit timestamp to three H1 headings. Restored the headings and retained a single updated timestamp in each metadata table. The document validation regression test checks heading and metadata structure.

Current scope: OpenCloud, Snap and Gitleaks. Vikunja and Plane are no longer active candidates at the founder’s direction; historical evidence above remains valid for its original scope.

## Gitleaks runtime scope remediation

A synthetic regression demonstrated incorrect checkout selection on both legacy 8.16 and modern 8.24.3. The wrapper now verifies the explicit checkout root and isolates inherited Git execution context, preserving scanner configuration and redaction. All 35 local tests passed using the legacy installation; the three runtime tests also passed with a checksum-verified modern upstream Linux x64 release binary in a disposable directory. Modern runtime validation is required in CI using the pinned archive SHA-256. No upstream source changes, production deployment, or actual secret fixture.
