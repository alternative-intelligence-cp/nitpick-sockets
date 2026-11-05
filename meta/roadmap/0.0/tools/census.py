#!/usr/bin/env python3
"""Cycle 0.0 -- THE CENSUS READ BY HAND (the workbench `PLAYBOOK.md` §12's twins bullet, tightened again on
2026-10-31 by `management_10`'s ruling of 06:15): every hit of a broad grep for a subject, keyed on its referents as
well as its claim's words, over every region of the tree, read by hand and classed; this tool re-runs the grep and
holds the tree to the classes the census committed.

    python3 -B census.py run     "$REPO" <subcycle>         the grep, its regions, and the hits against the census
    python3 -B census.py control "$REPO" <subcycle>         every plant, each run in memory, and the reader's stops
    python3 -B census.py plant   "$REPO" <subcycle> <id>    `run` with that one plant read into its file in memory
    python3 -B census.py list    "$REPO" <subcycle>         every hit with its text, for a reader (no check)

THE CENSUS is `<subcycle>_tools/census.txt` BESIDE THIS SCRIPT, one directive a line, fields split at " | ", `#` a
comment:

    pattern: <subject> | <regex>       the grep, one line per subject; matched case ignored, ASCII rules, per line
    tree: <text>                       the tree the census was read on
    count: <n>                         the hits the census lists
    hit: <path>:<line> | <subjects> | <CLASS> | <reason>      <subjects> is the pattern subjects the line matches,
                                       joined by `+`; CLASS is A, D, N or S (the file's header defines each)
    plant: <id> | <region> | <in|out> | <path> | <where> | <text>     <where> is `insert:<n>` (a new line before line
                                       n), `append:<n>` (at line n's end), `instring:<n>` (after line n's first `"`)
                                       or `line:<n>` (line n as it stands, the text `-`: a control that plants nothing);
                                       <text> is read from the character after its ` | `, white space at its start kept

THE GREP is the patterns OR-ed, run per line over every file `git ls-files` lists (its working-tree text), exactly as
`git grep -n -i -P -e '<regex>' -- .` reads it: `run` runs that `git grep` too and stops unless its count per file is
this reader's. THE REGIONS are structural, never a word list. A line is out of the census only by where it stands:

    * a `.npk` line's CODE, in a `.npk` file or in a patch's line whose file is one: its `//` comment and every string
      literal stay in, and the line is a hit when either matches. Every other file is read whole, every line of it --
      a Markdown fence of any kind, a table, a patch's header, context, removed and added lines, a tool's source;
    * a `class:` line of a `subjects.txt`: `tools/subjects.py`'s own verdicts, which the census never inherits;
    * this census file: the census is out of its own grep;
    * the subcycle's own plan from its `## Execution record` heading on: the entries its steps write as they run,
      after the census was read, which no census line can hold.

`run` prints, with no subject's words in its output: the raw lines the grep matches and `git grep`'s agreement, the
lines each region keeps out, the hits, and the census's count and classes, then each hit the census does not list,
each line it lists that is no hit, each hit whose subjects differ, and each hit classed S. It exits 0 when the hits
are the census's lines, line for line, with the census's subjects, and none is S; 1 when one is not; 2 on a STOP.

`plant` is `run` with one plant read into a copy of its file held in memory, nothing written, and the census's lines
of that file renumbered past an inserted line: a plant the census reads is a hit it does not list, exit 1; a plant a
region keeps out changes nothing, exit 0. `git grep` cannot see a plant held in memory, so `plant` does not run it.
`control` runs every plant so, each one as planted when an `in` plant gives exit 1 by its own line alone and an `out`
plant exit 0, then the reader's branches, each planted and each a STOP or a 1 as named. It exits 0 when every check
holds, 1 when one does not, 2 on a STOP outside the planted ones.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = ("A", "D", "N", "S")
FIELDS = {"pattern": 2, "tree": 1, "count": 1, "hit": 4, "plant": 6}
SUBJECTS = re.compile(r"(^|/)subjects\.txt$")
PATCH_HEAD = ("diff --git ", "index ", "--- ", "+++ ", "@@ ", "new file mode", "deleted file mode", "old mode",
              "new mode", "similarity index", "rename from", "rename to", "\\ No newline")
WHERE = re.compile(r"^(insert|append|instring|line):[0-9]+$")
ORDER = ("a .npk line's code", "subjects.txt's class lines", "the census file", "the plan's execution record")


class Stop(Exception):
    pass


def census_path(sub):
    return os.path.join(HERE, "..", "%s_tools" % sub, "census.txt")


def parse(text, where="census.txt"):
    c = {"patterns": [], "tree": None, "count": None, "hits": {}, "plants": []}
    ids = set()
    for n, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.startswith("#"):
            continue
        kind, sep, rest = line.partition(": ")
        if not sep or kind not in FIELDS:
            raise Stop("%s:%d is not a directive" % (where, n))
        if kind == "tree":
            parts = [rest.strip()]
        elif kind == "pattern":
            parts = [p.strip() for p in rest.split(" | ", 1)]
        elif kind == "plant":
            parts = rest.split(" | ", 5)
            parts = [p.strip() for p in parts[:5]] + [p.rstrip() for p in parts[5:]]
        else:
            parts = [p.strip() for p in rest.split(" | ", FIELDS[kind] - 1)]
        if len(parts) != FIELDS[kind] or any(not p for p in parts):
            raise Stop("%s:%d: `%s:` takes %d field(s)" % (where, n, kind, FIELDS[kind]))
        if kind == "pattern":
            try:
                c["patterns"].append((parts[0], re.compile(parts[1], re.I | re.A)))
            except re.error as e:
                raise Stop("%s:%d: the pattern does not compile (%s)" % (where, n, e))
        elif kind == "tree":
            c["tree"] = parts[0]
        elif kind == "count":
            if not parts[0].isdigit():
                raise Stop("%s:%d: the count is not a number" % (where, n))
            c["count"] = int(parts[0])
        elif kind == "hit":
            key = parts[0]
            if not re.match(r"^[^:]+:[0-9]+$", key):
                raise Stop("%s:%d: `%s` is not <path>:<line>" % (where, n, key))
            if parts[2] not in CLASSES:
                raise Stop("%s:%d: class `%s` is not one of %s" % (where, n, parts[2], ", ".join(CLASSES)))
            if key in c["hits"]:
                raise Stop("%s:%d: `%s` is listed twice" % (where, n, key))
            c["hits"][key] = (parts[1], parts[2], parts[3])
        else:
            if parts[2] not in ("in", "out") or not WHERE.match(parts[4]):
                raise Stop("%s:%d: a plant takes `in` or `out`, and `insert:`, `append:`, `instring:` or `line:` <n>"
                           % (where, n))
            if (parts[4].startswith("line:")) != (parts[5] == "-"):
                raise Stop("%s:%d: a `line:` control plants nothing, its text `-`, and only it" % (where, n))
            if parts[0] in ids:
                raise Stop("%s:%d: plant `%s` is named twice" % (where, n, parts[0]))
            ids.add(parts[0])
            c["plants"].append(parts)
    if not c["patterns"]:
        raise Stop("%s holds no pattern" % where)
    if c["count"] is None or c["count"] != len(c["hits"]):
        raise Stop("%s: its count, %s, is not its %d hit lines" % (where, c["count"], len(c["hits"])))
    return c


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout


def tree(root):
    """{path: lines} of every file `git ls-files` lists, read as `git grep` reads the working tree."""
    code, top = git(root, "rev-parse", "--show-toplevel")
    if code or os.path.realpath(top.strip()) != os.path.realpath(root):
        raise Stop("%s is not a checkout's top -- the census would read no file, or a part of them" % root)
    out = {}
    for f in git(root, "ls-files", "-z")[1].split("\0"):
        p = os.path.join(root, f)
        if f and os.path.isfile(p):
            with open(p, encoding="utf-8", errors="surrogateescape") as fh:
                t = fh.read()
            lines = t.split("\n")
            if lines and lines[-1] == "":
                lines.pop()
            out[f] = lines
    return out


def npk_text(line):
    """A `.npk` line's comment and string literals, its code dropped: what the census reads of it."""
    keep, i, n = [], 0, len(line)
    while i < n:
        ch = line[i]
        if ch == '"':
            j, buf = i + 1, []
            while j < n and line[j] != '"':
                if line[j] == "\\" and j + 1 < n:
                    buf.append(line[j:j + 2]); j += 2
                    continue
                buf.append(line[j]); j += 1
            keep.append("".join(buf)); i = j + 1
            continue
        if line.startswith("//", i):
            keep.append(line[i + 2:])
            break
        i += 1
    return " ".join(keep)


