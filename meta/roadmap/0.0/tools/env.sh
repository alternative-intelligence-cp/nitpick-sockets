# meta/roadmap/0.0/tools/env.sh -- sourced at the top of EVERY command block of cycle 0.0's subcycle plans, because a
# Bash call keeps no variables and no functions from the call before it. Set REPO first, to the dispatch's REPO line:
#
#     REPO=<the dispatch's REPO>; . "$REPO/meta/roadmap/0.0/tools/env.sh"
#
# THE PATHS ARE THE CHECKOUT'S: `WB` is the directory above it (the workbench), `NPK_TREE` the compiler beside that,
# `CHECK` the workbench's `skills/check/scripts`, and `check_refs` resolves `CLAUDE.md`'s two links up into the
# workbench, `../BOARD.md` and `../WORKSTREAMS.md` -- so a block run in a relocated copy finds another workbench or
# none (and, without those two files, two `broken-link` findings in every `refs`), and the blocks are run in the
# checkout the dispatch names. `$NPK_TREE` is read with `git show` and `git rev-parse`
# alone. The toolchain is the pin's (`f3143f65`; `934cb5c2` for the old-pin leg), LLVM 20.1.8, the machine's own: `llc`, `opt`, `ld.lld` are
# found on PATH, and every step 0 block prints what each reports -- anything but 20.1.8 is a stop. `$NPKC` and
# `$NPKRT` come from the dispatch's TOOLCHAIN line when it sets them, and from the workbench's copy of the pin when it
# does not. TMPDIR is this cycle's scratch, `$A/tmp`; every `rm` names its target through `${VAR:?}`; nothing printed
# carries a path above the repository, so no output carries a home directory into a record.
: "${REPO:?set REPO to the REPO line of the dispatch, first}"
REPO=$(realpath "$REPO")
WB=$(realpath "$REPO/..")
NPK_TREE="${NPK_TREE:-$(realpath "$WB/../nitpick")}"
# 2026-12-17 (0.0.0a): the compiler tree is the caller's when it sets NPK_TREE, and the clone beside the
# workbench when it does not; the pin is 84f79d41 (landing 177d2v), the old-pin leg 2e1cb4a, chosen by
# NPK_PIN_LEG=old (anything else, or unset, is the new pin); and a tree that lacks the pin read STOPS the call
# with a message, because `git show` of a missing object prints nothing and exits 0 inside a command
# substitution, which makes every fact of a block empty and every block "pass" (measured 2026-12-17).
# 2026-12-21 (the re-pin to 934cb5c2): the pin is 934cb5c2 and the old-pin leg 84f79d41, as PIN and OLD_PIN below.
# 2026-12-24 (the re-pin to f3143f65): the pin is f3143f65 and the old-pin leg 934cb5c2, as PIN and OLD_PIN below; the line above is the re-pin before.
OLD_PIN=934cb5c2
OLD_PIN_FULL=934cb5c2bbb03c7e7d8886961cd4c083a0105cd1
PIN=f3143f65
PIN_FULL=f3143f6549a9680c60dab31c4f8e60c7b2386e7b
if [ "${NPK_PIN_LEG:-}" = old ]; then PIN=$OLD_PIN; PIN_FULL=$OLD_PIN_FULL; fi
if ! git --no-optional-locks -C "$NPK_TREE" cat-file -e "$PIN_FULL^{commit}" 2>/dev/null; then
  echo "STOP: the compiler tree has no commit $PIN ($PIN_FULL): NPK_TREE names a tree that lacks the pin this block reads" >&2
  exit 1
fi
NPKC=${NPKC:-$WB/.internal/toolchain/$PIN/npkc}
NPKRT=${NPKRT:-$WB/.internal/toolchain/$PIN/npkrt.o}
NPKC_OLD=${NPKC_OLD:-$WB/.internal/toolchain/$OLD_PIN/npkc}
NPKRT_OLD=${NPKRT_OLD:-$WB/.internal/toolchain/$OLD_PIN/npkrt.o}
if [ "${NPK_PIN_LEG:-}" = old ]; then NPKC=$NPKC_OLD; NPKRT=$NPKRT_OLD; fi   # the dispatch's NPKC/NPKRT are the new pin's
TOOLS=$REPO/meta/roadmap/0.0/tools
A=$REPO/.internal/w00
CHECK=$WB/skills/check/scripts
mkdir -p "$A/tmp"
TMPDIR=$A/tmp
export NPKC NPKRT NPKC_OLD NPKRT_OLD TMPDIR A TOOLS

