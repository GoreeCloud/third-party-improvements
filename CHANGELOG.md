# Changelog

| Document control | Value |
| --- | --- |
| Internal document revision | rev.10 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-23T13:17:03+00:00 |
| Status | Development baseline |

## Development baseline

Initial four candidate scopes, registry, offline validation and synthetic tests. No releases or imported upstream code.

## Validator correction (development branch)

Strict JSON schema and key validation, regular registry paths, canonical upstream references, complete scoped patch inventory and streaming digest verification. Eight newly added test cases bring the suite to 16. The original revision failed eight assertions; the corrected revision passes all 16. No upstream source or patches imported. Rollback: reviewed revert of the correction.

## Local patch-series development candidate

Added ordered applicability checking using a disposable Git index, exact commit and patch-digest verification, and seven synthetic integration tests. No network source fetch, actual upstream patch admission or release.

## Maintenance scope correction

Removed Vikunja from the active registry and directory because the founder no longer self-hosts it. No upstream patches or source had been admitted. Historical Git records are retained; future admission remains possible if justified.

## Active-use scope clarification

All third-party technologies actively used by GoreeCloud with a justified maintenance need are eligible, not just the current three registered scopes or self-hosted services. No new component or source is admitted by this clarification alone.

## Gitleaks compatibility improvement

Added a candidate scope and original version-adaptive local Git-history scanning utility. No upstream code imported.

## Gitleaks scan scope correction

Corrected checkout selection and added actual-binary regression tests, including a required checksum-pinned modern CI fixture. Legacy and modern local runtime tests pass.

## Plane maintenance scope removal

Removed the unadmitted Plane candidate and its directory following the founder’s discontinuation of the VPS service. No upstream source, patches or task data were present in this scope. OpenCloud, Snap and Gitleaks remain registered. Historical Git records are unchanged; future admission remains subject to ordinary eligibility and review.

## OpenCloud 9.1.2 with newer libraries

Added the first two scopes with patches. `go-jose` carries four fixes from version 4 to version 3. `OpenCloud` uses them, updates other libraries with known holes, and has a build script with pinned sources. No OpenCloud source file is changed. Development only: no image or program is published here. Rollback: revert this change and keep using your earlier image.