def regions(path, lines, own):
    """[(line number, the text the census reads, or None and the region that keeps the line out)]."""
    if path == own["census"]:
        return [(k, None, "the census file") for k in range(1, len(lines) + 1)]
    out, record, target = [], False, ""
    npk, patch = path.endswith(".npk"), path.endswith(".patch")
    for k, x in enumerate(lines, 1):
        if patch:
            if x.startswith("diff --git "):
                target = x.rsplit(" b/", 1)[-1]
            elif x.startswith("+++ ") and x[4:] != "/dev/null":
                target = x[6:] if x.startswith("+++ b/") else x[4:]
            if x.startswith(PATCH_HEAD) or not x[:1] in ("+", "-", " "):
                out.append((k, x, None)); continue
            body = x[1:]
            out.append((k, npk_text(body), None) if target.endswith(".npk") else (k, body, None))
            continue
        if SUBJECTS.search(path) and x.startswith("class:"):
            out.append((k, None, "subjects.txt's class lines")); continue
        if path == own["plan"] and x.startswith("## Execution record"):
            record = True
        if record:
            out.append((k, None, "the plan's execution record")); continue
        out.append((k, npk_text(x), None) if npk else (k, x, None))
    return out


def subjects_of(patterns, text):
    return "+".join(s for s, rx in patterns if rx.search(text))