# Compile each file as a root from its own directory: `<file>: compiles`, or each diagnostic's code and its site in
# the file, `CODE L:C`, in the order the compiler reports them, and `npkc` exit status beside them.
#     codes <file>...     (a relative file is the repository's)
codes() {
  local f src out rc b
  for f in "$@"; do
    src=$f; [ "${f#/}" = "$f" ] && src="$REPO/$f"
    b=$(basename "$src")
    out=$(cd "$(dirname "$src")" && "$NPKC" "$b" -o /dev/null 2>&1)
    rc=$?
    if [ -z "$out" ] && [ "$rc" = 0 ]; then echo "$b: compiles"; continue; fi
    echo "$b: npkc $rc -- $(printf '%s\n' "$out" | grep -oE '^NITPICK-[A-Z]+-[0-9]+ [^ ]+:[0-9]+:[0-9]+' \
      | sed -E 's|^(NITPICK-[A-Z]+-[0-9]+) [^ ]*:([0-9]+:[0-9]+)$|\1 \2|' | tr '\n' ' ' | sed 's/ $//')"
  done
}

# Build each file as a program and run it at -O0 and through `opt -O2`: `npkc`, `llc`, `ld.lld`, the binary -- all
# four, because `npkc` exit 0 is not a module `llc` accepts. A file carrying `// mem-cap-mib: N` runs under that
# address-space cap (`ulimit -v`), as the harness will run it, after a floor program built by the same toolchain
# under the same cap -- the control `PLAYBOOK.md` §9 asks for -- whose exit is printed first.
#     run4 <file>...     (a relative file is the repository's)
run4() {
  local f src b o r0 r2 cap pre
  mkdir -p "$A/run4"
  for f in "$@"; do
    src=$f; [ "${f#/}" = "$f" ] && src="$REPO/$f"
    b=$(basename "$src" .npk); o="$A/run4/$b"
    if ! ( cd "$(dirname "$src")" && "$NPKC" "$(basename "$src")" -o "$o.ll" ) > "$o.npkc" 2>&1; then
      echo "$b: npkc refused -- $(grep -oE '^NITPICK-[A-Z]+-[0-9]+' "$o.npkc" | sort -u | tr '\n' ' ')"; continue
    fi
    if ! llc -O0 -filetype=obj -relocation-model=static "$o.ll" -o "$o.o" 2> "$o.llc"; then
      echo "$b: llc refused -- $(grep -m1 -oE "use of undefined value '[^']+'" "$o.llc")"; continue
    fi
    ld.lld -static "$o.o" "$NPKRT" -o "$o"
    opt -O2 -S "$o.ll" -o "$o.2.ll" && llc -O2 -filetype=obj -relocation-model=static "$o.2.ll" -o "$o.2.o" \
      && ld.lld -static "$o.2.o" "$NPKRT" -o "$o.2"
    cap=$(grep -m1 -oE '^// mem-cap-mib: [0-9]+' "$src" | grep -oE '[0-9]+$')
    if [ -n "$cap" ]; then
      floor_program
      ( ulimit -v $((cap * 1024)); "$A/floor/floor" ); pre="under ${cap} MiB the floor program exits $?; "
      ( ulimit -v $((cap * 1024)); "$o" > /dev/null 2>&1 ); r0=$?
      ( ulimit -v $((cap * 1024)); "$o.2" > /dev/null 2>&1 ); r2=$?
    else
      pre=""; "$o" > /dev/null 2>&1; r0=$?; "$o.2" > /dev/null 2>&1; r2=$?
    fi
    echo "$b: ${pre}-O0 $r0, -O2 $r2"
  done
}

# Build each file as `run4` does, then run each leg N times -- a program with a timing dimension states a verdict only
# over many runs (CONTRIBUTING.md: "anything with a timing dimension runs forty times"): `<b>: N runs a leg; -O0
# exits: <code> x<count> ...; -O2 exits: ...`. A refusal at any stage is printed as `run4` prints it.
#     stress4 <N> <file>...
stress4() {
  local n=$1 f src b o k r0 r2; shift
  mkdir -p "$A/run4"
  for f in "$@"; do
    src=$f; [ "${f#/}" = "$f" ] && src="$REPO/$f"
    b=$(basename "$src" .npk); o="$A/run4/$b"
    if ! ( cd "$(dirname "$src")" && "$NPKC" "$(basename "$src")" -o "$o.ll" ) > "$o.npkc" 2>&1; then
      echo "$b: npkc refused -- $(grep -oE '^NITPICK-[A-Z]+-[0-9]+' "$o.npkc" | sort -u | tr '\n' ' ')"; continue
    fi
    llc -O0 -filetype=obj -relocation-model=static "$o.ll" -o "$o.o" && ld.lld -static "$o.o" "$NPKRT" -o "$o"
    opt -O2 -S "$o.ll" -o "$o.2.ll" && llc -O2 -filetype=obj -relocation-model=static "$o.2.ll" -o "$o.2.o" \
      && ld.lld -static "$o.2.o" "$NPKRT" -o "$o.2"
    r0=""; r2=""
    for k in $(seq "$n"); do "$o" > /dev/null 2>&1; r0="$r0 $?"; "$o.2" > /dev/null 2>&1; r2="$r2 $?"; done
    echo "$b: $n runs a leg; -O0 exits:$(printf '%s\n' $r0 | sort -n | uniq -c | awk '{printf " %s x%s", $2, $1}');" \
      "-O2 exits:$(printf '%s\n' $r2 | sort -n | uniq -c | awk '{printf " %s x%s", $2, $1}')"
  done
}

