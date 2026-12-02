#!/usr/bin/env python3
"""timeline-append.py , writes one line into log.md or changelog.md, in the right place.

NOT a hook. It sits beside git-bundle.sh and inbox-pr.sh for the same reason: many
skills write log.md and some write changelog.md, so a shared writer placed inside one
skill would make every other skill reach into that skill's private folder.

Why it exists rather than an instruction to insert at the top. Both files declare
newest-first in their own headers, `brain-lint` check 22 walks their dated SECTIONS, and
the row level was left to the writer on purpose. Writers choosing a position by hand put
rows out of order and append a new month under the previous month's heading. A script
that computes the position cannot.

Usage:
    timeline-append.py log       "2026-09-09 | [tag] what happened -> [[pointer]]"
    timeline-append.py changelog "2026-09-09 | [surface] what | why -> [[detail]]"

It refuses a line over its file's cap, refuses a line that does not open with an ISO
date, and refuses a date in the future. It prints the section it wrote into.
"""
import re
import sys
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

SPECS = {
    "log": {
        "path": REPO_ROOT / "log.md",
        "cap": 320,
        # log.md groups by month: `## 2026-09`
        "heading": lambda d: f"## {d[:7]}",
        "heading_re": re.compile(r"^## (\d{4}-\d{2})\s*$"),
    },
    "changelog": {
        "path": REPO_ROOT / "changelog.md",
        "cap": 400,
        # changelog.md groups by ERA, and the current era is the first `## v` heading.
        # A new era is a decision with an author, so this script never creates one.
        "heading": None,
        "heading_re": re.compile(r"^## v\d+\.\d+\b"),
    },
}

ROW = re.compile(r"^(\d{4}-\d{2}-\d{2}) \| ")
ERA_RANGE = re.compile(r"(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})")


def fail(message):
    print(f"STOP: {message}", file=sys.stderr)
    raise SystemExit(2)


def _groups(body):
    """Split a section body into date groups, dropping the blank separators.

    A line that is not a row and not blank is a CONTINUATION of the row above it and
    travels with it. log.md holds two of those, written before check 21 reported a
    malformed entry, and a writer that silently dropped them would lose an event.
    """
    preamble, groups = [], []
    for raw in body:
        m = ROW.match(raw)
        if m:
            groups.append([m.group(1), [raw]])
        elif raw.strip() == "":
            continue
        elif groups:
            groups[-1][1].append(raw)
        else:
            preamble.append(raw)
    return preamble, groups


def _emit(preamble, groups):
    out = list(preamble)
    for n, (day, block) in enumerate(groups):
        if n and groups[n - 1][0] != day:
            out.append("\n")
        out.extend(block)
    out.append("\n")
    return out


def insert(lines, spec, line, day):
    """Return (new_lines, section_title).

    The target SECTION is re-emitted rather than patched at one index, which is what
    keeps the blank-line convention true: rows of the same day sit contiguous, a change
    of day takes exactly one blank line. On a section that is already well formed the
    re-emission is byte-identical except for the inserted row, so the git diff stays one
    line, which is the whole point of the conflict-friendly contract.
    """
    heading_re = spec["heading_re"]
    idx = [i for i, l in enumerate(lines) if heading_re.match(l)]

    if spec["heading"] is None:
        if not idx:
            fail("changelog.md carries no `## vN.N` era heading to write into")
        start = idx[0]
    else:
        want = spec["heading"](day)
        start = next((i for i in idx if lines[i].strip() == want), None)
        if start is None:
            above = next((i for i in idx if lines[i].strip() < want), None)
            if above is None:
                above = len(lines)
            lines[above:above] = [want + "\n", "\n"]
            start = above
            idx = [i for i, l in enumerate(lines) if heading_re.match(l)]

    end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")),
               len(lines))
    preamble, groups = _groups(lines[start + 1:end])

    row = line if line.endswith("\n") else line + "\n"
    at = next((n for n, g in enumerate(groups) if g[0] <= day), len(groups))
    if at < len(groups) and groups[at][0] == day:
        groups[at][1].insert(0, row)
    else:
        groups.insert(at, [day, [row]])

    lines[start + 1:end] = ["\n"] + _emit(preamble, groups)

    # The current era's declared range has to follow the rows it holds, or it goes stale
    # while the section keeps receiving newer rows. The appender extends it, so nobody
    # has to remember.
    if spec["heading"] is None:
        m = ERA_RANGE.search(lines[start])
        if m and day > m.group(2):
            lines[start] = lines[start].replace(f"to {m.group(2)}", f"to {day}")

    return lines, lines[start].strip()


