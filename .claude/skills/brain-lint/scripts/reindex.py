#!/usr/bin/env python3
"""Regenerate the catalog section of index.md from the frontmatter on disk.

The catalog is a mirror: one line per document, and each line IS that document's
own `description`. A mirror maintained by hand drifts, and its lines stop agreeing
with their source within days. So it is generated, never written: the source of
truth stays in the frontmatter, and index.md is a view.

Everything ABOVE the catalog marker in index.md is hand written and preserved:
the mother map is reasoning, and reasoning is not derivable.

    python3 reindex.py            rewrite index.md
    python3 reindex.py --check    exit 1 if the file on disk differs
"""

import datetime
import pathlib
import re
import sys

MARKER = "## The catalog"
TODAY = datetime.date.today().isoformat()

# Numbered folders render as a bullet list. Everything else has its own section.
# Every top folder is listed, because a folder missing here has no catalog section at
# all and nobody sees it while the folder sits last in the tree.
TREE = [
    "01-foundations", "02-wiki", "03-entities", "04-customers", "05-projects",
    "06-learning", "07-memory", "08-inbox", "09-sources", "10-data", "11-code",
    "12-workspace",
]
# The same set lint.py walks past, and it has to BE the same set: the two walkers
# disagreeing is how index.md gains one catalog line per document inside
# `.claude/worktrees/`, which is git-ignored machine-local scratch sitting at whatever
# commit a parallel session left it on, so the noise lands in the one document agents
# read first instead of in a report somebody skims.
SKIP_DIRS = {".git", ".scratch", "node_modules", "__pycache__", ".venv", "worktrees"}
# Fixtures and read-only evidence are not authored pages, same exclusion as lint.py.
# The two machine-local folders under `.claude/` are PREFIXES and not parts, and that is
# not a style choice: a part match on `telemetry` would also eat `10-data/kpis/telemetry/`,
# which is tracked and catalogued, and `.claude/telemetry` as a part matches nothing at
# all. `.obsidian` is there for the machine whose editor config folder is overridden to
# `.claude/obsidian/`.
SKIP_PREFIXES = ("09-sources/raw/", ".claude/telemetry/", ".claude/obsidian/", ".obsidian/")
SKIP_PARTS = ("evals",)
# Imported pre-pivot material is read evidence, not an authored page, so it does not
# take a catalog row: hundreds of imported files would bury the file agents read first.
# Its folder README is NOT skipped, so the catalog gains one honest line per archive
# saying which era sits there. Same predicate as lint.py is_imported_archive(): an
# archive under one of these roots, a memory archive excepted because it holds our own
# live prose. SKIP_PARTS cannot express either condition.
ARCHIVE_ROOTS = ("01-foundations", "02-wiki", "05-projects", "09-sources", "11-code",
                 ".claude", "12-workspace")
ARCHIVE_SEG = re.compile(r"^(\d\d-)?archive$")
MEMORY_SEG = re.compile(r"^(\d\d-)?memory$")


def is_imported_archive(parts) -> bool:
    return (any(ARCHIVE_SEG.match(p) for p in parts)
            and parts[0] in ARCHIVE_ROOTS
            and not any(MEMORY_SEG.match(p) for p in parts))

