# OpenCloud maintenance scope

| Document control | Value |
| --- | --- |
| Internal document revision | rev.2 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-23T13:17:03+00:00 |
| Status | Development baseline |

Upstream: [opencloud-eu/opencloud](https://github.com/opencloud-eu/opencloud), version 9.1.2, commit `0cb3d0a98f89af18cb05af1938a1f1ee31333873`, Apache-2.0.

This builds OpenCloud with newer libraries. **No OpenCloud source file is changed.** It is a private build for GoreeCloud, not an official OpenCloud release.

## What is different

| Part | Official 9.1.2 | Here | Why |
| --- | --- | --- | --- |
| [go-jose v3](../go-jose/README.md) | 3.0.5 | 3.0.5 with four patches | Three holes with no fixed v3 release |
| Go | 1.26.9 | 1.26.12 | Newer fixes in Go itself |
| crypto, net and other `golang.org/x` modules | 0.58.0, 0.62.0 | 0.62.0, 0.65.0 | GO-2026-7051, GO-2026-7052 |
| gobwas/ws | 1.4.0 | 1.6.0 | GO-2026-6940, GO-2026-7150 |
| klauspost/compress | 1.20.1 | 1.20.2 | CVE-2026-116591 |
| go-chi/chi | 5.4.0 | 5.5.0 | CVE-2026-118681 |
| goxmldsig, crewjam/saml | 1.6.0, 0.4.14 | 1.6.1, 0.5.2 | GO-2026-6821, GO-2026-6909 |
| go-jose v4 | 4.1.6 | 4.1.9 | Newer fixes |
| Image | Alpine 3.24 | Alpine 3.24, fewer programs, user 1001 | Less to attack |

A library with a known hole is not always reachable in OpenCloud. These updates were made without proving that each one is.

## Build

```sh
OpenCloud/build.sh /path/to/empty-folder my-opencloud:9.1.2-hardened
```

It checks the exact source commits, patches and web files before it builds. It needs network access and about 6 GB of space.

Two builds from scratch on one day differed only in `service-worker.js.map`, a debugging file that the web build tool names at random.

## Before you use it

- **Test on a copy of your data first.** List all files with the old and the new version, and compare.
- The image has no ImageMagick, Bash or inotify tools. A setup that needs them will not work.
- One upstream test, `TestCheckHandler`, fails at random. It failed 8 times in 300 runs of the official source and 10 times in 300 runs here.
- For a newer OpenCloud version, change the pins in `build.sh`, renew the patch and check each library again. Drop a change when the official version has it.

See [patch management](../docs/PATCH-MANAGEMENT.md).