def normalize(kind, text):
    """Re-file every row under the heading its DATE names, then sort inside it.

    The repair half of check 25. It is the same `_groups` and `_emit` the append path
    uses, run over the whole file instead of one section, so the fixer and the writer
    cannot disagree about what well formed means.

    It never invents a date and never invents a tag. A line that carries no date is a
    CONTINUATION of the row above it and travels with that row, which keeps an undated
    entry exactly where its author left it.
    """
    spec = SPECS[kind]
    heading_re = spec["heading_re"]
    lines = text.splitlines(keepends=True)
    first = next((i for i, l in enumerate(lines) if heading_re.match(l)), None)
    if first is None:
        fail(f"{spec['path'].name} carries no section heading")

    head = lines[:first]
    headings, buckets, order = [], {}, []
    current = None
    for l in lines[first:]:
        if heading_re.match(l):
            current = l.rstrip("\n")
            if current not in buckets:
                buckets[current] = []
                order.append(current)
            continue
        if current is not None:
            buckets[current].append(l)

    groups, blurbs = [], {}
    for title in order:
        # A section's own prose, the era blurb in changelog.md, belongs to THAT section
        # and never travels to the top of the file with the rows.
        blurbs[title], gs = _groups(buckets[title])
        groups.extend((title, g) for g in gs)

    if kind == "log":
        def home(title, group):
            return f"## {group[0][:7]}"
    else:
        ranges = []
        for title in order:
            m = ERA_RANGE.search(title)
            ranges.append((title, m.group(1), m.group(2)) if m else (title, None, None))
        newest = order[0]

        def home(title, group):
            day = group[0]
            for t, lo, hi in ranges:
                if lo and lo <= day <= hi:
                    return t
            return newest

    filed = {}
    for title, g in groups:
        filed.setdefault(home(title, g), []).append(g)

    titles = sorted(filed, key=lambda t: t, reverse=True) if kind == "log" else \
        [t for t in order if t in filed] + [t for t in filed if t not in order]

    out = list(head)
    for title in titles:
        original = title
        rows = sorted(filed[title], key=lambda g: g[0], reverse=True)
        if kind == "changelog" and title == order[0]:
            m = ERA_RANGE.search(title)
            if m and rows and rows[0][0] > m.group(2):
                title = title.replace(f"to {m.group(2)}", f"to {rows[0][0]}")
        out.append(title + "\n")
        out.append("\n")
        blurb = blurbs.get(original, [])
        if blurb:
            out.extend(blurb)
            out.append("\n")
        out.extend(_emit([], rows))
    return "".join(out)


def main(argv):
    if len(argv) == 3 and argv[1] == "normalize" and argv[2] in SPECS:
        path = SPECS[argv[2]]["path"]
        before = path.read_text(encoding="utf-8")
        after = normalize(argv[2], before)
        if after == before:
            print(f"{path.name}: already normalised, nothing written")
            return
        path.write_text(after, encoding="utf-8")
        print(f"{path.name}: normalised")
        return
    if len(argv) != 3 or argv[1] not in SPECS:
        fail("usage: timeline-append.py log|changelog \"<line>\"  |  "
             "timeline-append.py normalize log|changelog")
    spec = SPECS[argv[1]]
    line = argv[2].rstrip("\n")

    m = ROW.match(line)
    if not m:
        fail("a line must open with `YYYY-MM-DD | `")
    day = m.group(1)
    if day > date.today().isoformat():
        fail(f"{day} is in the future")
    if len(line) > spec["cap"]:
        fail(f"{len(line)} characters against a cap of {spec['cap']}. "
             "A line over the cap is usually TWO events: split it.")
    if "\u2014" in line or "\u2013" in line:
        fail("em-dash. Comma or period.")

    # The tag vocabulary is closed and it lives in lint.py, which owns it. Reading it from
    # there rather than restating it is constitutional 1: one home per truth. Refusing at
    # write time rather than at lint time is the same move the cap already makes: an
    # invented tag otherwise reaches the file and check 21 catches it only commits later.
    if argv[1] == "log":
        import importlib.util
        lint_path = REPO_ROOT / ".claude/skills/brain-lint/scripts/lint.py"
        try:
            sys.path.insert(0, str(lint_path.parent))
            spec_l = importlib.util.spec_from_file_location("_lint", lint_path)
            lint = importlib.util.module_from_spec(spec_l)
            spec_l.loader.exec_module(lint)
        except Exception:
            lint = None
        if lint is not None:
            tag = re.match(r"^\d{4}-\d{2}-\d{2} \| \[([^\]]+)\]", line)
            if tag:
                t = tag.group(1)
                kind = t.split("/")[0] if "/" in t else None
                if t not in lint.LOG_AREAS and kind not in lint.LOG_SUBJECT_KINDS:
                    fail(f"`{t}` is neither a declared area nor a {{kind}}/{{slug}} subject. "
                         f"Areas: {', '.join(sorted(lint.LOG_AREAS))}")

    path = spec["path"]
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    lines, title = insert(lines, spec, line, day)
    path.write_text("".join(lines), encoding="utf-8")
    print(f"{path.name}: written into `{title}`, {len(line)}/{spec['cap']} characters")


if __name__ == "__main__":
    main(sys.argv)