# A folder whose files ACCUMULATE carries an index file of its own, and the root one
# carries ONE line pointing at it instead of N lines per document. Rule and reasoning
# in naming-and-paths.md section 3: the test is the file KIND, a date in the filename,
# never a document count nobody notices being crossed. A root index where one folder's
# episodes are a third of the lines is not a map.
#
# `09-sources/raw/` is on the rule's list and is NOT here: SKIP_PREFIXES already keeps
# it out of every catalog because it is read-only evidence, so an index of it would be
# the only place it is catalogued at all. Named so the absence reads as a decision.
ACCUMULATING = (
    "09-sources/call-summaries",
    "09-sources/research",
    "07-memory/decisions",
    "06-learning",
    "08-inbox/archive",
    # Subjects rather than episodes, the second half of the rule. No file here carries
    # a date, because section 4 forbids one on anything edited; what accumulates is the
    # NUMBER of subjects, and the signal is that the folder's members are directories,
    # one per named thing. ONE index for the family, covering org/ and people/ both,
    # which is the shape 06-learning already runs.
    "03-entities",
    # The operator's desk, git-ignored in full and different on every machine. Its files
    # never take a row in the tracked root catalog: a reindex on a second machine
    # replaces one operator's desk lines with another's, and every hand-over rewrites
    # the file agents read first. The desk keeps its own index, written beside it and
    # ignored with it, and the root carries one fixed line, see render().
    "12-workspace",
)
ACCUMULATING_GLOBS = (
    "12-workspace/04-memory/sessions",
    "05-projects/*/tasks",
    # Published posts: an import of them takes one line of the root index each. Same
    # predicate as everything above: the filenames carry a date, so the folder
    # accumulates by definition.
    "12-workspace/01-workstreams/content/02-artifacts/posts",
)


def empty_desk(root: pathlib.Path, folder: str) -> bool:
    """A desk that holds only its door gets no index: a clone ships the door alone and
    the desk is built at onboarding, so an index there would be its only other file."""
    if folder != "12-workspace":
        return False
    door = {"CLAUDE.md", "index.md"}
    return not any(p.is_file() and p.name != ".DS_Store" and p.relative_to(root / folder).as_posix() not in door
                   for p in (root / folder).rglob("*"))


def accumulating_dirs(root: pathlib.Path) -> list:
    """The folders that own an index, resolved once, in a stable order."""
    found = [d for d in ACCUMULATING if (root / d).is_dir() and not empty_desk(root, d)]
    for pattern in ACCUMULATING_GLOBS:
        found += sorted(
            p.relative_to(root).as_posix() for p in root.glob(pattern) if p.is_dir())
    return found


def owning_folder(rel: str, dirs: list) -> str:
    """The accumulating folder this file belongs to, or an empty string.

    The DEEPEST one wins: the desk owns its whole tree and the session journals inside
    it own theirs, so a journal is listed once, in the journals index, and the desk
    index carries one line for that index instead of one per day.
    """
    best = ""
    for d in dirs:
        if rel.startswith(d + "/") and rel != d + "/index.md" and len(d) > len(best):
            best = d
    return best


def repo_root() -> pathlib.Path:
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "index.md").exists() and (parent / "CLAUDE.md").exists():
            return parent
    raise SystemExit("reindex: could not locate the repo root")


def frontmatter(path: pathlib.Path) -> dict:
    """Return the top-level scalar keys of the frontmatter block, or {}."""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    out = {}
    for line in parts[1].splitlines():
        m = re.match(r"^([a-zA-Z_][a-zA-Z0-9_-]*):\s*(.*)$", line)
        if not m:
            continue
        value = m.group(2).strip()
        # Strip a trailing inline comment, then the quotes.
        value = re.sub(r"\s+#.*$", "", value).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        out[m.group(1)] = value
    return out


def collect(root: pathlib.Path) -> list:
    """Every authored markdown file, as (relative path, frontmatter)."""
    found = []
    for path in sorted(root.rglob("*.md"), key=lambda p: p.as_posix()):
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if rel.startswith(SKIP_PREFIXES):
            continue
        if any(part in SKIP_PARTS for part in path.relative_to(root).parts):
            continue
        parts = path.relative_to(root).parts
        if is_imported_archive(parts) and path.name != "README.md":
            continue
        found.append((rel, frontmatter(path)))
    return found


# The root README.md is the front page GitHub renders for a visitor, so it carries no
# frontmatter, which GitHub would show as a table above it. Its catalog line is fixed here.
FRONT_PAGE = {"README.md": "What this repository is and where to start"}


