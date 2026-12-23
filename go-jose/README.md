# go-jose v3 maintenance scope

| Document control | Value |
| --- | --- |
| Internal document revision | rev.1 |
| External document version | 0.1.0-dev |
| Last edited | 2026-12-23T13:17:03+00:00 |
| Status | Development baseline |

Upstream: [go-jose/go-jose](https://github.com/go-jose/go-jose), version 3.0.5, commit `be2f6548701d4ba561cd61c7d4a2f1289b66c273`, Apache-2.0, with a BSD-3-Clause part in `json`.

The project fixed three holes in version 4 only. These patches bring its own fixes to version 3, which [OpenCloud](../OpenCloud/README.md) still uses. Each patch keeps its original author and names the original commit.

| Patch | Fixes | Original commit |
| --- | --- | --- |
| 0001 | Deeply nested JSON crashes the program, CVE-2026-116586 | `a31af25` |
| 0002, 0003 | Broken encrypted data crashes the program, CVE-2026-116585 | `6b364f3`, `74114c2` |
| 0004 | A huge RSA key uses too much processor time, CVE-2026-116587 | `a0111f8` |

Patch 0004 was adapted by hand. Its changes to the order of algorithm checks are left out, because version 3 has no such list when it reads a message. It also adds two tests that are not in the original.

**Changed behavior:** RSA keys above 4096 bits are refused, and so are private keys inside a message header. Set `MaxRSAModulusBits` to allow larger keys.

All tests of the package pass with the patches. Drop this scope when OpenCloud no longer uses version 3.
