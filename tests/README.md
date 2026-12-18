# `tests/`

| Directory | Stage | Contents |
|---|---|---|
| `probe/` | `program` | the cycle-0.0 language and kernel probes that run; **never deleted** |
| `probe/refused/` | `compile`, `negative` | the cycle-0.0 probes refused on purpose, each with its exact code; **never deleted** |
| `conformance/` | `compile`, `positive` | the public API compiles, links and runs in a program that only imports it |
| `unit/` | `program` | the pure layers, judged by exit code |
| `unit/net/` | `loopback` | the socket layers, over `socketpair` and `127.0.0.1` |
| `unit/extern/` | `network` | the two tests that need an outside host |
| `rejection/` | `check` | programs the compiler must refuse, with exactly the expected codes |
| `fixtures/` | `fixture` | captured wire bytes and fuzz corpora, byte-stable |

Every test binds to **port 0** and uses the **abstract namespace** for
`AF_UNIX`. Expectations live in the test file. Governed by
`../meta/specs/TESTING.md`.

*(2026-12-18, cycle 0.0.1, SK-108: `conformance/` was `accept`'s, which the
compiler's `tools/check` judges without linking or running the program; the
manifest's entries are the three rows above, in the compiler's stage
vocabulary.)*