def write_lf(path: pathlib.Path, text: str) -> None:
    """Write with LF line endings on every OS. On Windows write_text turns each newline into CRLF and the
    whole catalog shows as changed; write_text(newline=) needs Python 3.10, and a Mac may run 3.9."""
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def describe(fm: dict, rel: str) -> str:
    desc = fm.get("description", "").strip() or FRONT_PAGE.get(rel, "")
    if not desc:
        return "[NO DESCRIPTION]"
    # A skill `description` runs to 1536 chars because it carries the trigger
    # prose. The catalog shows the opening clause only; the full text lives in
    # the skill and is what the harness reads at discovery.
    if rel.endswith("SKILL.md"):
        desc = re.split(r"(?<=[.!?])\s", desc)[0].rstrip(".")
        desc = re.split(r"[:;,] ", desc)[0]
        if len(desc) > 90:
            desc = desc[:87].rsplit(" ", 1)[0] + "..."
    return desc


def render(files: list, acc_dirs: list = ()) -> str:
    by_top = {}
    for rel, fm in files:
        if owning_folder(rel, list(acc_dirs)):
            continue
        top = rel.split("/")[0] if "/" in rel else "_root"
        by_top.setdefault(top, []).append((rel, fm))

    out = [MARKER, ""]
    out.append("<!-- GENERATED by .claude/skills/brain-lint/scripts/reindex.py.")
    out.append("     Do not edit by hand: every line is a document's own `description`,")
    out.append("     and `brain-lint` fails when this block differs from the frontmatter. -->")
    out.append("")

    root_files = by_top.get("_root", [])
    if root_files:
        out.append("### Root")
        for rel, fm in root_files:
            out.append(f"- [[{rel}]] , {describe(fm, rel)}")
        out.append("")

    for top in TREE:
        out.append(f"### {top}")
        if top == "12-workspace":
            # The desk is git-ignored, so its catalog is a file only its owner's machine
            # holds. A wiki-link to it would be dead on every other clone, knowledge-format
            # section 5, so the root carries this one line in backticks and the desk
            # index is written beside the desk, never here.
            out.append("- `12-workspace/index.md` , the operator's desk, git-ignored: its "
                       "catalog exists on the machine that owns it and nowhere else")
            out.append("")
            continue
        entries = by_top.get(top, [])
        if not entries:
            out.append("_(empty)_")
        else:
            for rel, fm in entries:
                out.append(f"- [[{rel}]] , {describe(fm, rel)}")
        out.append("")

    claude = by_top.get(".claude", [])
    if claude:
        rules = [(r, f) for r, f in claude if r.startswith(".claude/rules/")]
        skills = [(r, f) for r, f in claude if r.endswith("/SKILL.md")]
        other = [
            (r, f) for r, f in claude
            if not r.startswith(".claude/rules/")
            and not r.endswith("/SKILL.md")
            and not r.endswith("/memory.md")
        ]

        out.append("### Rules")
        out.append("")
        out.append("| Rule | Governs | Scope |")
        out.append("|---|---|---|")
        for rel, fm in rules:
            scope = fm.get("paths", "").strip()
            scope = "always on" if not scope else scope
            name = pathlib.Path(rel).stem
            out.append(f"| [[{rel}\\|{name}]] | {describe(fm, rel)} | {scope} |")
        out.append("")

        out.append("### Skills")
        out.append("")
        out.append("| Skill | Does | Status |")
        out.append("|---|---|---|")
        for rel, fm in skills:
            name = fm.get("name") or pathlib.Path(rel).parent.name
            out.append(f"| [[{rel}\\|{name}]] | {describe(fm, rel)} | {fm.get('status', '?')} |")
        out.append("")

        if other:
            out.append("### System, other")
            for rel, fm in other:
                out.append(f"- [[{rel}]] , {describe(fm, rel)}")
            out.append("")

    return "\n".join(out).rstrip() + "\n"


