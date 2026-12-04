#!/usr/bin/env python3
"""codeowners-match.py, the one reader of .github/CODEOWNERS on this machine.

The gate of security-baseline section 9 is the CODEOWNERS file: a pull request touching
a path it holds waits for the code owner. A gate whose only local reader is a human is one
the scripts cannot see: a commit touching a held path reaches `main` by push, and the
script's silence reads as the gate's consent. So the matching lives here once,
and both `git-bundle.sh` (before a push) and brain-lint check 33 (after the fact) read it.

Semantics are GitHub's, which are gitignore's with one difference: the LAST matching
line wins, and a line with no owner un-assigns the path.

    printf '%s\n' path... | python3 codeowners-match.py          prints the gated paths
    python3 codeowners-match.py --selftest                        proves the cases below

Loaded by path from lint.py because the file keeps its kebab name and `import` cannot
spell a hyphen, the same way banned-formulas.py is loaded.
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CODEOWNERS = ROOT / ".github" / "CODEOWNERS"


def parse(text):
    """(pattern, owners) per rule line, in file order. Comments and blanks dropped."""
    rules = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        rules.append((parts[0], parts[1:]))
    return rules


def _glob_to_regex(glob):
    out = ""
    i = 0
    while i < len(glob):
        c = glob[i]
        if glob.startswith("**", i):
            out += ".*"
            i += 2
            continue
        if c == "*":
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        else:
            out += re.escape(c)
        i += 1
    return out


def matches(pattern, path):
    """Does one CODEOWNERS pattern cover this repo-relative FILE path."""
    anchored = pattern.startswith("/")
    dir_only = pattern.endswith("/")
    core = pattern.strip("/")
    if not core:
        return False
    if not anchored and "/" not in core:
        # A bare name matches at any depth: the file itself, or any directory above it.
        rx = re.compile("^" + _glob_to_regex(core) + "$")
        segments = path.split("/")
        parents, leaf = segments[:-1], segments[-1]
        if any(rx.match(s) for s in parents):
            return True
        return not dir_only and bool(rx.match(leaf))
    # Anchored, or carrying a slash: matched from the repository root. A directory
    # pattern covers everything under it, and so does a pattern naming a directory
    # without the trailing slash, which is how `/07-memory/` and `/.codex/` are read.
    rx = _glob_to_regex(core)
    return re.match("^" + rx + "(/.*)?$", path) is not None


def owners_of(path, rules):
    """The owners of the last matching rule, or [] when nothing holds the path."""
    owners = []
    for pattern, who in rules:
        if matches(pattern, path):
            owners = who
    return owners


def gated(paths, rules=None):
    """The subset of `paths` that a CODEOWNERS rule with an owner holds."""
    if rules is None:
        rules = parse(CODEOWNERS.read_text(encoding="utf-8")) if CODEOWNERS.exists() else []
    return [p for p in paths if owners_of(p, rules)]


# (label, pattern set, path, expected). The rule text is the real file's shape, so a
# reading of GitHub's semantics that drifts from it fails here before it fails on a push.
RULES_TEXT = """
/CLAUDE.md                 @owner
/.claude/rules/            @owner
CLAUDE.md                  @owner
_TEMPLATE/                 @owner
/01-foundations/           @owner
/02-wiki/*/01-context/     @owner
/08-inbox/                 @owner
/07-memory/                @owner
/10-data/objectives.md     @owner
/.github/                  @owner
/12-workspace/
"""
CASES = [
    ("root CLAUDE.md", "CLAUDE.md", True),
    ("a nested door", "10-data/CLAUDE.md", True),
    ("a rule file", ".claude/rules/security-baseline.md", True),
    ("a foundations page", "01-foundations/03-offer/packaging.md", True),
    ("a foundations deletion path", "01-foundations/03-offer/archive/legacy/README.md", True),
    ("a wiki context page, one department deep", "02-wiki/03-gtm/01-context/alternatives.md", True),
    ("a wiki docs page is free", "02-wiki/03-gtm/02-docs/links.md", False),
    ("a template file", "05-projects/_TEMPLATE/latest.md", True),
    ("a decision", "07-memory/decisions/2026-09/2026-09-23-uvp.md", True),
    ("a live proposal", "08-inbox/policy/2026-09-24-x.md", True),
    ("an archived proposal is still held", "08-inbox/archive/policy/2026-09-22-x.md", True),
    ("objectives by exact path", "10-data/objectives.md", True),
    ("a kpi file beside it is free", "10-data/kpis/pipeline.md", False),
    ("a workflow", ".github/workflows/pr-sync-merge.yml", True),
    ("a customer page is free", "04-customers/acme/latest.md", False),
    ("the root log is free", "log.md", False),
    ("a skill is free under this rule set", ".claude/skills/query/SKILL.md", False),
    ("a README is not a CLAUDE.md", "01-foundations/03-offer/README.md", True),
    ("a project README is free", "05-projects/workshops/README.md", False),
    ("a later line with no owner un-assigns", "12-workspace/USER.md", False),
    ("CLAUDE.md as a directory name does not exist, but the bare name matches a parent", "x/CLAUDE.md/y.md", True),
]


def selftest():
    rules = parse(RULES_TEXT)
    failures = 0
    for label, path, expected in CASES:
        got = bool(owners_of(path, rules))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "held" if expected else "free"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:5}  {label}"
              + ("" if ok else f"   ({path}: expected {expected}, got {got})"))
    print(f"codeowners-match selftest: {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    paths = [line.strip() for line in sys.stdin if line.strip()]
    for p in gated(paths):
        print(p)
