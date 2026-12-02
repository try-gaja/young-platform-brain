#!/usr/bin/env python3
"""Stop 4 of competitor-watch, the deterministic half: does an evidence file carry what
a page needs before a page is written from it?

    python3 check-evidence.py <evidence file> [<evidence file> ...]

Exit 0 when every file passes, 1 otherwise. One line per finding, file:line where a
line is known. The judgment half of stop 4, whether a claim is verbatim or a number is
real, stays with the orchestrator: this script only refuses the shapes a page cannot be
written from.

The invisible characters and the dashes are built from code points on purpose: a
literal one in this source would be refused by the write hook that guards the repo.
"""
import re
import sys
import pathlib

SECTIONS = [
    "Identity and summary",
    "Positioning and anchor",
    "Buyer",
    "Key differentiators",
    "Messaging and taglines",
    "Business model and pricing",
    "Traction and proof",
    "What changed since the previous snapshot",
    "Contradictions and gaps",
]
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
ROW = re.compile(r"^\|(?!\s*-)(?!\s*Claim\b).+\|\s*$")
DASHES = "".join(chr(c) for c in (0x2014, 0x2013))
EM_DASH = re.compile("[" + DASHES + "]")
INVISIBLE = "".join(chr(c) for c in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF))
INVISIBLE += chr(0x202A) + "-" + chr(0x202E) + chr(0x2066) + "-" + chr(0x2069)
ZERO_WIDTH = re.compile("[" + INVISIBLE + "]")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def check(path: pathlib.Path) -> list:
    out = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        return [f"{path}: unreadable, {e}"]
    m = FRONT.match(text)
    if not m:
        out.append(f"{path}:1 no frontmatter block")
    else:
        fm = m.group(1)
        for key in ("status:", "scope:", "description:", "last-reviewed:", "tags:", "related:"):
            if key not in fm:
                out.append(f"{path}:1 frontmatter lacks `{key}`")
        if "competitor" not in fm or "research" not in fm:
            out.append(f"{path}:1 tags must carry research, sources and competitor")
    lines = text.splitlines()
    if EM_DASH.search(text):
        n = next(i + 1 for i, l in enumerate(lines) if EM_DASH.search(l))
        out.append(f"{path}:{n} em-dash, comma or period instead")
    if ZERO_WIDTH.search(text):
        n = next(i + 1 for i, l in enumerate(lines) if ZERO_WIDTH.search(l))
        out.append(f"{path}:{n} zero-width or directional character, strip it")
    if "**Question stated before fetching.**" not in text:
        out.append(f"{path}: the opening line `Question stated before fetching` is missing")
    if "**Check inside first.**" not in text:
        out.append(f"{path}: the opening line `Check inside first` is missing")
    heads = [(i, l) for i, l in enumerate(lines) if l.startswith("## ")]
    for name in SECTIONS:
        idx = [i for i, (_, l) in enumerate(heads) if name.lower() in l.lower()]
        if not idx:
            out.append(f"{path}: section `{name}` is missing")
            continue
        start = heads[idx[0]][0]
        end = heads[idx[0] + 1][0] if idx[0] + 1 < len(heads) else len(lines)
        body = lines[start + 1:end]
        rows = [l for l in body if ROW.match(l)]
        if not rows:
            out.append(f"{path}:{start + 1} section `{name}` has no table row, declare the gap as a row")
        for j, l in enumerate(body):
            nxt = body[j + 1] if j + 1 < len(body) else ""
            if nxt.lstrip().startswith("|--") or nxt.lstrip().startswith("| --"):
                continue  # a header row, whatever its column names
            if ROW.match(l) and l.count("|") >= 4 and not DATE.search(l):
                out.append(f"{path}:{start + 2 + j} a claim row without a fetch date")
                break
    if not re.search(r"^## .*Egress record", text, re.M):
        out.append(f"{path}: the `Egress record` section is missing")
    else:
        tail = text.split("Egress record", 1)[1]
        if "http" not in tail:
            out.append(f"{path}: the Egress record names no URL")
    return out


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    total = 0
    for arg in sys.argv[1:]:
        findings = check(pathlib.Path(arg))
        total += len(findings)
        for f in findings:
            print(f)
        if not findings:
            print(f"{arg}: clean")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