FOLDER_DESC = {
    "09-sources/call-summaries": "Call summaries, one file per conversation",
    "09-sources/research": "Research notes, one file per investigation",
    "07-memory/decisions": "Company decisions, one file each",
    "06-learning": "Field staging, episodes that decay and promote",
    "08-inbox/archive": "Processed proposals, the record of what was decided",
    "03-entities": "Orgs and people, one folder or file per subject",
    "12-workspace": "The operator's desk, catalogued on its own machine",
}


def folder_index(root: pathlib.Path, folder: str, files: list, dirs: list) -> str:
    """The catalog of ONE accumulating folder, as its own index.md."""
    owned = sorted(r for r, _ in files if owning_folder(r, dirs) == folder)
    fmap = dict(files)
    desc = FOLDER_DESC.get(folder)
    if desc is None and folder.endswith("/tasks"):
        # A project work-package folder. The project slug is the only variable.
        desc = f"Work packages, {folder.split('/')[1]}, grouped by ISO week"
    if desc is None and folder.endswith("/content/02-artifacts/posts"):
        # Published posts on an operator's desk. The operator slug is the variable.
        desc = f"Published posts, {folder.split('/')[1]}, one file per post"
    if desc is None:
        # A desk session journal folder. The operator slug is the only variable.
        slug = folder.split("/")[1]
        desc = f"Session journals, {slug}, one file per day"
    out = [
        "---",
        "status: emergent",
        "scope: company" if not folder.startswith("12-workspace") else "scope: personal",
        f'description: "{desc}"',
        f"last-reviewed: {TODAY}",
        "tags: [index]",
        "related: []",
        "---",
        "",
        f"# Index, `{folder}`",
        "",
        "This folder ACCUMULATES, so it carries its own catalog and the root "
        "[[index.md]] carries one line pointing here instead of one line per file. "
        "The rule and the reason are in [[.claude/rules/naming-and-paths.md]] section 3.",
        "",
        MARKER,
        "",
        "<!-- GENERATED by .claude/skills/brain-lint/scripts/reindex.py.",
        "     Do not edit by hand: every line is a document's own `description`,",
        "     and `brain-lint` fails when this block differs from the frontmatter. -->",
        "",
    ]
    for rel in owned:
        out.append(f"- [[{rel}]] , {describe(fmap[rel], rel)}")
    return "\n".join(out).rstrip() + "\n"


# A nested door of a knowledge macro-folder carries its content list, one line per doc,
# and that line IS the doc's own `description`. naming-and-paths.md section 3 says a hook
# keeps it drift-free, and a list authored by hand with nothing verifying it reads "Empty
# at scaffold" against live pages and names a folder for days after it was renamed.
# Fixing it by hand lets it rot again the next day, which is why it is generated.
#
# **A door opts IN by carrying the marker**, and there is no list of doors here on
# purpose: a hardcoded list is a second surface to keep true, which is the defect this
# generator exists to remove. Everything BELOW the marker is generated, so the marker
# is the last heading of the file, exactly as `## The catalog` is in index.md.
DOOR_MARKER = "## Contents"


def door_files(root: pathlib.Path) -> list:
    """Every nested door that opted into a generated content list."""
    found = []
    for path in sorted(root.rglob("CLAUDE.md"), key=lambda p: p.as_posix()):
        rel = path.relative_to(root).as_posix()
        if rel == "CLAUDE.md":            # the constitution, not a door
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if DOOR_MARKER in text:
            found.append(rel)
    return found