def read_tree(files, patterns, own):
    """(raw {path: count}, kept out {region: count}, hits {key: subjects})."""
    raw, out, hits = {}, {}, {}
    for f in sorted(files):
        lines = files[f]
        for k, text, why in regions(f, lines, own):
            if not subjects_of(patterns, lines[k - 1]):
                continue
            raw[f] = raw.get(f, 0) + 1
            if why is not None:
                out[why] = out.get(why, 0) + 1
                continue
            s = subjects_of(patterns, text)
            if s:
                hits["%s:%d" % (f, k)] = s
            else:
                out["a .npk line's code"] = out.get("a .npk line's code", 0) + 1
    return raw, out, hits


def own_paths(sub):
    return {"census": "meta/roadmap/0.0/%s_tools/census.txt" % sub, "plan": "meta/roadmap/0.0/%s.md" % sub}


def git_grep(root, patterns):
    rx = "|".join("(?:%s)" % p.pattern for _, p in patterns)
    p = subprocess.run(["git", "-C", root, "grep", "-c", "-i", "-P", "-e", rx, "--", "."],
                       capture_output=True, text=True)
    if p.returncode not in (0, 1):
        raise Stop("`git grep -P` cannot run in %s: %s" % (root, p.stderr.strip()[:200]))
    got = {}
    for line in p.stdout.splitlines():
        f, _, n = line.rpartition(":")
        got[f] = int(n)
    return got


def compare(listed, hits):
    """(lines to print, failed): the hits against the census's lines {key: (subjects, class, reason)}."""
    msgs, bad = [], False
    for key in sorted(set(hits) - set(listed)):
        msgs.append("HIT NOT IN THE CENSUS %s" % key); bad = True
    for key in sorted(set(listed) - set(hits)):
        msgs.append("IN THE CENSUS, NO HIT %s" % key); bad = True
    for key in sorted(set(hits) & set(listed)):
        if listed[key][0] != hits[key]:
            msgs.append("SUBJECTS DIFFER %s" % key); bad = True
    for key in sorted(listed):
        if listed[key][1] == "S":
            msgs.append("CLASSED S %s" % key); bad = True
    return msgs, bad


def classes(listed):
    by = {}
    for _, cls, _ in listed.values():
        by[cls] = by.get(cls, 0) + 1
    return ", ".join("%s %d" % (k, by.get(k, 0)) for k in CLASSES)


def load(root, sub):
    with open(census_path(sub), encoding="utf-8") as fh:
        c = parse(fh.read())
    return c, tree(root), own_paths(sub)


