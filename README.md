# GoreeCloud Third-Party Improvements

| Document control | Value |
| --- | --- |
| Internal document revision | rev.5 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:37:56+00:00 |
| Status | Development baseline |

Centralized, patch-first maintenance for every third-party technology actively used by GoreeCloud that needs a fix, patch, enhancement, compatibility improvement or other justified maintenance. This includes self-hosted services, desktop and mobile applications, operating systems, infrastructure, utilities, libraries and dependencies, integrations and externally hosted tools where changes are technically and legally permitted. It is separate from independently branded GoreeCloud products.

Current registered scopes (not an exhaustive list): [OpenCloud](OpenCloud/README.md), [Snap](Snap/README.md), [Plane](Plane/README.md), [Gitleaks](Gitleaks/README.md). No upstream source or patches have been imported. Gitleaks has an original CLI compatibility utility; the remaining scopes await qualified maintenance changes.

## Local validation

Python 3.11+ and Git; no network, dependencies or credentials needed for the registry validator.

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

The validator checks registry structure, candidate/admitted status, pinned source, scoped patch paths and patch SHA-256 integrity. It does not establish source provenance, patch applicability, licensing clearance or runtime compatibility.

See [roadmap](docs/ROADMAP.md), [features](docs/FEATURES.md), [objectives](docs/OBJECTIVES.md), [patch management](docs/PATCH-MANAGEMENT.md), and [licensing](docs/LICENSING.md).

Independent deployments must use the operator's own infrastructure, accounts, credentials, storage and configuration. No production service access or external deployment is supplied.

## Local patch-series qualification

After admitting a project and its patch series, use `python3 tools/check_series.py PROJECT --source /path/to/trusted/local/upstream`. The checker validates the complete registry, fetches the exact pinned commit from the explicitly supplied local Git repository into a temporary repository, applies ordered patches to its disposable index and reports the resulting tree ID. No working tree checkout, network fetch, build, install or deployment. Requires Python 3.11+ and Git on Linux. Source provenance, licensing and actual runtime tests remain separate.