def door_contents(door_rel: str, files: list) -> str:
    """The generated block below the marker in ONE nested door.

    Grouped by the door's own first level, which is the family a reader of that
    folder navigates by, and never flat: a foundations door lists dozens of pages and
    a flat list of dozens is a list nobody reads to the end.
    """
    folder = door_rel.rsplit("/", 1)[0]
    prefix = folder + "/"
    groups = {}
    for rel, fm in files:
        if not rel.startswith(prefix) or rel == door_rel:
            continue
        # An imported archive keeps its README in the ROOT catalog, one honest line per
        # era, and takes no row HERE: check 14 `legacy-inbound` refuses a live page that
        # links into one, and a door is the most live page in its folder. The list this
        # generator replaced never carried those rows either.
        if is_imported_archive(pathlib.Path(rel).parts):
            continue
        rest = rel[len(prefix):]
        family = rest.split("/")[0] + "/" if "/" in rest else ""
        groups.setdefault(family, []).append((rel, fm))

    out = [DOOR_MARKER, ""]
    out.append("<!-- GENERATED by .claude/skills/brain-lint/scripts/reindex.py.")
    out.append("     Do not edit by hand: every line is a document's own `description`,")
    out.append("     and `brain-lint` fails when this block differs from the frontmatter. -->")
    out.append("")
    for family in sorted(groups):
        if family:
            out.append(f"**`{family}`**")
            out.append("")
        for rel, fm in sorted(groups[family]):
            out.append(f"- [[{rel}]] , {describe(fm, rel)}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def same_but_for_the_stamp(have, body):
    """True when two index bodies differ only in their `last-reviewed:` line.

    The generator stamps today's date on every index it renders, so without this
    a run on any later day rewrites every accumulating index and the CATALOG check
    calls each one stale. Nothing was reviewed: only the clock moved. Worse, in a
    repository built from a template that churn lands on a file no human writes,
    so every template merge opens a conflict on all seven of them. Measured
    2026-09-21 on a clone of this template.

    `last-reviewed` still moves the moment the catalog itself changes, because
    then the body differs on a second line and this returns False.
    """
    strip = lambda text: [l for l in text.splitlines() if not l.startswith("last-reviewed:")]
    return bool(have) and strip(have) == strip(body)


def main() -> int:
    check = "--check" in sys.argv
    root = repo_root()
    index = root / "index.md"
    current = index.read_text(encoding="utf-8")

    if MARKER not in current:
        print(f"reindex: index.md has no '{MARKER}' section", file=sys.stderr)
        return 2

    acc = accumulating_dirs(root)
    files = collect(root)
    head = current.split(MARKER)[0]

    # The folder indexes are written FIRST, and the root catalog is rendered after
    # them. The root carries one line per accumulating folder and that line IS the
    # folder index's own `description`, so rendering the root against a stale folder
    # index needs a second run to converge. A folder index born carrying the wrong
    # description leaves the root with the wrong line until reindex runs again, which
    # would make a scheduled reindex report a finding it had just created.
    stale, written = [], []
    for folder in acc:
        target = root / folder / "index.md"
        body = folder_index(root, folder, files, acc)
        have = target.read_text(encoding="utf-8") if target.exists() else ""
        if have == body or same_but_for_the_stamp(have, body):
            continue
        if check:
            stale.append(folder)
        else:
            write_lf(target, body)
            written.append(folder)

    doors_written = []
    for door_rel in door_files(root):
        target = root / door_rel
        current_door = target.read_text(encoding="utf-8")
        body = current_door.split(DOOR_MARKER)[0] + door_contents(door_rel, files)
        if body == current_door:
            continue
        if check:
            stale.append(door_rel)
        else:
            write_lf(target, body)
            doors_written.append(door_rel)

    if written or doors_written:
        # The folder indexes and doors just written are authored pages too.
        files = collect(root)
    wanted = head + render(files, acc)

    if check:
        if wanted == current and not stale:
            print("catalog: clean")
            return 0
        if wanted != current:
            print("catalog: index.md differs from the frontmatter on disk.")
        for folder in stale:
            where = folder if folder.endswith("CLAUDE.md") else f"{folder}/index.md"
            print(f"catalog: {where} differs from the frontmatter on disk.")
        print("         run: python3 .claude/skills/brain-lint/scripts/reindex.py")
        return 1

    if wanted != current:
        write_lf(index, wanted)
        print(f"catalog: index.md regenerated from {len(files)} documents")
    else:
        print("catalog: already current, nothing written")
    for folder in written:
        print(f"catalog: {folder}/index.md regenerated")
    for door_rel in doors_written:
        print(f"catalog: {door_rel} content list regenerated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
