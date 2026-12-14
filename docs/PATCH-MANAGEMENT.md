# Patch management

| Document control | Value |
| --- | --- |
| Internal document revision | rev.1 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:16:57+00:00 |
| Status | Development baseline |

Identify a real defect, upstream URL and exact commit. Reproduce on disposable fixtures, document rights and attribution, create a narrow patch, add regression tests, and record its SHA-256 and ordered path in the registry. Use `python3 tools/validate.py` for metadata/integrity checks. Separately verify applicability, actual build and runtime tests against the pinned source before admission or release. Never run untrusted build steps with production credentials. Revert through review; track upstream acceptance separately.