# A program that allocates nothing, built once by the pinned toolchain: the control under an address-space cap.
floor_program() {
  [ -x "$A/floor/floor" ] && return 0
  mkdir -p "$A/floor"
  printf '%s\n' 'mod:floor;' '' 'func:main = int32(cstring[]:_~argv) {' '    exit 0i32;' '};' '' \
    'func:failsafe = int32(Error:e) {' '    pick (e) {' '        (HeapBadRequest)    { exit 91i32; },' \
    '        (HeapOom)           { exit 92i32; },' '        (Unreachable)       { exit 95i32; },' \
    '        (WildLeak)          { exit 96i32; },' '        (StackExhausted)    { exit 106i32; },' \
    '        (MachineFault)      { exit 107i32; },' '        (*)                 { exit 99i32; }' '    }' \
    '    exit 9i32;' '};' > "$A/floor/floor.npk"
  ( cd "$A/floor" && "$NPKC" floor.npk -o floor.ll ) && llc -O0 -filetype=obj -relocation-model=static \
    "$A/floor/floor.ll" -o "$A/floor/floor.o" && ld.lld -static "$A/floor/floor.o" "$NPKRT" -o "$A/floor/floor"
}

# The identities `NITPICK-REACH-003` names for a root that imports <file> and declares no `failsafe` -- what a
# consumer of that module owes (`PLAYBOOK.md` §6, the compiler as the oracle). The root is written in `$A/reach`,
# importing the file by its relative path, compiled, and removed.
#     bill <file>...     (a relative file is the repository's)
bill() {
  local f src d="$A/reach" r
  mkdir -p "$d"; r="$d/zz_reach_root.npk"
  for f in "$@"; do
    src=$f; [ "${f#/}" = "$f" ] && src="$REPO/$f"
    printf 'mod:zz_reach_root;\n\nuse "%s".*;\n\nfunc:main = int32(cstring[]:_~argv) {\n    exit 0i32;\n};\n' \
      "$(realpath --relative-to="$d" "$src")" > "$r"
    echo "$(basename "$src"): $(cd "$d" && "$NPKC" zz_reach_root.npk -o /dev/null 2>&1 \
      | grep -oE '[0-9]+ identities: [^-]*' | sed 's/ *$//')"
  done
  rm -rf "${d:?}"
}

# The steps' patches applied in order to a throwaway clone of HEAD -- the check that the tree is the one they were
# cut from, before any is applied here. `--shared`, so it costs no object copy; removed after.
#     dryrun <subcycle> <step>...
dryrun() {
  local d="$A/dry" sub=$1 n; shift
  rm -rf "${d:?}"; git clone -q --shared "$REPO" "$d"
  for n in "$@"; do python3 -B "$TOOLS/apply.py" "$d" "$sub" "$n" | sed 's/^/dry run: /'; done
  rm -rf "${d:?}"
}

# The workbench's reference check over the repository, its exit status read on its own line -- never through a pipe.
#     refs
refs() {
  ( cd "$REPO" && python3 -B "$CHECK/check_refs.py" . ) > "$A/refs.out" 2>&1
  echo "check_refs exit $?"
  sed -E 's/  +/ /g' "$A/refs.out"
}

