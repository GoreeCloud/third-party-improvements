# Changelog| Last edited | 2026-12-14T00:19:59+00:00 |

| Document control | Value |
| --- | --- |
| Internal document revision | rev.3 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:23:28+00:00 |
| Status | Development baseline |

## Development baseline

Initial four candidate scopes, registry, offline validation and synthetic tests. No releases or imported upstream code.

## Validator correction (development branch)

Strict JSON schema and key validation, regular registry paths, canonical upstream references, complete scoped patch inventory and streaming digest verification. Eight newly added test cases bring the suite to 16. The original revision failed eight assertions; the corrected revision passes all 16. No upstream source or patches imported. Rollback: reviewed revert of the correction.

## Local patch-series development candidate

Added ordered applicability checking using a disposable Git index, exact commit and patch-digest verification, and seven synthetic integration tests. No network source fetch, actual upstream patch admission or release.
