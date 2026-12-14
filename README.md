# GoreeCloud Third-Party Improvements

| Document control | Value |
| --- | --- |
| Internal document revision | rev.1 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-14T00:16:57+00:00 |
| Status | Development baseline |

Centralized, patch-first maintenance for external software, separate from independently branded GoreeCloud products.

Initial scopes: [OpenCloud](OpenCloud/README.md), [Vikunja](Vikunja/README.md), [Snap](Snap/README.md), [Plane](Plane/README.md). No upstream source or patches have been imported; each scope is awaiting an evidenced maintenance need and rights review.

## Local validation

Python 3.11+ and Git; no network, dependencies or credentials needed for the registry validator.

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

The validator checks registry structure, candidate/admitted status, pinned source, scoped patch paths and patch SHA-256 integrity. It does not establish source provenance, patch applicability, licensing clearance or runtime compatibility.

See [roadmap](docs/ROADMAP.md), [features](docs/FEATURES.md), [objectives](docs/OBJECTIVES.md), [patch management](docs/PATCH-MANAGEMENT.md), and [licensing](docs/LICENSING.md).

Independent deployments must use the operator's own infrastructure, accounts, credentials, storage and configuration. No production service access or external deployment is supplied.