# `apply.py`'s label checks, each seen to STOP on a mutated copy of this plan's folder: a bare PD-161 in the first of
# the nine added lines of 0.0.0's step 3 that carry @@PD-161@@ (its dated note under `SK-023`), and the same label in
# lower case there, `pd-161`; @@PD-162@@ cited in 0.0.0's step 1, which step 4 declares; and, planted in step 1, a number
# past the base -- `SK-` and the base plus 900, made here and named in the output, so no file of the plan writes it --
# and @@PD-999@@, which no step declares. The copy is applied to no tree -- the checks stop it before `git apply` runs,
# and a check that did not would fail on the missing directory instead, a different line -- and is removed after.
#     label_mutants
label_mutants() {
  local d="$A/labels" sk
  sk="SK-$(( $(sed -n 's/^base SK-//p' "$TOOLS/decisions.txt") + 900 ))"
  rm -rf "${d:?}"; mkdir -p "$d"; cp -r "$TOOLS/.." "$d/plan"
  sed -i '0,/^+.*@@PD-161@@/s/@@PD-161@@/PD-161/' "$d/plan/0.0.0_tools/step3.patch"
  echo "label mutant, a bare PD-161 in 0.0.0's step 3: $(python3 -B "$d/plan/tools/apply.py" "$d/none" 0.0.0 3 2>&1)"
  cp "$TOOLS/../0.0.0_tools/step3.patch" "$d/plan/0.0.0_tools/step3.patch"
  sed -i '0,/^+.*@@PD-161@@/s/@@PD-161@@/pd-161/' "$d/plan/0.0.0_tools/step3.patch"
  echo "label mutant, a lower-case pd-161 in 0.0.0's step 3: $(python3 -B "$d/plan/tools/apply.py" "$d/none" 0.0.0 3 2>&1)"
  cp "$TOOLS/../0.0.0_tools/step3.patch" "$d/plan/0.0.0_tools/step3.patch"
  sed -i '0,/^+\/\/ PROBE 04 /s//+\/\/ @@PD-162@@ PROBE 04 /' "$d/plan/0.0.0_tools/step1.patch"
  echo "label mutant, @@PD-162@@ cited in 0.0.0's step 1: $(python3 -B "$d/plan/tools/apply.py" "$d/none" 0.0.0 1 2>&1)"
  cp "$TOOLS/../0.0.0_tools/step1.patch" "$d/plan/0.0.0_tools/step1.patch"
  sed -i "0,/^+\/\/ PROBE 04 /s//+\/\/ $sk PROBE 04 /" "$d/plan/0.0.0_tools/step1.patch"
  echo "label mutant, a number past the base in 0.0.0's step 1: $(python3 -B "$d/plan/tools/apply.py" "$d/none" 0.0.0 1 2>&1 | sed "s/$sk/the base plus 900/")"
  cp "$TOOLS/../0.0.0_tools/step1.patch" "$d/plan/0.0.0_tools/step1.patch"
  sed -i '0,/^+\/\/ PROBE 04 /s//+\/\/ @@PD-999@@ PROBE 04 /' "$d/plan/0.0.0_tools/step1.patch"
  echo "label mutant, a placeholder no step declares in 0.0.0's step 1: $(python3 -B "$d/plan/tools/apply.py" "$d/none" 0.0.0 1 2>&1)"
  rm -rf "${d:?}"
}

# Whether a file's first line is a research digest's heading, `# <topic> — research digest` -- the line by which
# `sweep.py` leaves a digest out of every sweep (its `DIGEST`, after the workbench research skill's §5), so a digest
# filed with another first line would be swept as live text: `first line a digest heading`, or `... NOT ...`.
#     heading <file>
heading() {
  python3 -B -c 'import os, sys; sys.path.insert(0, sys.argv[1]); import sweep
first = open(sys.argv[2], encoding="utf-8").readline() if os.path.isfile(sys.argv[2]) else ""
print("first line %sa digest heading" % ("" if sweep.DIGEST.match(first.rstrip("\n")) else "NOT "))' "$TOOLS" "$1"
}

# Each research digest's `As of` date and whether its first line is a digest's heading, one line a digest, then how
# many are within 90 days of today -- a security digest is stale after 90 days (its `sensitivity:` line). The
# comparator masks dates, so on a stale digest it is this count that differs; the function returns non-zero when a
# digest is stale or has no `As of` line. A name is a file of `meta/research/` (`security-defects`), a path is used
# as it stands; a digest dated exactly 90 days ago is fresh.
#     research_fresh <name or path>...
research_fresh() {
  local f p d n=0 m=0 cut
  cut=$(date -d "90 days ago" +%F)
  for f in "$@"; do
    case $f in */*) p=$f ;; *) p=$REPO/meta/research/$f.md ;; esac
    d=$(grep -m1 -oE 'As of [0-9]{4}-[0-9]{2}-[0-9]{2}' "$p" 2>/dev/null)
    echo "research: $(basename "$p") ${d:-MISSING}; $(heading "$p")"
    m=$((m + 1))
    if [ -n "$d" ] && [[ ! "${d#As of }" < "$cut" ]]; then n=$((n + 1)); fi
  done
  echo "research: digests within 90 days of today: $n of $m"
  [ "$n" = "$m" ]
}