def run(root, sub):
    c, files, own = load(root, sub)
    raw, out, hits = read_tree(files, c["patterns"], own)
    gg = git_grep(root, c["patterns"])
    agree = gg == raw
    print("files read: %d, every one `git ls-files` lists" % len(files))
    print("lines the grep matches: %d in %d file(s); git grep -P %s (%d lines in %d file(s))"
          % (sum(raw.values()), len(raw), "agrees" if agree else "DISAGREES", sum(gg.values()), len(gg)))
    if not agree:
        for f in sorted(set(gg) | set(raw)):
            if gg.get(f) != raw.get(f):
                print("  GIT GREP %s: %s, this reader %s" % (f, gg.get(f, 0), raw.get(f, 0)))
    for r in ORDER:
        print("kept out, %s: %d" % (r, out.get(r, 0)))
    print("hits: %d; the census lists %d (count %d): %s" % (len(hits), len(c["hits"]), c["count"],
                                                             classes(c["hits"])))
    msgs, bad = compare(c["hits"], hits)
    for m in msgs:
        print("  " + m)
    return 1 if bad or not agree else 0


def plant(files, p):
    """(the planted file's lines, the planted line's number, its mode)."""
    _, _, _, path, where, text = p
    mode, n = where.split(":")
    n = int(n)
    if path not in files:
        raise Stop("plant %s: %s is not a file the census reads" % (p[0], path))
    lines = list(files[path])
    if n < 1 or n > len(lines) + (1 if mode == "insert" else 0):
        raise Stop("plant %s: %s has no line %d" % (p[0], path, n))
    if mode == "insert":
        lines.insert(n - 1, text)
    elif mode == "append":
        lines[n - 1] = lines[n - 1] + text
    elif mode == "instring":
        q = lines[n - 1].find('"')
        if q < 0:
            raise Stop("plant %s: %s:%d holds no string literal" % (p[0], path, n))
        lines[n - 1] = lines[n - 1][:q + 1] + text + lines[n - 1][q + 1:]
    return lines, n, mode


def planted_run(c, files, own, base, p):
    """`run` with plant p in memory: (exit, messages, the planted line a hit, the grep matches the planted line)."""
    path = p[3]
    lines, n, mode = plant(files, p)
    _, _, mine = read_tree({path: lines}, c["patterns"], own)
    hits = {k: v for k, v in base.items() if k.rsplit(":", 1)[0] != path}
    hits.update(mine)
    listed = {}
    for key, v in c["hits"].items():
        f, k = key.rsplit(":", 1)
        k = int(k)
        if f == path and mode == "insert" and k >= n:
            k += 1
        listed["%s:%d" % (f, k)] = v
    msgs, bad = compare(listed, hits)
    key = "%s:%d" % (path, n)
    return (1 if bad else 0), msgs, key in hits, bool(subjects_of(c["patterns"], lines[n - 1])), key


def as_planted(p, code, msgs, hit, whole, key):
    if p[2] == "in":
        return whole and hit and code == 1 and msgs == ["HIT NOT IN THE CENSUS %s" % key]
    return whole and not hit and code == 0


def one_plant(root, sub, pid):
    c, files, own = load(root, sub)
    p = next((x for x in c["plants"] if x[0] == pid), None)
    if p is None:
        raise Stop("no plant `%s` in the census" % pid)
    _, _, base = read_tree(files, c["patterns"], own)
    code, msgs, hit, whole, key = planted_run(c, files, own, base, p)
    print("plant %s (%s, %s) at %s: %s, %s" % (p[0], p[1], p[2], key, "a hit" if hit else "kept out",
          "as planted" if as_planted(p, code, msgs, hit, whole, key) else "NOT AS PLANTED"))
    for m in msgs:
        print("  " + m)
    return code


