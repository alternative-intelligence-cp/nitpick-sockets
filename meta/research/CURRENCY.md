# Currency — the facts from outside the compiler tree this plan rests on

One row per standard, kernel fact, reference implementation, test-vector set and outside tool the plan names, with
the version pinned, the day it was checked, the primary source, and the decision that pins it (the workbench
research skill's §7). **A row unchecked for six months is stale, and a cycle whose rows are unchecked is not ready to
start**: each row not yet checked names the cycle that checks it, before that cycle starts. Facts about the language
are never rows here; they are read in the compiler's tree at the pinned commit. Created by cycle 0.0.1 (SK-110).

| Depends on | Pinned | Checked | Source | Decision |
|---|---|---|---|---|
| GitHub Actions' runner image — CI's `runs-on` | `ubuntu-24.04` | by cycle 0.0.1's first CI run, whose first step prints it, quoted in that subcycle's record | github.com/actions/runner-images | SK-109 |
| The runner's loopback — what the `loopback` stage runs over (`BUILD.md` B-5) | `127.0.0.1` and `::1`, each bound at port 0 | by the same run's first step | the run's log | SK-109 |
| LLVM's release asset — what CI installs | `LLVM-20.1.8-Linux-X64.tar.xz` at `llvmorg-20.1.8`; the version is the compiler's D-349, read in its tree | by the same run, which downloads it and asserts each tool's version | github.com/llvm/llvm-project/releases | SK-108 |
| LLVM's release asset by content — its sha256 and size | not pinned: CI fetches the asset by its version and asserts each tool's `--version` (SK-109) | not yet — cycle 0.0.2, which pins it: the asset's sha256 and size from a research digest its dispatch carries, which CI then checks every download against before unpacking it | github.com/llvm/llvm-project/releases | SK-109 |
| Python — the harness's interpreter | none chosen yet; the runner's version is printed by CI's first step | not yet — cycle 0.0.2, which writes the harness, names the version it needs | python.org | `SK-004` |
| The x86-64 socket syscall numbers (`SOCKET_MODEL.md` §1) | the fifteen in its table, "measured on the target platform on 2026-09-03", no kernel release named | not yet — cycle 0.2.0, which writes `src/sys/`, against the kernel's table at a named release; cycle 0.0.0's probes ran on them | the kernel's `arch/x86/entry/syscalls/syscall_64.tbl` | `SK-016`, `SK-007` |
| The kernel's structure layouts (`ADDRESS_MODEL.md` §2, `ANCILLARY_MODEL.md` §1) | `sockaddr_in` 16, `sockaddr_in6` 28, `sockaddr_un` 110, `sockaddr_storage` 128, `msghdr` 56, `iovec` 16, `cmsghdr` 16, `ucred` 12 | by cycle 0.0.0's probes 02 and 03, which assert each by running, and cycle 0.0.1's probe 16, which round-trips `sockaddr_storage`, `cmsghdr` and `ucred` through the kernel as A-4 asks; `sockaddr_un`'s 110 is asserted by `#size_of` alone, its round trip handed to cycle 0.1.2 | the kernel's uapi headers; the probes | `SK-016`, SK-102 |
| The kernel feature floor (`COMPAT.md` W-3) | `accept4` 2.6.28, `SOCK_NONBLOCK`/`SOCK_CLOEXEC` 2.6.27, `MSG_CMSG_CLOEXEC` 2.6.23, `SO_REUSEPORT` 3.9; the floor Linux 3.9 | not yet — cycle 0.2.0, before it starts | man-pages at a named release | `SK-003`, `SK-007` |
| `net.core.somaxconn`'s default (`SOCKET_MODEL.md` K-16) | 4096 "since Linux 5.4" | not yet — cycle 0.2.3, which writes `listen` and its note | the kernel's documentation at a named release | none; K-16 states it |
| `SCM_MAX_FD` (`ANCILLARY_MODEL.md` N-5) | 253 | not yet — cycle 0.5, which writes the descriptor-passing path | the kernel's source at a named release | none; N-5 states it |
| The IPv6 text and canonical forms (`ADDRESS_MODEL.md` A-20, A-24) | RFC 4291 §2.2; RFC 5952 | by research item 2 below | rfc-editor.org | none; A-20 and A-24 state them |
| IPv4 text strictness, and the defects of the parsers that are not strict (`ADDRESS_MODEL.md` A-19) | `inet_pton`'s four decimal octets; "CVEs in more than one language's standard library", none named | by research item 1 below | cve.org, nvd.nist.gov | `SK-036` |
| POSIX's short-write contract (`STREAM_MODEL.md` T-17) | "the POSIX contract", no edition named | not yet — cycle 0.3, which writes `write_all`, at POSIX.1-2024 | pubs.opengroup.org | none; T-17 states it |
| RFC 5952 — the IPv6 text form A-24 writes, and the RFC 4291 forms A-20 must accept | August 2010, Proposed Standard, "Updates: 4291" | 2026-10-29, read twice: its RFC Editor status page answered HTTP 502 (research item 2's digest), and the IETF datatracker shows no obsoleting or updating RFC, and the RFC Editor's errata page twelve errata that change no address example (research item 3's) | rfc-editor.org/rfc/rfc5952; datatracker.ietf.org/doc/rfc5952; errata.rfc-editor.org/rfc/rfc5952 | none; A-20 and A-24 state it |
| os-test's `basic/arpa_inet/inet_ntop.c` — a cross-check of A-24's output | ISC; HEAD `8e790a45188ac67b550ba62cdde4103b253f5ce8` of 2026-10-19, its newest `published-*` tag being older; 9 vectors, 2 IPv4 and 7 IPv6 | 2026-10-29, by research item 3 below; compared at the conformance stage, cycle 0.1, and copied into the tests only with its licence and revision | gitlab.com/sortix/os-test | SK-110 |
| glibc's `resolv/tst-inet_pton.c` — a cross-check of A-19's and A-20's refusals | LGPL-2.1-or-later; master on 2026-10-29, no release tag resolved; 106 entries with their expected bytes, 4 accepted as `AF_INET` and 37 as `AF_INET6` | 2026-10-29, by research item 3 below; compared with A-19's table at the conformance stage, cycle 0.1, and copied into the tests only with its licence and revision | sourceware.org/git/glibc.git | SK-110 |
| Research item 1 below — known defects in the prior art and the reference implementations | what its digest records, as of its date | 2026-10-29, by [`security-defects.md`](security-defects.md), which cycle 0.0's research gate filed; stale after 2027-01-27 | cve.org, nvd.nist.gov, each implementation's tracker | SK-110 |
| Research item 2 below — the standards bodies' current guidance | what its digest records, as of its date | 2026-10-29, by [`security-guidance.md`](security-guidance.md), which the same gate filed; stale after 2027-01-27 | rfc-editor.org, pubs.opengroup.org, the kernel's documentation and man-pages at a named release | SK-110 |
| Research item 3 below — the current test vectors | what its digest records, as of its date | 2026-10-29, by [`security-vectors.md`](security-vectors.md), which the same gate filed; stale after 2027-01-27 | each vector set's repository or standard, at a named revision | SK-110 |

## The research this library owes, because it is security-sensitive

**`nsockets` is security-sensitive** (SK-110): it parses addresses from text (`ADDRESS_MODEL.md` A-19 … A-24, and
`SK-036` treats its refusals as a security claim), walks control messages another process sent (`ANCILLARY_MODEL.md`
N-9 … N-11, and `VERIFICATION.md` Z-3: "the only place in this library where attacker-adjacent binary data drives an
offset"), passes descriptors between processes (N-2) and reads a peer's credentials (N-13 … N-17). So the workbench
research skill's §8 applies, and its three requests are owed, each in its §3 shape and `sensitivity: security` — two
independent primaries, stale after ninety days — each filed here as a digest its row cites. Each request, with what
would change the plan if it came true, is written out in full in cycle 0.0.0's plan, §13:

1. **Known defects** in the prior art and the reference implementations of the five surfaces the library parses or
   decodes: IPv4 and IPv6 text addresses, `sockaddr_un` paths, `cmsghdr` walks, `SCM_RIGHTS`, and
   `SO_PEERCRED`/`SCM_CREDENTIALS`. *Would change the plan if* a defect class reaches one of the five that no rule
   refuses or tests.
2. **The standards bodies' current guidance** for the surfaces the rules rest on: the IPv6 addressing architecture
   and text form (RFC 4291, RFC 5952), IPv4 dotted-quad strictness, IPv4-mapped addresses, and POSIX.1-2024's socket
   interfaces. *Would change the plan if* a cited RFC is obsoleted or updated where a rule depends on it, current
   guidance contradicts a rule, or POSIX specifies an interface the library uses differently from the Linux
   behaviour its specifications state.
3. **The current test vectors** for IPv4 and IPv6 text-address parsing and formatting, and for `cmsghdr` and
   `SCM_RIGHTS` handling, with their versions and primary copies. *Would change the plan if* a maintained set exists
   that cycle 0.1's conformance stage should pin, or a set the specifications cite has a newer revision.

**They gated cycle 0.0's work** (SK-110): cycle 0.0.0's research gate filed the three digests here on 2026-10-29,
before any probe ran, and the plan was re-cut that day on the libraries' seat's rulings. The orchestrator dispatches the
requests to the researcher, who never writes into a repository. A finding that asked the language a question became a
cycle-0.0 probe; every other is held where its subject is decided — a row of this table, a specification, or the
roadmap item of the cycle that owns it — or this section says who decides it; none is dropped for want of a probe (the
workbench plan skill's note of 2026-10-16). What each digest found, and where each finding is held:

- **[`security-defects.md`](security-defects.md)**, item 1, found published defects in all five surfaces. An IPv4
  octet's leading zero read as octal (CVE-2021-29921, -29922 and -29923) is held by `ADDRESS_MODEL.md` A-19 and
  `SK-036`'s dated note; `::` and group counting by A-20 and A-22, with `TESTING.md` V-9's fixed cases; an overlong
  `sun_path` by A-13. Initialisation on the IPv4-in-IPv6 path asked the language, and probe 15 answers its direct read:
  refused, `NITPICK-ASSIGN-001` (A-22's dated note), which closes D3 for that read, not for every road to it (A-22's
  second dated note names the roads); its `$$m` face, open at `2e1cb4a`, is closed at `84f79d41`, which carries the
  compiler's DEF-345 fix (probe 15b, the same note). The `cmsghdr` walk's arithmetic, its final empty header and its
  tail padding, which no rule held, are `ANCILLARY_MODEL.md` N-19, with V-12's fixed cases, and the `uint64`
  subtraction N-19 relies on traps as `IntOverflow` (cycle 0.0.0's §1.4, the gate's P1'). The credential defects are
  held by N-13 … N-17.
- **[`security-guidance.md`](security-guidance.md)**, item 2, found RFC 4291 current and RFC 5952 its text form's
  update. A-19's leading-zero refusal stands, deliberately stricter than POSIX.1-2024's `inet_pton` (Austin Group
  Defect 1573): its sentence names glibc and RFC 3986 §3.2.2, its table gains the two spellings where they part, and
  `SK-036` its dated note. A-20 already accepts every RFC 4291 form, and reads its dotted-quad tail by A-19's rules;
  `::a.b.c.d` parses and is never converted (`SK-037`). RFC 5952's own status page did not answer, so its row above
  carries a second read. POSIX's one documented difference from Linux, `accept`'s `O_NONBLOCK` inheritance, goes to
  `COMPAT.md`, whose matrix cycle 0.10 fills.
- **[`security-vectors.md`](security-vectors.md)**, item 3, found no maintained vector set for the whole semantics.
  Two cross-check corpora are rows above, os-test's `inet_ntop.c` and glibc's `tst-inet_pton.c`; the `cmsghdr` and
  `SCM_RIGHTS` sets are test programs only, read by cycle 0.5, which writes the walk.

A later cycle reads the three dates before it starts, since each is stale ninety days after its own, and all three are
re-run at hardening, cycle 0.10.
