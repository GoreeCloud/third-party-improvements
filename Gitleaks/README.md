# Gitleaks maintenance scope

| Document control | Value |
| --- | --- |
| Internal document revision | rev.2 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:45:10+00:00 |
| Status | Candidate scope; compatibility utility implemented |

Upstream: https://github.com/gitleaks/gitleaks (repository-level MIT license metadata; no upstream source copied or admitted).

## Maintenance need

Gitleaks v8.16 exposes the legacy detect command; v8.19 introduced the git command and deprecated detect. This creates a practical compatibility problem for local repository scanning across versions. This original utility selects the advertised Git-history command from the installed binary's help, requires explicit redaction, all-ref history and a nonzero findings status, and propagates scan errors. It does not install software, bypass scanner policies or submit findings.

Run from a trusted checkout of this monorepo:

    python3 Gitleaks/scan_history.py /path/to/trusted/local/repository

Requires Python 3.11+, Git and a trusted Gitleaks binary on PATH. Use an explicitly authorized local checkout only. The utility honors existing scanner configuration; it is not a proof of secret absence or a replacement for review. No remote fetch, report upload, or production change. Actual legacy 8.16 and modern 8.24.3 CLI tests cover clean history, synthetic finding redaction and checkout scope isolation. The wrapper verifies the explicit Git checkout root and excludes inherited Git execution context while retaining scanner policy configuration. The modern Linux x64 test archive is pinned by SHA-256 from the upstream release checksums; the installed legacy binary remains unchanged. CI requires the pinned modern binary and runs real scanner regression tests against disposable synthetic repositories. Upstream source, license clearance for imports, and a pinned source patch are not admitted.
