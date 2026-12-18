# `src/` — the library

Nitpick source only. A module imports only what its row of
`../meta/specs/BUILD.md` B-18's table names (SK-106).
`lib.npk` is the umbrella and lists the public surface, one name per line,
because `use` is not transitive.