def control(root, sub):
    with open(census_path(sub), encoding="utf-8") as fh:
        text = fh.read()
    c = parse(text)
    files = tree(root)
    own = own_paths(sub)
    _, _, base = read_tree(files, c["patterns"], own)
    ok, n_in, n_out = True, 0, 0
    for p in c["plants"]:
        code, msgs, hit, whole, key = planted_run(c, files, own, base, p)
        good = as_planted(p, code, msgs, hit, whole, key)
        n_in += p[2] == "in"; n_out += p[2] == "out"
        ok &= good
        print("plant %s (%s, %s): %s, run with it exit %d%s" % (p[0], p[1], p[2], "a hit" if hit else "kept out",
              code, "" if good else " -- NOT AS PLANTED" + ("" if whole else " (the grep does not match it)")))
    print("plants: %d in and %d out, %s" % (n_in, n_out, "each as planted" if ok else "NOT ALL AS PLANTED"))
    # the reader's branches, each planted
    hdr = "\n".join(l for l in text.split("\n") if l.startswith(("pattern:", "tree:")))
    one = sorted(c["hits"])[0]
    hl = "hit: %s | %s | %s | %s" % ((one,) + c["hits"][one])
    pl = "plant: x | r | in | README.md | line:1 | -"
    branches = [
        ("a directive not in its form", hdr + "\ncount: 1\n" + hl + "\nhits " + one),
        ("an unknown class", hdr + "\ncount: 1\n" + hl.replace(" | %s | " % c["hits"][one][1], " | X | ", 1)),
        ("a line listed twice", hdr + "\ncount: 2\n" + hl + "\n" + hl),
        ("a count that is not the hit lines", hdr + "\ncount: 2\n" + hl),
        ("a pattern that does not compile", "pattern: x | (\ntree: t\ncount: 1\n" + hl),
        ("a plant named twice", hdr + "\ncount: 1\n" + hl + "\n" + pl + "\n" + pl),
        ("a control that plants a text", hdr + "\ncount: 1\n" + hl + "\n" + pl.replace("| -", "| x")),
    ]
    good_b = 0
    for name, body in branches:
        try:
            parse(body, "planted")
            got = "read"
        except Stop:
            got = "stop"
        good_b += got == "stop"
        print("reader: %s: %s" % (name, "a STOP" if got == "stop" else "READ -- NOT AS PLANTED"))
    cases = []
    c1 = dict(c["hits"]); del c1[one]
    cases.append(("a hit the census does not list", c1))
    c2 = dict(c["hits"]); c2["README.md:999999"] = ("x", "N", "planted")
    cases.append(("a census line that is no hit", c2))
    c3 = dict(c["hits"]); c3[one] = ("x",) + c["hits"][one][1:]
    cases.append(("a hit whose subjects differ", c3))
    c4 = dict(c["hits"]); c4[one] = c["hits"][one][:1] + ("S",) + c["hits"][one][2:]
    cases.append(("a hit classed S", c4))
    for name, listed in cases:
        _, bad = compare(listed, base)
        good_b += bad
        print("compare: %s: %s" % (name, "exit 1" if bad else "exit 0 -- NOT AS PLANTED"))
    stops = [("a root that is not a checkout's top", lambda: tree(os.path.join(root, "meta"))),
             ("a plant past its file's end", lambda: plant(files, ["x", "r", "in", "README.md", "line:999999", "-"])),
             ("a plant in a file the census does not read", lambda: plant(files, ["x", "r", "in", "no/such", "line:1",
                                                                                   "-"]))]
    for name, fn in stops:
        try:
            fn()
            got = "read"
        except Stop:
            got = "stop"
        good_b += got == "stop"
        print("%s: %s" % (name, "a STOP" if got == "stop" else "READ -- NOT AS PLANTED"))
    total = len(branches) + len(cases) + len(stops)
    print("the reader's branches: %d of %d as planted" % (good_b, total))
    return 0 if ok and good_b == total else 1


def listing(root, sub):
    c, files, own = load(root, sub)
    _, _, hits = read_tree(files, c["patterns"], own)
    for key in sorted(hits, key=lambda k: (k.rsplit(":", 1)[0], int(k.rsplit(":", 1)[1]))):
        f, n = key.rsplit(":", 1)
        print("%s | %s | %s" % (key, hits[key], files[f][int(n) - 1]))
    return 0


def main(argv):
    modes = {"run": 4, "control": 4, "list": 4, "plant": 5}
    if len(argv) < 2 or argv[1] not in modes or len(argv) != modes[argv[1]]:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    root, sub = os.path.realpath(argv[2]), argv[3]
    try:
        if argv[1] == "plant":
            return one_plant(root, sub, argv[4])
        return {"run": run, "control": control, "list": listing}[argv[1]](root, sub)
    except (Stop, OSError) as e:
        print("STOP: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
