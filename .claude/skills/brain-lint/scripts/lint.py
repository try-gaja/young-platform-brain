#!/usr/bin/env python3
"""brain-lint, the deterministic half.

The checks that need zero judgment: frontmatter shape, description cap, internal
link targets, skill folder completeness, em-dash, taxonomy tags, retired fields,
hard-wrapped prose,
reference syntax, catalog drift. Everything needing reading comprehension
(contradictions, staleness, drift) stays in SKILL.md. The roster is the list in
main(), never a count in this docstring: the count said five while nine ran.

    python3 .claude/skills/brain-lint/scripts/lint.py
    python3 .claude/skills/brain-lint/scripts/lint.py --path 02-wiki

Exit 0 = clean, 1 = findings, 2 = bad scope. Standard library only.
"""

import argparse
import hashlib
import importlib.util as _ilu
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

from fileref import AMBIGUOUS, RESOLVED, Repo, backtick_spans

REPO_ROOT = Path(__file__).resolve().parents[4]

# knowledge-format.md §3
KNOWLEDGE_KEYS = ("status", "scope", "description", "last-reviewed", "tags", "related")
DESCRIPTION_CAP = 60

# skill-format.md §3. A SKILL.md is a different shape, and its description is
# capped together with when_to_use, not at 60 chars.
SKILL_KEYS = ("name", "description", "when_to_use", "goal", "outcome",
              "inputs", "tier", "validation", "status", "mcps_used")
SKILL_DESCRIPTION_CAP = 1536

# skill-format.md §3. The four prose values of a skill are double-quoted. A bare value
# holding `: ` and a value opening on a quoted phrase are both invalid YAML, and this
# file reads frontmatter by regex rather than by a YAML parser, so neither was ever
# reported: two skills carried one each until 2026-09-13 with every check clean.
SKILL_PROSE_KEYS = ("description", "when_to_use", "goal", "outcome")
DOUBLE_QUOTED = re.compile(r'^"(?:[^"\\]|\\.)*"$')

# skill-format.md section 3. `internal` is the default and need not be written;
# the other three each carry a consequence the skill owes at handoff.
AUDIENCE_VALUES = ("internal", "customer-facing", "prospect", "investor")
# A DELIVERABLE is decided by the declared `outcome` path, and that is the whole
# trigger. skill-format.md was narrowed to match on 2026-08-29: an `mcps_used`
# entry is not a trigger, because an MCP name cannot tell a team channel from a
# client canvas and `slack-update` would be flagged for an internal audience.
DELIVERABLE_PATHS = ("04-customers/", "content/02-artifacts/")

# Retired frontmatter fields, scoped PER SHAPE. A single repo-wide list would be
# wrong in both directions: `scope` is mandatory on a knowledge page and retired on
# a skill, and `trigger` is retired on a skill while a `card.yaml` in `11-code/`
# uses it legitimately. skill-format.md §3 RETIRED, knowledge-format.md §3 `domain`.
RETIRED_SKILL_KEYS = ("trigger", "kind", "owned_by_agent", "review_gate",
                      "domain", "primitive", "ontology_type", "layer", "scope")
RETIRED_KNOWLEDGE_KEYS = ("domain", "layer")
RETIRED_REPLACEMENT = {
    "layer": "scope",
    "scope": "tier",
    "domain": "the name prefix on a skill, the path on a page",
    "trigger": "description and when_to_use",
    "kind": "a SOP in .claude/sops/",
    "owned_by_agent": "tier",
    "review_gate": "tier",
    "primitive": "nothing, it was descriptive",
    "ontology_type": "nothing, it was descriptive",
}

# `.scratch` holds wayfinder ticket trackers: disposable by design, one file per open
# question, deleted or archived when the effort closes. It produced 16 permanent
# `no YAML frontmatter` findings on 2026-08-29 that nobody was ever going to act on,
# which is the shape of a rule kept as ceremony. A tracker earns frontmatter when it is
# archived into `09-sources/research/legacy/`, and at that point it is no longer here.
SKIPPED_DIRS = {".git", ".scratch", "node_modules", "__pycache__", ".venv", "worktrees"}
# Machine-local folders that sit UNDER `.claude/` and therefore cannot be excluded by a
# path part: a part match on `telemetry` would also eat `10-data/kpis/telemetry/`, which
# is tracked. `.obsidian/` keeps its root form for a machine whose editor override is not
# set, where the editor recreates the folder at the root.
SKIPPED_PREFIXES = (".claude/telemetry/", ".claude/obsidian/", ".obsidian/")
EM_DASH_EXEMPT = ".claude/rules/banned-formulas.md"  # lists the character as banned
# A constitutional proposal carries the COMPLETE text of its target inside an APPLY
# block, so a proposal touching banned-formulas.md reproduces R13 verbatim, character
# included. Exempting the marker is narrower than exempting 08-inbox/: only a file that
# literally carries that rule as payload is excused, never every proposal.
EM_DASH_EXEMPT_MARKER = "<!-- APPLY: .claude/rules/banned-formulas.md -->"
EM_DASHES = {"—": "em-dash", "–": "en-dash"}  # banned-formulas R13 bans both

FRONTMATTER_KEY = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)")
# The backslash is in the negated class because a pipe inside a markdown table
# has to be escaped, so display text there is written [[path\|name]]. Without it
# the captured target keeps a trailing backslash and no file ever matches.
WIKI_LINK = re.compile(r"\[\[([^\]|#\\]+)")
INLINE_CODE = re.compile(r"`[^`]*`")
FENCE = re.compile(r"^\s*(```|~~~)")
EXTERNAL = re.compile(r"^(https?:|mailto:|tel:|ftp:|#)")
# Slack Canvas's own embed dialect (![](slack_date:...), ![](@U...), ![](ssr:org/record)):
# not a file path even inside a verbatim mirror, so it never resolves like one. Scoped to
# `mirrors:` docs only, the same way EXTERNAL is not: a bare `@` outside a mirror is not
# this repo's convention for anything and should still be caught as a real dead link.
SLACK_EMBED = re.compile(r"^(slack_date:|ssr:|@[A-Za-z0-9]+$)")


class Doc:
    """One markdown file, read once and reused by every check."""
    def __init__(self, path):
        self.path = path
        self.rel = path.relative_to(REPO_ROOT).as_posix()
        self.text = path.read_text(encoding="utf-8", errors="replace")
        self.frontmatter, self.frontmatter_line = split_frontmatter(self.text)
        self.keys = frontmatter_keys(self.frontmatter) if self.frontmatter else {}
        self.is_skill = path.name == "SKILL.md"


def split_frontmatter(text):
    """Return (frontmatter lines, file line number of the first one), or (None, 0)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 0
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() in ("---", "..."):
            return lines[1:index], 2
    return None, 0


def frontmatter_keys(lines):
    """Top-level keys only, mapped to their raw value text."""
    keys = {}
    for offset, line in enumerate(lines):
        if not line or line[0] in " \t#-":
            continue
        match = FRONTMATTER_KEY.match(line)
        if match:
            keys[match.group(1)] = (line[match.end():].strip(), offset)
    return keys


def is_verbatim_mirror(doc):
    """True when the file is a photocopy of something that lives somewhere else.

    A mirrored document carries `mirrors:` with a hash of its BODY, and that hash is
    what proves the copy still matches the original. Editing the body to satisfy a
    style rule makes the mirror stop mirroring AND invalidates the hash, so a check
    that fires here can only be obeyed by breaking the two things the file exists for.

    The predicate used to be a folder match on `/artifacts/slack-updates/`, which
    happened to be where the first mirrors landed. That is a check reading a SURFACE
    instead of resolving the thing it protects, the defect shape this repo recorded
    three times on 2026-08-14, and it went wrong the moment a mirrored canvas landed
    in a different folder on 2026-08-23. `mirrors:` IS the file declaring what it is.
    """
    return doc.frontmatter is not None and "mirrors" in doc.keys


def parse_description(raw):
    """Return (value, quoted). YAML comments after an unquoted value are dropped."""
    raw = raw.strip()
    if raw[:1] in ('"', "'"):
        quote = raw[0]
        end = raw.find(quote, 1)
        return (raw[1:end] if end != -1 else raw[1:]), True
    return re.split(r"\s+#", raw, maxsplit=1)[0].strip(), False


# The roots where an `archive/` may hold IMPORTED pre-pivot material rather than our
# own authored prose. `legacy/` was that folder until 2026-08-29, when the operator ruled the
# two states are one: material waiting for a successor and material superseded by one
# both sit in the archive of the folder that owns the subject, which is the shape
# 07-memory/archive/ and 08-inbox/archive/ already ran.
ARCHIVE_ROOTS = ("01-foundations", "02-wiki", "05-projects", "09-sources", "11-code",
                 ".claude", "12-workspace")
# `archive/` bare, or numbered where its siblings are numbered. The number expresses
# LAST and never a slot, so it is the one folder append-only does not bind.
ARCHIVE_SEG = re.compile(r"^(\d\d-)?archive$")
MEMORY_SEG = re.compile(r"^(\d\d-)?memory$")
# An inbox archive is the same species as a memory one: our own live prose, written
# into continuously. Added 2026-09-11, when 12-workspace/05-inbox/archive/ was born
# as the drain for spent seeds and three live pages linking it fired check 14.
INBOX_SEG = re.compile(r"^(\d\d-)?inbox$")


def is_imported_archive(parts):
    """An archive holding material frozen at import, never our own live prose.

    A memory archive is the exception and stays linted: 07-memory/archive/ and a desk's
    own 04-memory/archive/ hold prose we wrote and still edit, so a page rule reaches
    them exactly as it reaches the file they were compacted out of.

    An INBOX archive is the same species and was added 2026-09-11. 08-inbox/archive/ holds
    decided proposals and 12-workspace/05-inbox/archive/ holds spent seeds: both are ours,
    both are written into continuously, and both are DESTINATIONS a live door file has to
    point at. Without this clause a README naming its own archive fired check 14, which is
    a finding on the one link the folder cannot do without.
    """
    return (any(ARCHIVE_SEG.match(p) for p in parts)
            and parts[0] in ARCHIVE_ROOTS
            and not any(MEMORY_SEG.match(p) or INBOX_SEG.match(p) for p in parts))


# A name that opens with a date. naming-and-paths.md section 4 puts a date on what
# ACCUMULATES and never on what gets EDITED, so inside a raw folder the date is what
# separates the material from our own bookkeeping about it.
DATED_NAME = re.compile(r"^\d{4}-\d{2}(-\d{2})?-")


def is_raw_material(parts):
    """A raw folder holds two species, and only one of them arrived that way.

    The MATERIAL carries a date in its name and is exempt: it is the source, and a
    page rule that edits it to fit our conventions is the one thing it must never do.
    The folder's own BOOKKEEPING does not carry a date, because it is edited rather
    than accumulated: `processing-log.md` records where each file's content went, and
    a `README.md` there is a door file. Both are our prose, written here and read as
    contracts, and exempting them was exempting the wrong half.

    Narrowed 2026-08-29, authority the operator, after two wiki-links into legacy/ sat in
    processing-log.md where no page rule could see them and would have broken silently
    on archive day. Measured the same day: 7 markdown files across the raw folders,
    5 dated and material, 2 undated and ours, and zero markdown at all under
    09-sources/raw/, so the narrowing governs exactly the two files it was meant to.
    """
    return bool(DATED_NAME.match(parts[-1]))


def is_exempt(parts):
    """Page rules do not reach raw evidence (it IS the source) or eval fixtures."""
    if parts[:2] == ("09-sources", "raw"):
        return is_raw_material(parts)
    # A desk raw/ is the same folder one level down. `ingest` names the two together
    # as the places dropped files land, and naming-and-paths calls raw read-only.
    if parts[0] == "12-workspace" and len(parts) > 2 \
            and parts[1] == "06-sources" and parts[2] == "raw":
        return is_raw_material(parts)
    # A session journal is dated evidence that decays, like 09-sources/. Nobody
    # navigates the graph starting from one, and the wiki-link policy would cost
    # hundreds of findings a month on files nobody re-reads. The journal is also
    # append-only across parallel chats, so converting it means editing another
    # session's block, which the desk contract forbids. Exempt 2026-08-15.
    if parts[0] == "12-workspace" and "sessions" in parts:
        return True
    # An archived proposal is the RECORD of what was proposed, quoting paths as
    # they were written at the time. Converting it would falsify the record, the
    # same reason journals are exempt.
    if parts[:2] == ("08-inbox", "archive"):
        return True
    # Imported pre-pivot material travels byte-identical, so it arrives carrying a
    # frontmatter shape this repo retired: of the 661 files in the old workspace not
    # one has `scope:`, 293 hold em-dashes, 350 hold tags outside taxonomy.yaml.
    # Linting them would mean over 1,300 permanent findings nobody can repair, and an
    # always-red lint is retired within a week. Same species as 09-sources/raw/: read
    # evidence, not an authored page. The folder's own README is NOT exempt, because
    # we author it and it carries the era marker, so the catalog gains one honest line
    # per legacy folder instead of several hundred. Scoped to the roots where legacy/
    # is legal: a bare name match would silence the lint on any folder called legacy
    # anywhere, which is a check matching a surface instead of the thing it protects.
    if is_imported_archive(parts) and parts[-1] != "README.md":
        return True
    return parts[:2] == (".claude", "skills") and len(parts) > 4 and parts[3] == "evals"


# `--path` takes a folder or one file. A file scope is that file alone: `rglob` on a file
# finds nothing, so `lint.py --path page.md` read zero documents and reported clean on a
# page it never opened, the per-file lint `audit` stop 6 prescribes. Found by the walk of
# `crm-chain` on 2026-10-17.
PATH_SCOPE_CASES = [
    ("a file path lints that one file", 1, "log.md"),
    ("a file that is not markdown lints nothing", 0, "taxonomy.yaml"),
]


def collect_docs(scope):
    docs = []
    paths = ([scope] if scope.suffix == ".md" else []) if scope.is_file() else sorted(scope.rglob("*.md"))
    for path in paths:
        rel = path.relative_to(REPO_ROOT).as_posix()
        parts = path.relative_to(REPO_ROOT).parts
        if rel.startswith(SKIPPED_PREFIXES):
            continue
        if any(part in SKIPPED_DIRS for part in parts) or is_exempt(parts):
            continue
        docs.append(Doc(path))
    return docs


def check_frontmatter(docs):
    """Check 1. Every page declares its shape. Two shapes, one rule each."""
    findings = []
    for doc in docs:
        if doc.rel == "README.md":
            continue  # the front page GitHub renders: frontmatter would show as a table above it
        required = SKILL_KEYS if doc.is_skill else KNOWLEDGE_KEYS
        if doc.frontmatter is None:
            findings.append((doc.rel, 1, "no YAML frontmatter"))
            continue
        missing = [key for key in required if key not in doc.keys]
        if missing:
            shape = "skill" if doc.is_skill else "knowledge"
            findings.append((doc.rel, doc.frontmatter_line,
                             f"{shape} frontmatter missing: {', '.join(missing)}"))
    return findings


def check_description(docs):
    """Check 2. Length cap plus the colon-quoting rule that keeps YAML parsable."""
    findings = []
    for doc in docs:
        entry = doc.keys.get("description")
        if entry is None:
            continue  # already reported by check_frontmatter
        raw, offset = entry
        line = doc.frontmatter_line + offset
        value, quoted = parse_description(raw)
        cap = SKILL_DESCRIPTION_CAP if doc.is_skill else DESCRIPTION_CAP
        if len(value) > cap:
            findings.append((doc.rel, line, f"description is {len(value)} chars, cap is {cap}"))
        if ":" in value and not quoted:
            findings.append((doc.rel, line, "description holds a colon and is not quoted"))
    return findings


def internal_links(doc, wiki_only=False):
    """Yield (line number, target) for every link that should resolve on disk."""
    inside_fence = False
    for number, line in enumerate(doc.text.splitlines(), start=1):
        if FENCE.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        line = INLINE_CODE.sub("", line)
        if not wiki_only:
            for match in MD_LINK.finditer(line):
                yield number, match.group(1)
        for match in WIKI_LINK.finditer(line):
            yield number, match.group(1)


def link_resolves(doc, target):
    """A link resolves the way a reader would resolve it.

    Three ways, in order: from the repo root, relative to the linking file, or by
    filename anywhere in the repo. The third is how wiki-links work in Obsidian,
    where [[some-note]] finds the note wherever it lives. Without it, every
    wiki-link inside a subfolder reads as broken while being perfectly valid.

    The .md extension is optional in a wiki-link, so both spellings are tried.
    """
    clean = unquote(target.split("#")[0].split("?")[0]).strip().rstrip("/")
    if not clean:
        return True  # same-page anchor

    candidates = [clean]
    if not clean.endswith(".md"):
        candidates.append(clean + ".md")

    for candidate in candidates:
        if (REPO_ROOT / candidate).exists():
            return True
        if (doc.path.parent / candidate).exists():
            return True

    # by filename anywhere, the Obsidian resolution
    name = Path(clean).name
    if not name.endswith(".md"):
        name += ".md"
    return any(p.name == name for p in REPO_ROOT.rglob(name))


def check_links(docs):
    """Check 3. A link to a file that does not exist is a dead path, not a pointer."""
    findings = []
    for doc in docs:
        for number, target in internal_links(doc):
            if EXTERNAL.match(target) or "://" in target:
                continue
            if "mirrors" in doc.keys and SLACK_EMBED.match(target):
                continue
            if any(char in target for char in "{}<>*"):
                continue  # template placeholder or glob, not a link
            if not link_resolves(doc, target):
                findings.append((doc.rel, number, f"link target does not exist: {target}"))
    return findings


# Bare names that are FILE KINDS in this repo, not documents. `names_a_kind`
# catches a name several files answer to, which misses a kind with one instance
# today: there is one `latest.md` until the second project exists, and the rules
# talk about "the `latest.md` of a project" meaning the species. Naming them is
# cheaper than waiting for a second instance to make the heuristic work.
# `use-cases.md` joined them on 2026-09-06, and the case is worth recording because
# it is the first one the heuristic got wrong in the OTHER direction. The two customer
# briefs at 04-customers/*/implementation/research/gtm-brain-extraction.md list ten
# document names a CUSTOMER's brain will hold, `personas.md` and `buying-triggers.md`
# beside it, and none of them points at anything of ours. Nine resolve to nothing and
# stay silent. The tenth started resolving the day 02-wiki/03-gtm/01-context/01-knowledge/
# use-cases.md was written, and the fix the check proposed would have aimed a client
# brief at the company's own page. The other nine are the same species and are added the
# day they collide, one at a time, rather than pre-emptively: a name exempted before
# it breaks is a hole in the check bought with nothing.
KIND_NAMES = {
    "latest.md", "history.md", "README.md", "CLAUDE.md", "SKILL.md", "MEMORY.md",
    "memory.md", "_overview.md", "evals.json", "card.yaml", "USER.md",
    "use-cases.md",
    # org-chart.md joined on 2026-11-17: the company org chart in 02-wiki left the
    # template, and the one file left with the name is the per-account template,
    # so every bare `org-chart.md` now names the account kind, never that file.
    "org-chart.md",
    # map.md joined on 2026-11-22: the project template ships one, and every bare
    # `map.md` in the projects door names the file each project carries.
    "map.md",
}


def check_backtick_links(docs, repo):
    """Check 8. A backticked path is a pointer nothing validates and nothing links.

    This is the check that keeps the wiki-link policy alive. Without it the repo
    drifts back to backticks inside a week, because backticks are what fingers do
    by default, and a wrong path in a References section produces no finding, no
    edge, and no backlink. It is dead text shaped like a pointer.

    It fires ONLY on `resolved`: a bare name several files answer to is a file
    KIND and stays a backtick, a glob or a placeholder is not a reference at all.
    The predicate lives in `fileref.py` and the sweep that did the conversion
    imports the same one.
    """
    findings = []
    for doc in docs:
        # Evidence quotes paths as they were written AT THE TIME, the same reason
        # 08-inbox/archive is exempt in is_exempt(). A call summary backfilled from
        # the pre-pivot workspace names that workspace's `log.md`, and turning it
        # into a wiki-link would aim the record at a different file and call it
        # history. Nobody navigates the graph from evidence: 09-sources is SEARCHED.
        if doc.rel.startswith("09-sources/"):
            continue
        # A verbatim mirror is exempt, and the predicate is the file's own `mirrors:`
        # declaration rather than the folder it sits in. See is_verbatim_mirror().
        if is_verbatim_mirror(doc):
            continue
        for number, _line, raw in backtick_spans(doc.text):
            if repo.names_a_kind(raw) or raw.strip() in KIND_NAMES:
                continue  # a species, not a document. `SKILL.md` is fifteen files
            # Markdown targets only. Obsidian indexes documents, so [[.gitignore]]
            # or [[.claude/settings.json]] renders as a broken link and draws no
            # edge: it makes the page worse and the graph no better. A path to a
            # script, a config or a data file is an ARTIFACT, not a document, and
            # it stays code. Found 2026-08-15, 20 of the first 101 findings.
            if not raw.strip().endswith(".md"):
                continue
            # extension_optional=False: a bare prose word is not a path just
            # because some markdown file happens to share its name.
            result = repo.resolve(raw, from_path=doc.rel, extension_optional=False)
            if result.kind == RESOLVED:
                findings.append((doc.rel, number,
                                 f"backticked path, write it as [[{result.path}]]"))
    return findings


def check_wikilink_ambiguous(docs, repo):
    """Check 9. A wiki-link matching several files points at none of them.

    `[[README.md]]` is fourteen documents, so it is not a pointer, it is a guess
    the reader has to resolve. The full path from the repo root is what makes it
    one file.
    """
    findings = []
    for doc in docs:
        for number, target in internal_links(doc, wiki_only=True):
            result = repo.resolve(target, from_path=doc.rel)
            if result.kind == AMBIGUOUS:
                findings.append((doc.rel, number,
                                 f"wiki-link matches {len(result.owners)} files, "
                                 f"use the full path: {target}"))
    return findings


# The desk is git-ignored in full, so a wiki-link into it resolves on its owner's machine
# and on no other. `links` cannot see that: it asks the disk, and the owner's disk holds
# the file. Measured 2026-09-15: 519 such links in 155 tracked files, 517 of them aimed at
# one operator's desk and dead for the second operator, found when his own log line
# linked a term sheet on his desk. The walk covers the layers every session reads and
# the log from the day the rule landed; project records and archives stay as written.
DESK_LINK = re.compile(r"\[\[(12-workspace/[^\]|#\\]*)")
DESK_LINK_ROOTS = (".claude/", "01-foundations/", "02-wiki/", "03-entities/", "04-customers/")
DESK_LINK_LOG_SINCE = "2026-09-15"


def _desk_link_findings(rel, text):
    """Pure over (rel, text), so the selftest drives it without a filesystem."""
    if rel == "log.md":
        def walked(line):
            entry = TIMELINE_ENTRY.match(line)
            return bool(entry) and entry.group(1) >= DESK_LINK_LOG_SINCE
    elif rel == "CLAUDE.md" or rel.startswith(DESK_LINK_ROOTS):
        def walked(line):
            return True
    else:
        return []
    findings = []
    inside_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence or not walked(line):
            continue
        for match in DESK_LINK.finditer(INLINE_CODE.sub("", line)):
            findings.append((rel, number,
                             f"wiki-link into the desk, dead on every other machine: "
                             f"{match.group(1)}. Name it in backticks or link the shared "
                             f"page it produced"))
    return findings


def check_desk_link(docs):
    """Check 28. A tracked file never wiki-links into the git-ignored desk."""
    findings = []
    for doc in docs:
        findings.extend(_desk_link_findings(doc.rel, doc.text))
    return findings


DESK_LINK_CASES = [
    ("a skill linking a desk file", 1,
     ".claude/skills/demo/SKILL.md", "Read [[12-workspace/USER.md]] first.\n"),
    ("the same path in backticks", 0,
     ".claude/skills/demo/SKILL.md", "Read `12-workspace/USER.md` first.\n"),
    ("an aliased desk link on an entity", 1,
     "03-entities/org/demo/demo.md", "See [[12-workspace/a.md|the note]].\n"),
    ("a project record is not walked", 0,
     "05-projects/demo/history.md", "- see [[12-workspace/02-projects/x/latest.md]]\n"),
    ("a log entry from the boundary", 1,
     "log.md", "2026-09-15 | [a] x -> [[12-workspace/a.md]]\n"),
    ("a log entry before the boundary", 0,
     "log.md", "2026-09-14 | [a] x -> [[12-workspace/a.md]]\n"),
    ("a desk link inside a code fence", 0,
     "02-wiki/demo.md", "```\n[[12-workspace/a.md]]\n```\n"),
    ("a shared link beside the desk folder name", 0,
     "02-wiki/demo.md", "The desk `12-workspace/` mirrors [[01-foundations/CLAUDE.md]].\n"),
]


def in_scope(path, scope):
    return path == scope or scope in path.parents or path in scope.parents


# The layers that hold TRUTH. A page here is what the rest of the repo composes from,
# so where it points is load-bearing in a way a project note or a desk file is not.
# It still scopes the ARCHIVE half of check 14; the legacy half runs everywhere.
TRUTH_LAYERS = ("01-foundations", "02-wiki", "03-entities", "07-memory")

# Where a link into legacy/ is DESCRIPTION rather than composition, so the one-way
# arrow does not apply. Widened from TRUTH_LAYERS to the whole repo on 2026-08-29,
# authority the operator, because the reason in the docstring below never depended on which
# folder the LINKING page sits in: the link breaks on archive day from a desk file
# exactly as it breaks from a foundation. Raised when a desk voice file was written
# carrying three links into its own pre-pivot source and the check passed clean.
# Two species are exempt and the distinction is what keeps the check readable.
# A mapping card, a project plan or a triage brief names a legacy path because
# MAPPING it is the work, which the docstring has always said. And a record is never
# rewritten: log.md, a project history, a day journal, an archive and a generated
# index carry their links as history, so "fix the link" would mean editing the past.
# Session journals, desk raw/, 08-inbox/archive/ and .scratch/ are already outside
# every page rule via is_exempt() and SKIPPED_DIRS, so they are not repeated here.
LEGACY_LINK_EXEMPT_PREFIXES = ("09-sources/",)
LEGACY_LINK_EXEMPT_NAMES = ("index.md", "log.md", "history.md", "changelog.md")


def check_legacy_inbound(docs):
    """Check 14. A live truth never points into legacy/ or into an archive.

    Legacy is a holding state with a declared end: the import project reads it, writes
    the successor, and the folder is archived out of the destination. A foundation
    that wiki-links into it acquires a reference that BREAKS on the day the material
    is archived, and until that day it sends the reader to pre-pivot thinking wearing
    the authority of the layer that links it.

    So the arrow only runs one way. Legacy may point anywhere, it is frozen. A truth
    may never point at legacy. Same shape as the one-way arrow already in
    knowledge-format.md §5, on a different axis: that one forbids a truth pointing at
    its consumers, this one forbids a truth pointing at its predecessor.

    The LEGACY half runs on every live page, not only on a truth layer, and the
    exempt list above says where a legacy path is description rather than composition.
    The ARCHIVE half below stays on the truth layers, because a family cross-linking
    its own archive is a designed mechanism and only the canonical layers owe it.
    """
    findings = []
    for doc in docs:
        parts = doc.rel.split("/")
        if any(ARCHIVE_SEG.match(p) for p in parts):
            continue  # an archive may point at another archive, it is frozen
        exempt = (any(doc.rel.startswith(prefix)
                      for prefix in LEGACY_LINK_EXEMPT_PREFIXES)
                  or doc.path.name in LEGACY_LINK_EXEMPT_NAMES)
        for number, target in internal_links(doc):
            segments = target.replace("\\", "/").split("/")
            if is_imported_archive(segments):
                if not exempt:
                    findings.append((doc.rel, number,
                                     f"a live page links into an imported archive/: {target}"))
                continue
            if parts[0] not in TRUTH_LAYERS:
                continue
            # A family's OWN archive is the designed cross-link, not a dangling
            # pointer: 07-memory/CLAUDE.md says a row over its cap moves to
            # archive/ WITH a cross-link, and that link is what keeps the cap
            # honest. Someone else's archive is the finding.
            if any(ARCHIVE_SEG.match(s) for s in segments) and segments[0] != parts[0]:
                findings.append((doc.rel, number,
                                 f"a truth layer links into another family's archive/: {target}"))
    return findings


LEGACY_SEG = "legacy"


def _legacy_quarantine(entries):
    """The three markers that keep pre-pivot material out of a working brief.

    Pure over (rel, text) pairs so the selftest can drive it without a filesystem.
    A legacy file is invisible to every other check: collect_docs() skips it through
    is_imported_archive(), which is correct, because its BODY carries a retired era's
    conventions and linting it would mean 1,300 permanent findings. That exemption is
    exactly why this check has to exist: the markers a reader relies on to know what
    the folder is are the one thing nobody else is looking at.

    What it CANNOT do is stated so nobody reads more into a green run: it proves the
    markers are present, never that an agent honoured them. The behaviour lives in
    the retrieve stop of `query` and in constitutional 5, and no check reaches it.
    """
    findings = []
    folders = {}
    for rel, text in entries:
        parts = rel.split("/")
        if LEGACY_SEG not in parts:
            continue
        cut = parts.index(LEGACY_SEG)
        folder = "/".join(parts[:cut + 1])
        folders.setdefault(folder, []).append((rel, text))
        # 2. every file inside carries the marker retrieval reads
        if parts[-1] != "README.md":
            keys = frontmatter_keys(split_frontmatter(text)[0] or [])
            status = parse_description(keys["status"][0])[0] if "status" in keys else None
            if status != "superseded":
                findings.append((rel, 1, "a legacy file must carry status: superseded, "
                                         f"found {status or 'no status'}"))
    for folder, members in sorted(folders.items()):
        parts = folder.split("/")
        # 1. the quarantine sits INSIDE an archive, which is what makes
        #    is_imported_archive() true of everything under it
        if len(parts) < 2 or not ARCHIVE_SEG.match(parts[-2]) or parts[0] not in ARCHIVE_ROOTS:
            findings.append((folder, None, "a legacy/ folder must sit inside an archive/ "
                                           "in one of the archive roots"))
        # 3. the door an agent hits before any file
        readme = next((text for rel, text in members if rel.endswith("/README.md")), None)
        if readme is None:
            findings.append((folder, None, "no README.md: the era marker has no door"))
        else:
            keys = frontmatter_keys(split_frontmatter(readme)[0] or [])
            marker = parse_description(keys["marker"][0])[0] if "marker" in keys else None
            if marker != "ARCHIVED":
                findings.append((f"{folder}/README.md", 1,
                                 f"a legacy door must carry marker: ARCHIVED, found {marker or 'none'}"))
    return findings


# Files that must read newest-first. The two root timelines plus the memory archives,
# named rather than globbed: a record like a project `history.md` is append-only in the
# other direction by its own contract, and a glob would flag it every run.
ORDER_FILES = ("log.md", "changelog.md",
               "07-memory/archive/decisions-archive.md",
               "07-memory/archive/learnings-archive.md")
ORDER_GLOBS = ("12-workspace/04-memory/archive/**/*.md",)
DATED_HEADING = re.compile(r"^#{2,3} (\d{4}-\d\d-\d\d)")


def _order_findings(rel, text):
    """Dated SECTIONS descend. Rows inside a section are that section's business.

    The scope is deliberate. An IMPORT block keeps the order it had at the source,
    because the import is one event whatever range it covers, and that exception lives
    at the row level: checking rows would flag every import block in the repo and the
    fix would be to falsify the source order. Headings carry no such exception.
    """
    findings, seen = [], []
    for number, line in enumerate(text.splitlines(), start=1):
        m = DATED_HEADING.match(line)
        if m:
            seen.append((number, m.group(1)))
    for (n1, d1), (n2, d2) in zip(seen, seen[1:]):
        if d2 > d1:
            findings.append((rel, n2,
                             f"section {d2} sits below {d1}: these files read newest-first"))
    return findings


# Italian function words that are NOT English and NOT technical vocabulary this repo
# uses. `per` is deliberately absent: it is Latin and English too, "per file", "per row",
# and the 2026-08-27 translation pass measured it as the single commonest false residual
# across 83 journals. `come`, `con`, `si`, `di` and every one- or two-letter article are
# out for the same reason, ambiguity rather than rarity.
ITALIAN_WORDS = {
    "che", "non", "sono", "stato", "stata", "essere", "fare", "cosa", "cui", "anche",
    "quando", "dove", "senza", "quindi", "invece", "oppure", "sempre", "ancora", "molto",
    "mai", "tra", "fra", "ogni", "tutti", "tutto", "tutta", "una", "gli",
    "della", "delle", "dello", "degli", "nella", "nelle", "negli", "sulla", "sullo",
    "dal", "dalla", "dai", "alla", "alle", "agli",
    "questo", "questa", "questi", "queste", "quello", "quella",
    "perche", "perché", "piu", "più", "nostro", "nostra", "loro", "lui", "lei", "noi",
}
WORD_RE = re.compile(r"[A-Za-zÀ-ÿ']+")
# Two conditions, so one Italian word inside an English sentence stays silent and a
# whole Italian sentence does not. Calibrated on the row that produced the rule: a
# 60-word Italian table row sitting inside a 5,000-word English file.
ITALIAN_MIN_WORDS = 8
ITALIAN_MIN_MARKERS = 3
# Italian is the SUBJECT of these files: the anti-injection corpus, the rule that
# documents it and the prover that runs it all carry Italian attack samples verbatim.
ITALIAN_EXEMPT = (".claude/rules/input-scan.md", ".claude/hooks/input-scan.py",
                  ".claude/hooks/input-scan-corpus.json", ".claude/hooks/prove-input-scan.py")
# Three scopes are out and each one is a DELIVERABLE in somebody else's language rather
# than our own prose, which is the same distinction `slack-update` already draws: the
# message body follows the channel, the artifact and the log line do not.
#   04-customers/     a build plan written for an Italian client is written in Italian.
#                     Rewriting it would hand the client a document they cannot read.
#   slack-updates/    a published message kept as an artifact is a verbatim copy of what
#                     went out. `backtick-should-be-link` already excuses these on that
#                     same ground, and editing one falsifies the record and the mirror.
#   a `mirrors:` doc  the canvas has never seen our translation, so an edit here is drift.
# `{project}/01-research/` quotes somebody else's copy the way `09-sources/` does, and
# `banned-formulas` is already scoped out of it on exactly that ground.
ITALIAN_EXEMPT_PREFIXES = ("04-customers/",)
ITALIAN_EXEMPT_PARTS_ANY = ("01-research",)
#   02-prep/        the homework a participant filled in their own hand and reads back in
#                   session. The frame around it is ours and English; the answers are theirs,
#                   and translating them rewrites what they wrote. It replaced `pa-prep` on
#                   2026-09-07, when a project's episode folder was renumbered and the card
#                   was split out of prep. `slack-updates` stays for a project that keeps
#                   its posted updates. An episode's own harvest needs no entry: it sits at
#                   `01-research/` and ITALIAN_EXEMPT_PARTS_ANY already covers that name.
ITALIAN_EXEMPT_PARTS = ("slack-updates", "02-prep")


def _italian_lines(rel, text):
    """Lines of OUR prose written in Italian. A quotation is evidence and is masked.

    The rule is [[CLAUDE.md]] Formatting: English in files, Italian in conversation and
    in `when_to_use` trigger phrases. It had no check for eighteen days and cost two
    sweeps: 72 journals translated on 2026-08-27 after five parallel chats each matched
    the block above their own, and three case sections plus one live Mistakes-log row
    found by hand on 2026-08-31. A rule that only a reader enforces is a rule that gets
    enforced late and by somebody else.
    """
    findings = []
    masked = mask_prose(text)
    # `mask_prose` pairs quotation marks on ONE line, so a quote that wraps leaves its
    # middle lines bare: they are still evidence and still not ours. Carry the parity
    # across lines and reset it on a blank line, because a paragraph break closes a
    # quotation that was never closed and an unpaired mark should not silence the rest
    # of the file. Same defect class as the newline-pairing bug fixed in `mask_prose`
    # itself on 2026-08-30, found the same way, by reading the survivors.
    inside = False
    for number, raw in enumerate(masked.splitlines(), start=1):
        if not raw.strip():
            inside = False
            continue
        odd = raw.count('"') % 2
        if inside:
            if not odd:
                continue                                  # wholly inside the quotation
            line, inside = raw.split('"', 1)[1], False     # the head closed it
        elif odd:
            line, inside = raw.rsplit('"', 1)[0], True     # the tail opened it
        else:
            line = raw
        if line.lstrip().startswith(("when_to_use:", "description:", "trigger")):
            continue
        words = WORD_RE.findall(line)
        if len(words) < ITALIAN_MIN_WORDS:
            continue
        hits = {w.lower() for w in words} & ITALIAN_WORDS
        if len(hits) >= ITALIAN_MIN_MARKERS:
            findings.append((rel, number,
                             "line reads as Italian, and files are English: "
                             + ", ".join(sorted(hits))))
    return findings


def check_english_in_files(docs_cache):
    """Check 23. Our own prose in a file is English, and a quotation is not our prose."""
    findings = []
    for doc in docs_cache:
        if doc.rel in ITALIAN_EXEMPT or doc.rel.startswith("09-sources/"):
            continue
        if doc.rel.startswith(ITALIAN_EXEMPT_PREFIXES):
            continue
        parts = doc.rel.split("/")
        if any(p in ITALIAN_EXEMPT_PARTS or p in ITALIAN_EXEMPT_PARTS_ANY for p in parts):
            continue
        if is_imported_archive(doc.rel.split("/")) or is_verbatim_mirror(doc):
            continue
        findings.extend(_italian_lines(doc.rel, doc.text))
    return findings


def check_newest_first(scope):
    """Check 22. Memory and the timelines are read newest-first, everywhere.

    Added 2026-08-31, authority the operator, after four surfaces disagreed: log.md declared
    newest-first in its own header and ran oldest-first for seventeen days, the mistakes
    archive interleaved 2026-08-29, an import block and 2026-08-30 in that order, and
    the two company archives put the older block on top.
    """
    findings = []
    paths = [REPO_ROOT / name for name in ORDER_FILES]
    for pattern in ORDER_GLOBS:
        paths.extend(sorted(REPO_ROOT.glob(pattern)))
    for path in paths:
        if not path.exists() or not path.is_file() or not in_scope(path, scope):
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        findings.extend(_order_findings(rel, path.read_text(encoding="utf-8")))
    return findings


# Check 25. The two ROOT timelines read newest-first on the ROW as well as on the
# heading. Deliberately NOT the same scope as check 22: that one walks dated headings
# across the timelines AND the memory archives, and it refuses the row level because an
# archive carries import blocks that keep the order they had at their source. log.md and
# changelog.md carry no import block. Every row in them is one event we wrote ourselves,
# so a row that rises in time is a defect.
#
# Measured 2026-09-09, which is why the check exists: 21 rows of 443 in log.md and 8 of
# 95 in changelog.md sat out of order, and the whole of 2026-09 had been appended under
# the `## 2026-08` heading over nine days. Check 22 could not see any of it.
#
# It also reports two consecutive IDENTICAL rows, which is the one failure mode of the
# `merge=union` policy .gitattributes gives these files: two sessions editing the same
# line produce a duplicate rather than a conflict marker.
ROOT_TIMELINES = {"log.md": re.compile(r"^## (\d{4}-\d{2})\s*$"),
                  "changelog.md": re.compile(r"^## v\d+\.\d+\b")}
TIMELINE_LINE = re.compile(r"^(\d{4}-\d{2}-\d{2}) \| ")
TIMELINE_ROW_ORDER_CASES = [
    ("rows descend inside a section", 0,
     "## 2026-09\n2026-09-09 | [a] x\n2026-09-01 | [b] y\n"),
    ("a row rises inside a section", 1,
     "## 2026-09\n2026-09-01 | [a] x\n2026-09-09 | [b] y\n"),
    ("the same day twice is not a rise", 0,
     "## 2026-09\n2026-09-09 | [a] x\n2026-09-09 | [b] y\n"),
    ("a heading resets the comparison", 0,
     "## 2026-09\n2026-09-01 | [a] x\n## 2026-08\n2026-08-30 | [b] y\n"),
    ("prose between rows is not a row", 0,
     "## 2026-09\n2026-09-09 | [a] x\nsome continuation\n2026-09-01 | [b] y\n"),
    ("a duplicated row is reported", 1,
     "## 2026-09\n2026-09-09 | [a] x\n2026-09-09 | [a] x\n"),
    ("rows above the first heading are not checked", 0,
     "2026-09-01 | [a] x\n2026-09-09 | [b] y\n## 2026-09\n2026-09-09 | [c] z\n"),
    ("one row cannot be out of order", 0, "## 2026-09\n2026-09-09 | [a] x\n"),
]


def _timeline_row_order(rel, text, heading_re):
    findings, prev, prev_line, seen_heading = [], None, None, False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("## "):
            seen_heading = seen_heading or bool(heading_re.match(line))
            prev, prev_line = None, None
            continue
        if not seen_heading:
            continue
        m = TIMELINE_LINE.match(line)
        if not m:
            continue
        day = m.group(1)
        if prev and day > prev:
            findings.append((rel, number,
                             f"{day} sits below {prev}: this file reads newest-first"))
        elif prev_line is not None and line == prev_line:
            findings.append((rel, number,
                             "identical to the row above it, which is what a union merge "
                             "leaves behind when two sessions edit the same line"))
        prev, prev_line = day, line
    return findings


def check_timeline_row_order(scope):
    """Check 25. log.md and changelog.md read newest-first on the ROW."""
    findings = []
    for name, heading_re in ROOT_TIMELINES.items():
        path = REPO_ROOT / name
        if not path.exists() or not in_scope(path, scope):
            continue
        findings.extend(_timeline_row_order(name, path.read_text(encoding="utf-8"),
                                            heading_re))
    return findings


TIMELINE_ROW = re.compile(r"^- (\d{4}(?:-\d{2}){0,2}) \[(?:signal|action|feedback|outcome|decision)\]",
                          re.M)
TIMELINE_GROUND = re.compile(r"observed:\s*(\d{4}-\d{2}(?:-\d{2})?)")
TIMELINE_ORDER_ROOTS = ("03-entities/", "04-customers/")
TIMELINE_ORDER_CASES = [
    ("typed rows newest first", 0,
     "- 2026-08-30 [action] a\n- 2026-08-29 [outcome] b\n"),
    ("typed rows oldest first", 1,
     "- 2026-08-29 [action] a\n- 2026-08-30 [outcome] b\n"),
    ("same day twice is not an inversion", 0,
     "- 2026-08-30 [action] a\n- 2026-08-30 [outcome] b\n"),
    ("a partial date normalises to the first of its month", 0,
     "- 2026-08-30 [action] a\n- 2026-08 [signal] b\n- 2025 [signal] c\n"),
    ("one row cannot be out of order", 0, "- 2026-08-30 [action] a\n"),
    ("What we know, newest observed first", 0,
     "## What we know\n- a <!-- observed: 2026-08-30 -->\n- b <!-- observed: 2026-08-29 -->\n"),
    ("What we know, oldest observed first", 1,
     "## What we know\n- a <!-- observed: 2026-08-29 -->\n- b <!-- observed: 2026-08-30 -->\n"),
    ("a section with one grounded claim cannot be out of order", 0,
     "## What we know\n- a <!-- observed: 2026-08-29 -->\n"),
]


def _pad(datestr):
    parts = datestr.split("-")
    parts += ["01"] * (3 - len(parts))
    return "-".join(parts)


def _timeline_order_findings(rel, text):
    """Check 24. The entity layer reads newest-first, on the ROW.

    Distinct from check 22 and it has to be: that one walks dated HEADINGS and refuses
    the row level on purpose, because `log.md` and the archives carry import blocks that
    keep the order they had at their source. The entity layer has no such exception. Every
    row is a dated event between us and a counterpart, so a row that rises in time is a
    defect and never a preserved import.

    Written 2026-09-01, authority the operator, after a sweep found 226 of 466 `What we know`
    sections and 8 timelines out of order against a rule BOTH templates already declared.
    The rule was never the gap. The check was.
    """
    findings = []
    rows = [(m.start(), _pad(m.group(1))) for m in TIMELINE_ROW.finditer(text)]
    for (o1, d1), (o2, d2) in zip(rows, rows[1:]):
        if d2 > d1:
            findings.append((rel, text[:o2].count("\n") + 1,
                             f"timeline row {d2} sits below {d1}: the entity layer "
                             f"reads newest-first"))
            break
    m = re.search(r"^## What we know\b(.*?)(?=^## |\Z)", text, re.S | re.M)
    if m:
        seen = [(m.start(1) + g.start(), _pad(g.group(1)))
                for g in TIMELINE_GROUND.finditer(m.group(1))]
        for (o1, d1), (o2, d2) in zip(seen, seen[1:]):
            if d2 > d1:
                findings.append((rel, text[:o2].count("\n") + 1,
                                 f"claim observed {d2} sits below {d1}: "
                                 f"`## What we know` reads newest first"))
                break
    return findings


def check_entity_timeline_order(scope):
    """Check 24, over the two roots that carry typed timelines."""
    findings = []
    for root in TIMELINE_ORDER_ROOTS:
        for path in sorted((REPO_ROOT / root).rglob("*.md")):
            if not in_scope(path, scope) or "_TEMPLATE" in path.parts:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            findings.extend(_timeline_order_findings(
                rel, path.read_text(encoding="utf-8")))
    return findings


# Check 25, the SHAPE of an entity timeline row and the pointer behind it.
#
# Check 24 above walks the ORDER and its regex only sees rows that already have the
# right shape: a row typed `[note]`, or one whose date is missing, matches nothing and
# is therefore not checked at all. `log-line-shape` had the same blindness on a malformed
# log entry and it was CLOSED on 2026-09-05: a line opening with a date that the entry
# regex cannot parse is now reported instead of skipped. This check still has it.
#
# `src:` became mandatory on 2026-09-05 with
# 02-wiki/06-revops/01-context/entity-record.md. The 2152 rows that predate it
# are left alone by the SRC_SINCE boundary: retrofitting a pointer to evidence already
# lost writes something nobody can reopen, which is worse than an honest absence.
#
# What this check CANNOT do is stated rather than implied: it reads the shape, never
# whether the type is the right one. The 29 mis-typed rows swept on 2026-09-05 were all
# perfectly shaped, and what caught them was a person reading them.
ENTITY_ROW_ROOTS = ("03-entities/",)
ENTITY_KINDS = ("signal", "action", "feedback", "outcome", "decision", "fact")
READING_KINDS = ("belief", "preference", "commitment")
SRC_SINCE = "2026-09-05"
ENTITY_ROW_ANY = re.compile(r"^- (\d{4}(?:-\d{2}){0,2}) \[([a-z-]+)\]", re.M)
ENTITY_ROW_SRC = re.compile(r"\| src: \S")
ENTITY_ROW_SHAPE_CASES = [
    ("a well-formed row with a pointer", 0,
     "- 2026-09-05 [action] Proposal sent. | src: gmail:abc123\n"),
    ("a kind outside the six", 1,
     "- 2026-09-05 [note] Proposal sent. | src: gmail:abc123\n"),
    ("a fact row with a pointer", 0,
     "- 2026-11-04 [fact] Their sales system is a spreadsheet. | src: gmail:abc123\n"),
    ("a row dated from the boundary with no pointer", 1,
     "- 2026-09-05 [action] Proposal sent.\n"),
    ("a row dated before the boundary with no pointer", 0,
     "- 2026-08-30 [action] Proposal sent.\n"),
    ("a partial date is legal and predates the boundary", 0,
     "- 2024 [signal] Founded.\n"),
    ("an undated reading line is not a timeline row", 0,
     "## Readings\n- [belief] Reads us as a volume tool.\n"),
    ("a reading kind is not legal as a timeline row", 1,
     "- 2026-09-05 [belief] Reads us as a volume tool. | src: gmail:abc123\n"),
    ("prose naming a kind in backticks is not a row", 0,
     "The five kinds are `[signal]` and the rest.\n"),
]


def _entity_row_findings(rel, text):
    findings = []
    for m in ENTITY_ROW_ANY.finditer(text):
        date, kind = m.group(1), m.group(2)
        line_end = text.find("\n", m.start())
        line = text[m.start():line_end if line_end != -1 else len(text)]
        lineno = text[:m.start()].count("\n") + 1
        if kind in READING_KINDS:
            findings.append((rel, lineno,
                             f"`[{kind}]` is not a timeline kind: a preference is "
                             f"`[feedback]`, a commitment `[decision]`, a stated belief "
                             f"`[fact]`, entity-record section 3"))
            continue
        if kind not in ENTITY_KINDS:
            findings.append((rel, lineno,
                             f"`[{kind}]` is not one of the six entity kinds "
                             f"{', '.join(ENTITY_KINDS)}"))
            continue
        if _pad(date) >= SRC_SINCE and not ENTITY_ROW_SRC.search(line):
            findings.append((rel, lineno,
                             f"row dated {date} carries no `| src:` pointer, mandatory "
                             f"from {SRC_SINCE}"))
    return findings


def check_entity_row_shape(scope):
    """Check 25, the row shape and its pointer, over the entity layer."""
    findings = []
    for root in ENTITY_ROW_ROOTS:
        for path in sorted((REPO_ROOT / root).rglob("*.md")):
            if not in_scope(path, scope) or "_TEMPLATE" in path.parts:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            findings.extend(_entity_row_findings(
                rel, path.read_text(encoding="utf-8")))
    return findings


def check_legacy_quarantine(scope):
    """Check 20. Pre-pivot material is marked as such, on every surface a reader hits.

    Added 2026-08-30, authority the operator, when `legacy/` came back as a sub-folder of
    the archive and the question became how the repo STAYS aware that the material
    is pre-pivot rather than merely filed away.
    """
    entries = []
    for path in sorted(REPO_ROOT.rglob("*.md")):
        parts = path.relative_to(REPO_ROOT).parts
        if any(part in SKIPPED_DIRS for part in parts) or LEGACY_SEG not in parts:
            continue
        if not in_scope(path, scope):
            continue
        entries.append((path.relative_to(REPO_ROOT).as_posix(),
                        path.read_text(encoding="utf-8", errors="replace")))
    return _legacy_quarantine(entries)


# The two root timelines and what each one may write. The cap is the whole line, and it
# bounds the LINE and never the file: rolling a closed month into 07-memory/archive/ is
# what bounds the file, and it is a decision somebody takes rather than a check.
# `since` is the era boundary the cap starts at, and it covers everything. It shipped on
# 2026-08-30 scoped to 2026-09-01, on the argument that capping 251 existing entries would
# mean rewriting a record, which is the one thing an append-only file forbids. The operator
# overruled that the same day and the whole of 2026-08 was compacted by hand, entry by
# entry, so the boundary moved back to the repo's first day. What makes it not a rewrite
# is the FOLD: 07-memory/archive/log-2026-08-verbose.md holds all 251 originals verbatim,
# so the record survives and log.md carries the line that can be scanned. The field stays
# because a future era may need one, not because anything is exempt today.
# The AREA half of a log tag, closed, and the KINDS a subject tag may open with. It is
# derived from vocabularies the repo already runs, the `02-wiki/` departments and the
# `03-entities/` clusters, which is the property that stops it drifting: a new area has to
# be a new department, and a new kind a new cluster. Set 2026-08-31 over 56 distinct tags
# on 339 entries, 25 of them used exactly once, after the changelog's SURFACE axis leaked
# into the log during the 2026-08-30 compaction. They are two different questions: a log
# tag says WHO or WHAT the event happened to, so grep answers "what happened to X"; a
# changelog surface says which PART of the system moved. `[rule]` in the log is grep-able
# for no question the log exists to answer.
LOG_AREAS = {
    # the work, mirroring 02-wiki/
    "company", "gtm", "sales", "marketing", "product", "content", "operations",
    "finance", "legal", "investor-relations", "delivery",
    # the system
    "brain", "meta", "migration", "session",
    "brain/rules", "brain/skills", "brain/hooks", "brain/lint", "brain/security",
    "brain/sources", "brain/memory", "brain/workspaces", "brain/entities",
    # cross-cutting
    "decision", "milestone", "project",
}
# A subject tag is `{kind}/{slug}`, kind closed and read off the entity clusters.
LOG_SUBJECT_KINDS = {"account", "client", "vendor", "advisor", "investor", "hiring",
                     "partner", "contact"}

TIMELINE_SPEC = {
    "log.md": {"cap": 320, "since": "2026-08-13", "surfaces": None, "areas": LOG_AREAS},
    "changelog.md": {"cap": 400, "since": "2026-08-13", "areas": None, "surfaces": {
        "rule", "tree", "door", "template", "skill", "routine", "hook", "check",
        "vocabulary", "sop"}},
}
TIMELINE_ENTRY = re.compile(r"^(\d{4}-\d\d-\d\d) \| (.*)$")
# A line that OPENS with a date and is not an entry. Every check below reads the
# groups of TIMELINE_ENTRY, so a line it cannot parse was skipped in silence and
# the cap, the tag and the area were never read. Found 2026-09-02 by eye and not
# by this function: `2026-09-03 [foundations] ...` carried TWO defects, a missing
# separator and an undeclared area, and reported zero. The check caught the lines
# that were almost right and missed the one that was very wrong. A month heading
# opens with `#` and is excluded by the anchor rather than by a special case.
TIMELINE_OPENS_WITH_DATE = re.compile(r"^(\d{4}-\d\d-\d\d)(?! \| )")
TIMELINE_TAG = re.compile(r"^\[([a-z0-9/-]+)\]")


def _timeline_shape(rel, text, spec):
    """Shape and cap on one root timeline. Pure, so the selftest drives it directly.

    It reads three things and deliberately not a fourth. The POINTER is not required:
    231 of 248 entries carried one on the day the rule was written, and the seventeen
    that did not include the STOP records of `fold`, `save` and `autoresearch`, which
    declare their own shape and have nothing to point at. Requiring it would fire on
    correct lines, and the obligation is already where it belongs, in the header of
    log.md, which says that a detail with no home earns a home rather than a longer line.
    """
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        match = TIMELINE_ENTRY.match(line)
        if not match:
            broken = TIMELINE_OPENS_WITH_DATE.match(line)
            if broken and broken.group(1) >= spec["since"]:
                findings.append((rel, number,
                                 "line opens with a date and is not an entry. The shape is "
                                 "`YYYY-MM-DD | [area] ...` and a line this parser cannot "
                                 "read is a line no other check here reaches"))
            continue
        date, body = match.group(1), match.group(2)
        if date < spec["since"]:
            continue
        if len(line) > spec["cap"]:
            findings.append((rel, number,
                             f"entry is {len(line)} characters, over the {spec['cap']} cap. "
                             "Split it or move the detail to the file it points at"))
        tag = TIMELINE_TAG.match(body)
        if not tag:
            findings.append((rel, number, "entry carries no [tag] after the date"))
            continue
        name = tag.group(1)
        if spec.get("surfaces") is not None and name not in spec["surfaces"]:
            findings.append((rel, number,
                             f"[{name}] is not a declared surface: "
                             + ", ".join(sorted(spec["surfaces"]))))
        if spec.get("areas") is not None and name not in spec["areas"]:
            # Two other legal shapes. A SUBJECT is `{kind}/{slug}`. A STOP RECORD is
            # `{skill}/stop`, which skill-format §6 makes a first-class outcome and
            # which `fold`, `save` and `autoresearch` each declare in their own body:
            # the closed area set would otherwise refuse the one shape three skills
            # are contractually obliged to write.
            kind = name.split("/", 1)[0]
            if not name.endswith("/stop") and ("/" not in name
                                               or kind not in LOG_SUBJECT_KINDS):
                findings.append((rel, number,
                                 f"[{name}] is neither a declared area nor a "
                                 f"{{kind}}/{{slug}} subject, kinds being "
                                 + ", ".join(sorted(LOG_SUBJECT_KINDS))))
    return findings


def check_log_line_shape(scope):
    """Check 21. The two root timelines keep their shape and their cap.

    Added 2026-08-30, authority the operator. log.md had reached 249,165 characters in 17 days,
    a median entry of 864 and a maximum of 4389, on a file nobody reads whole: `query`
    greps it by tag and `slack-update` slices it by date. An entry written as an essay is
    a grep result nobody can scan, and 231 of 248 already pointed at a file carrying the
    same prose one hop away.
    """
    findings = []
    for name, spec in sorted(TIMELINE_SPEC.items()):
        path = REPO_ROOT / name
        if not path.exists() or not in_scope(path, scope):
            continue
        findings.extend(_timeline_shape(name, path.read_text(encoding="utf-8"), spec))
    return findings


def check_skill_folders(scope):
    """Check 4. Never a naked skill: SKILL.md + evals/evals.json + memory.md."""
    skills_dir = REPO_ROOT / ".claude" / "skills"
    if not skills_dir.is_dir():
        return []
    findings = []
    folders = (p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    for folder in sorted(folders):
        if not in_scope(folder, scope):
            continue
        rel = folder.relative_to(REPO_ROOT).as_posix()
        for required in ("SKILL.md", "evals/evals.json", "memory.md"):
            if not (folder / required).exists():
                findings.append((rel, None, f"missing {required}"))
    return findings


def variant_names(text):
    """The variant names a stop 0 declares, read the way the mod reads them.

    The FIRST table whose header's first cell is `Variant`, and only that one. Keying
    on the header keeps `dedup` right: its stop 0 carries a second table of the same
    shape listing the verdicts `fold` and `defer`, and a parser taking every backticked
    first cell would offer those as variants. Keying on the FIRST such table keeps
    `slack` right: it heads one at stop 4 about which shape a producer fills.

    Kept in step with `.claude/mods/rules.ts` on purpose. Two readers of one contract
    that disagree would let a skill pass the lint and fail the resolution, or the
    reverse, and nothing would say which was right.
    """
    names, in_table, done = [], False, False
    for line in text.split("\n"):
        if done:
            break
        if not line.startswith("|"):
            if in_table and names:
                done = True
            in_table = False
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if not cells:
            continue
        if not in_table:
            if cells[0].lower() == "variant":
                in_table = True
            continue
        if re.fullmatch(r"[\s:-]+", cells[0]):
            continue
        m = re.fullmatch(r"`([a-z0-9-]+)`", cells[0])
        if not m:
            if names:
                done = True
            in_table = False
            continue
        names.append(m.group(1))
    return names


def check_variant_folder(scope):
    """Check 29. The folder IS the variant set, so it has to hold exactly it.

    skill-format.md sections 2 and 4, merged 2026-09-18 by pull request 55: where one
    verb serves several situations they are VARIANTS, one file each in `variants/`, and
    nothing else declares the set. This check is what that rule names as its enforcer.

    A skill declaring two or more variants at stop 0 and carrying no `variants/` folder
    is the state the rule was written against: the set is then readable only by parsing
    prose, which is what made `.claude/mods` fall back to a model call.
    """
    skills_dir = REPO_ROOT / ".claude" / "skills"
    if not skills_dir.is_dir():
        return []
    findings = []
    folders = (p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    for folder in sorted(folders):
        if not in_scope(folder, scope):
            continue
        skill = folder / "SKILL.md"
        if not skill.exists():
            continue
        rel = skill.relative_to(REPO_ROOT).as_posix()
        declared = variant_names(skill.read_text(encoding="utf-8", errors="replace"))
        # One variant is not a set: the stops stay in SKILL.md and the folder is absent.
        if len(declared) < 2:
            continue
        home = folder / "variants"
        if not home.is_dir():
            findings.append((rel, None,
                             f"declares {len(declared)} variants and has no variants/ folder: "
                             + ", ".join(declared)))
            continue
        on_disk = sorted(f.stem for f in home.glob("*.md") if not f.name.startswith("_"))
        missing = [v for v in declared if v not in on_disk]
        extra = [f for f in on_disk if f not in declared]
        if missing:
            findings.append((rel, None, "variants/ has no file for: " + ", ".join(missing)))
        if extra:
            findings.append((rel, None, "variants/ holds a file no stop 0 declares: " + ", ".join(extra)))
    return findings


def check_em_dashes(docs):
    """Check 5. Cheap, repo-wide, and the rule everyone forgets under pressure."""
    findings = []
    for doc in docs:
        if doc.rel == EM_DASH_EXEMPT or EM_DASH_EXEMPT_MARKER in doc.text:
            continue
        # A verbatim mirror is exempt for the same reason it is exempt from the link
        # convention: the dash is in the ORIGINAL, and removing it here breaks the
        # hash that proves the copy is faithful. The fix belongs upstream, on the
        # surface that owns the text, and this check cannot reach that surface.
        if is_verbatim_mirror(doc):
            continue
        for number, line in enumerate(doc.text.splitlines(), start=1):
            hits = sorted({EM_DASHES[c] for c in line if c in EM_DASHES})
            if hits:
                findings.append((doc.rel, number, f"{' and '.join(hits)} in line"))
    return findings



# Check 19, hard-wrapped prose. One paragraph is ONE line in this repo, and a paragraph
# broken across physical lines renders identically while reading as a stutter in the
# editor. Found 2026-08-29 in `03-entities/org/_TEMPLATE/{slug}.md`, whose section State
# was wrapped at 95 columns while every other paragraph in the family was not, and in two
# people templates beside it, so the shape a page is copied from taught the defect.
#
# The detector is two conditions, not one. A pair of consecutive prose lines alone is too
# broad: two deliberate short statements on their own lines look identical to a wrap, and
# a first pass merged `Company: ...` and `Operator: ...` in `07-memory/CLAUDE.md`, which
# was wrong. A wrapped line is LONG and does not finish a sentence, so the pair fires only
# when the first line is at least WRAP_MIN characters and ends on no terminal punctuation.
WRAP_MIN = 60
WRAP_TERMINALS = ".!?:;\"')"
# Scope, and every exclusion has a reason rather than a preference.
# IN: the layers a later reader treats as truth, plus the skills and the templates, which
# is where the defect propagates from.
WRAP_SCOPE = ("01-foundations/", "02-wiki/", "03-entities/", "06-learning/",
              "07-memory/", "10-data/", ".claude/skills/", ".claude/sops/")
# OUT: an imported archive holds pre-pivot text and reformatting it edits evidence,
# the README included because it quotes the era it holds. `.claude/rules/` is
# constitutional tier and reachable only through `apply-constitutional.sh`, so a
# cosmetic finding there is one nobody can clear without spending the gate on
# formatting. `legacy/` was the first of the two until 2026-08-29.
WRAP_EXEMPT = (".claude/rules/",)


def wrapped_pairs(text):
    """Line numbers where a paragraph is broken across two physical lines."""
    lines = text.split("\n")
    offset = 0
    if lines and lines[0] == "---":
        try:
            offset = lines.index("---", 1) + 1
            lines = lines[offset:]
        except ValueError:
            pass

    def structural(line):
        stripped = line.lstrip()
        return (not line.strip()
                or line.startswith(("    ", "\t"))
                or stripped.startswith(("#", "-", "*", ">", "|", "<!--", "---", "```"))
                or bool(re.match(r"^\d+[.)]\s", stripped)))

    found, fence = [], False
    for i in range(len(lines) - 1):
        first, second = lines[i], lines[i + 1]
        if first.lstrip().startswith("```"):
            fence = not fence
        if fence or structural(first) or structural(second):
            continue
        if len(first) < WRAP_MIN:
            continue
        if first.rstrip()[-1] in WRAP_TERMINALS:
            continue
        found.append(offset + i + 1)
    return found


# Check 30, page-history. A durable page states what is TRUE now and never how it got
# there. [[.claude/rules/knowledge-format.md]] section 7 already says the era travels in
# the `source:` field of the ground marker, where it costs the reader nothing, and until
# 2026-09-19 nothing walked it.
#
# The discriminator is the SUBJECT of the sentence, never the date. Both of these carry a
# date and only one is a defect:
#
#   "It ran as a co-founder conversation until 2026-07-20, when the merger re-opened"
#       a fact about the WORLD. The date is part of the truth. Legal.
#   "The line here said no connector was registered until 2026-09-05"
#       a fact about the PAGE. The reader was not there and cannot check it. A finding.
#
# Four families, each measured on this repository the day the check was written:
# self-narration 108, internal-provenance 89, authority-stamp 51, authored-stamp 21.
# That is a backlog rather than a regression, so the check REPORTS and blocks nothing,
# which is what `brain-lint` does with every other finding.
#
# Ground markers are skipped whole: `observed:`, `status: superseded` and `source:` are
# the fields this rule tells the writer to use, so firing on them would punish the fix.
# `archive/` is skipped because a quarantined page has no live reader to mislead.
PAGE_HISTORY_SELF = re.compile(
    r"(?:this|the)\s+(?:page|table|file|section|line|row|column|list|document|entry|"
    r"field|paragraph|block|README|door)\b|\bno page of ours\b|\bnothing here\b",
    re.IGNORECASE,
)
PAGE_HISTORY_PAST = re.compile(
    r"\b(?:said|read|carried|held|listed|called|named|was|were|had|contained|showed|"
    r"declared|stated|lacked|omitted)\b",
    re.IGNORECASE,
)
PAGE_HISTORY_WHEN = re.compile(
    r"20\d\d-\d\d-\d\d|\buntil\b|\bused to\b|\bpreviously\b|\bformerly\b|\bbefore\b",
    re.IGNORECASE,
)
PAGE_HISTORY_STAMPS = (
    ("an authority stamp in prose, and `authority` is a ground field",
     re.compile(r"\b(?:Ruled|Decided|Confirmed|Approved|Reopened|Reversed)\s+"
                r"(?:by\s+\w+\s+)?(?:on\s+)?20\d\d-\d\d-\d\d")),
    ("an authority stamp in prose, and `authority` is a ground field",
     re.compile(r"\b\w+'s\s+(?:ruling|decision|instruction)\s+of\s+20\d\d-\d\d-\d\d")),
    ("when the page was authored, which its reader never needs",
     re.compile(r"\b(?:Written|Added|Created|Filed|Rewritten|Opened)\s+(?:on\s+)?20\d\d-\d\d-\d\d")),
    ("the internal project that produced the page, and that belongs in `source:`",
     re.compile(r"\bby\s+F\d[a-z]?\s+ticket\s+\d+")),
)
PAGE_HISTORY_ROOTS = ("01-foundations/", "02-wiki/", "03-entities/", "07-memory/")
PAGE_HISTORY_DOCS = ("QUICKSTART.md", "README.md")


# The one durable page whose JOB is to narrate what changed. Its template asks for it in
# so many words: the Timeline of the leadership team says "Where the company reversed a
# position, the phase that ends says what it used to think". The check and that template
# contradicted each other on every filled brain until 2026-09-20, when the onboarding run
# on a client brain hit it. Excluded here rather than weakened everywhere, because the rule is
# right on the other pages. The story moved from origin-story.md into leadership-team.md
# on 2026-11-18, and the exemption moved with it.
PAGE_HISTORY_EXEMPT = ("01-foundations/01-identity/leadership-team.md",)


def in_page_history_scope(rel):
    """The durable four, plus the guides a reader outside the company opens.

    NOT `.claude/rules/`, the door files or the skills: [[.claude/rules/naming-and-paths.md]]
    section 3 states the same rule for those and records `no lint by decision` beside it.
    Walking them here would reverse a decision this check has no standing to reverse.

    NOT `leadership-team.md` either, and for the opposite reason: its timeline is BUILT to
    say what changed, so the check fires on the template doing its job.
    """
    if "/archive/" in rel or rel.startswith("08-inbox/archive/"):
        return False
    if rel in PAGE_HISTORY_EXEMPT:
        return False
    if rel.startswith(PAGE_HISTORY_ROOTS):
        return True
    return "/" not in rel and rel in PAGE_HISTORY_DOCS


# Fixtures for check 30. The pairs that matter are the ones carrying a DATE on both
# sides: the check must read the subject of the sentence and not the date, or it fires
# on every entity page that records when something happened between us and a counterpart.
PAGE_HISTORY_CASES = (
    ("a fact about the counterpart, dated", 0, "03-entities/people/contacts/x.md",
     "It ran as a co-founder conversation until 2026-07-20, when the merger was re-opened."),
    ("a fact about the page, dated", 1, "03-entities/org/vendors/x/x.md",
     "The line here said no connector was registered until 2026-09-05."),
    ("an authority stamp in prose", 1, "01-foundations/02-audience/segments.md",
     "A band does not carry a stage. Ruled 2026-09-05, authority Marco."),
    ("the same authority inside a ground marker", 0, "01-foundations/02-audience/segments.md",
     "<!-- observed: 2026-09-05 | status: active | trust: trusted | weight: 0.9 | source: repo:ruling -->"),
    ("when the page was written", 1, "01-foundations/02-audience/README.md",
     "Three Early Customer Profiles, one per ARR band. Written 2026-09-03."),
    ("the internal ticket that produced it", 1, "02-wiki/04-sales/README.md",
     "The handover is an event in the data. Decided by F4b ticket 03."),
    ("a guide a client reads, narrating itself", 1, "QUICKSTART.md",
     "This section was empty before 2026-09-19 and now carries the three profiles."),
    ("the same sentence inside an archive", 0, "01-foundations/01-identity/archive/legacy/README.md",
     "This page used to read as a CRM problem until 2026-08-28."),
    ("a project record, which is out of scope", 0, "05-projects/acme-rollout/history.md",
     "This table said `acme-crm-import` until 2026-08-20."),
    ("prose with a date and no self-reference", 0, "02-wiki/03-gtm/signals.md",
     "A funding round announced before 2026-06-10 has left its window."),
    ("the leadership team timeline narrating a reversal, which is its job", 0,
     "01-foundations/01-identity/leadership-team.md",
     "The page said we were building an AI SDR until 2026-03-18, when we killed it."),
    ("used to meaning for the purpose of, not once did", 0,
     "02-wiki/01-company/01-context/values.md",
     "This section is used to disqualify a buyer, and that was deliberate."),
    ("used to meaning once did, which still fires", 1,
     "02-wiki/01-company/01-context/values.md",
     "This section used to list four values and stated them as three."),
    ("the client's own named page, cited by a brain built from their site", 0,
     "02-wiki/01-company/01-context/values.md",
     "The Plans page stated the same non-fit before the pricing was published."),
    ("this page, which is still this page", 1,
     "02-wiki/01-company/01-context/values.md",
     "The value on this page was stated differently before 2026-09-01."),
)

# Two constructions read like self-narration and are not, both found on a client
# onboarding run of 2026-09-20. A brain written from a company's website cites that
# company's surfaces on every second line, and English overloads "used to".
PAGE_HISTORY_PURPOSE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+used\s+to\b", re.I)
PAGE_HISTORY_THEIRS = re.compile(
    r"\bthe\s+[A-Z][\w-]*(?:\s+[A-Z][\w-]*)*\s+"
    r"(?:page|table|file|section|line|row|column|list|document|entry|field|paragraph|block)\b")


def _page_history_probe(line):
    """The line as the three patterns should see it.

    `used to` meaning FOR THE PURPOSE OF is not `used to` meaning ONCE DID, and
    `the Plans page` is somebody else's page, not this one. Both are blanked here so
    the three-pattern test never sees them, and everything else reaches it unchanged.
    """
    probe = PAGE_HISTORY_PURPOSE.sub(" serve ", line)
    return PAGE_HISTORY_THEIRS.sub(" their surface ", probe)


def check_page_history(docs):
    """Check 30. A durable page narrating its own edits, per knowledge-format section 7."""
    findings = []
    for doc in docs:
        if not in_page_history_scope(doc.rel):
            continue
        for number, line in enumerate(doc.text.splitlines(), start=1):
            if line.lstrip().startswith("<!--"):
                continue
            for why, pattern in PAGE_HISTORY_STAMPS:
                if pattern.search(line):
                    findings.append((doc.rel, number, f"the page carries {why}"))
                    break
            else:
                probe = _page_history_probe(line)
                if (PAGE_HISTORY_SELF.search(probe)
                        and PAGE_HISTORY_PAST.search(probe)
                        and PAGE_HISTORY_WHEN.search(probe)):
                    findings.append((doc.rel, number,
                                     "the page narrates what it used to say: state what is "
                                     "true now and let the era travel in the ground `source:`"))
    return findings


def check_hard_wrap(docs):
    """Check 19. A paragraph is one line, so the editor never breaks it twice."""
    findings = []
    for doc in docs:
        if not doc.rel.startswith(WRAP_SCOPE):
            continue
        if any(part in doc.rel for part in WRAP_EXEMPT) \
                or is_imported_archive(doc.rel.split("/")):
            continue
        for number in wrapped_pairs(doc.text):
            findings.append((doc.rel, number,
                             "paragraph wrapped across lines, join it into one"))
    return findings


def allowed_tags():
    """The leaves of taxonomy.yaml. A root key groups leaves and is never a tag."""
    path = REPO_ROOT / "taxonomy.yaml"
    if not path.exists():
        return None
    return set(re.findall(r"^\s+-\s+(\S+)", path.read_text(encoding="utf-8"), re.M))


def check_tags(docs):
    """Check 7. taxonomy.yaml calls itself a closed set, so the set is enforced.

    Skills are exempt: `tags` is not part of the SKILL.md frontmatter shape.
    """
    allowed = allowed_tags()
    if allowed is None:
        return [("taxonomy.yaml", 0, "missing, the tag vocabulary cannot be checked")]
    findings = []
    for doc in docs:
        if doc.is_skill:
            continue
        entry = doc.keys.get("tags")
        if entry is None:
            continue  # already reported by check_frontmatter
        raw, offset = entry
        line = doc.frontmatter_line + offset
        inner = re.match(r"\s*\[(.*)\]\s*$", raw)
        if not inner:
            findings.append((doc.rel, line, "tags is not an inline list"))
            continue
        for tag in [t.strip().strip("'\"") for t in inner.group(1).split(",") if t.strip()]:
            if tag not in allowed:
                findings.append((doc.rel, line, f"tag not in taxonomy.yaml: {tag}"))
    return findings


# knowledge-format.md section 3, the eight families and what each one may carry.
# The two shapes above answer "is a key present"; this answers "is this key legal
# HERE, and is this value legal for THIS family". A schema that admits any value
# for any document is a naming convention, not a contract.
#
# Written 2026-08-15 after a family appeared on disk with ten undeclared keys:
# 78 call summaries carrying type, date, participants, subject, outcome, source,
# pitch-delivered, stage, stage-observed and sub-case, none of them in any schema.
# The check exists so the NEXT family cannot arrive the same way.
KNOWLEDGE_STATUS = ("emergent", "validated", "canonical", "superseded")
SCOPES = ("personal", "team", "department", "company", "restricted")

PROFILES = {
    "skill": {
        "required": SKILL_KEYS,
        "optional": ("feeds_into", "version", "last_updated", "model", "audience"),
        "status": ("draft", "active", "deprecated"),
    },
    "call-summary": {
        # Cut 2026-08-19 from seven required keys to four, following the rule change
        # in knowledge-format.md section 3. `subject` was `/` on 112 files of 112,
        # `outcome` and `pitch-delivered` on 78, `pitch-verdict` absent or `/` on 90.
        # Frontmatter carries permanent identity and the axes somebody filters on,
        # never the measurement of a phase: the judgment fields moved into the body,
        # under the `## Outcome` section that all 112 files already carry.
        # `schema-version` added 2026-09-05 with the cell rebuild and REQUIRED: it is
        # the era marker, 1 for everything written before that date and 2 for what the
        # cells produce. Without it a cross-call read cannot tell a field absent because
        # nobody looked from one absent because the schema had no place for it.
        "required": KNOWLEDGE_KEYS + ("type", "date", "participants", "source", "schema-version"),
        # pitch-verdict and pitch-stake are optional and travel together: they exist only
        # when the cell opened the scorecard. Requiring either would force `/` onto every
        # call carrying no pitch, and `/` means "we looked and there is nothing" rather
        # than "the question does not apply here".
        # `subcase` replaced `stage` on 2026-09-05 and is the second axis on EVERY type,
        # its vocabulary living in the cell schemas of process-call rather than here.
        # `stage` stays allowed because 123 summaries at schema-version 1 carry it and
        # evidence is not rewritten.
        "optional": ("account", "subcase", "stage", "pitch-verdict", "pitch-stake", "id", "mirrors"),
        "status": KNOWLEDGE_STATUS,
    },
    "door": {
        "required": KNOWLEDGE_KEYS + ("marker",),
        "optional": ("mirrors",),
        "status": KNOWLEDGE_STATUS,
    },
    "rule": {
        "required": KNOWLEDGE_KEYS,
        # paths absent means always-on, which naming-and-paths and
        # security-baseline both are by declaration.
        "optional": ("paths", "expires", "authority"),
        "status": KNOWLEDGE_STATUS,
    },
    "decision": {
        "required": KNOWLEDGE_KEYS,
        "optional": ("id",),
        "status": ("proposed", "active", "superseded", "expired", "rejected",
                   "needs-review"),
    },
    # A published post is not legacy: nothing supersedes it, the same test that keeps
    # call summaries out of legacy/. The four required keys are the axes somebody
    # filters on, "same pillar across months" and "same format across pillars", which
    # is the job `stage` does for a call summary. `series` is optional and `none` is
    # never written, because absence is the statement. `visual` is not here: it
    # describes an image, nobody filters on it, and it belongs in the body.
    # Added 2026-08-20 with the import of 66 posts. Rule in knowledge-format.md §3.
    "post": {
        "required": KNOWLEDGE_KEYS + ("date", "pillar", "subtopic", "format"),
        "optional": ("series", "id", "mirrors"),
        "status": ("draft", "scheduled", "published"),
    },
    "knowledge": {
        "required": KNOWLEDGE_KEYS,
        "optional": ("id", "mirrors", "marker", "paths", "expires", "authority"),
        "status": KNOWLEDGE_STATUS,
    },
}
MARKERS = ("CANONICAL", "ARCHIVED")


def family_of(rel, name):
    """The family is read from the PATH, the same way the write regime is."""
    parts = rel.split("/")
    if name == "SKILL.md" and rel.startswith(".claude/skills/"):
        return "skill"
    if rel.startswith(".claude/rules/"):
        return "rule"
    # An index is never a member of the family it catalogs. `07-memory/decisions/index.md`
    # is not a decision and `09-sources/call-summaries/index.md` owes no `participants`:
    # both are generated navigation, the same way a `_TEMPLATE/README.md` is a shape to
    # copy and therefore not a door. Added 2026-08-19 with the folder indexes, which is
    # the first time a family folder contained a document that was not of its family.
    if name == "index.md":
        return "knowledge"
    if rel.startswith("07-memory/decisions/"):
        return "decision"
    if rel.startswith("09-sources/call-summaries/"):
        return "call-summary"
    # A published post on the desk. The desk lost its operator segment on 2026-09-10,
    # so the shape is one level shorter and the match starts at parts[1].
    if parts[0] == "12-workspace" and parts[1:5] == ["01-workstreams", "content", "02-artifacts", "posts"]:
        return "post"
    # A door file is the entrance to a REAL folder. A _TEMPLATE/ is a shape to
    # copy, not a folder anyone navigates, so its README is not a door.
    if name in ("CLAUDE.md", "README.md") and rel != "CLAUDE.md" \
            and not any(part.startswith("_") for part in parts[:-1]):
        return "door"
    return "knowledge"


# banned-formulas.md sections 2 and 3, pass A and pass B. R13 is absent on purpose:
# the em-dash ban is repo-wide and `check_em_dashes` already walks it, so porting it
# here would report every hit twice.
BANNED_REGEX = [
    ("R1", "not-x-but-y", r"\bnot (just |only )?[^,.]{2,40}, but\b", "fail"),
    ("R2", "not-about-x", r"\bit'?s not about\b[^.]{0,60}\bit'?s about\b", "fail"),
    ("R3", "most-opener",
     r"\b(most|almost every|nobody|everyone|few) (people|companies|founders|teams|reps|"
     r"leaders|orgs|businesses|marketers|sellers)\b", "fail"),
    ("R4", "its-actually", r"\bit'?s actually\b", "fail"),
    ("R5", "not-only-but", r"\bnot only\b[^.]{0,80}\bbut\b", "fail"),
    ("R6", "staccato-verbs", r"(?m)^([A-Z][a-z]+)\. ([A-Z][a-z]+)\. ([A-Z][a-z]+)\.", "flag"),
    ("R7", "triple-beat", r"(?m)^(The [A-Za-z]+\. ){2}The [A-Za-z]+\.", "flag"),
    ("R8", "narrating-participle",
     r",\s+(highlighting|underscoring|reflecting|emphasizing|showcasing|symbolizing|"
     r"illustrating|demonstrating|signaling)\b", "fail"),
    ("R9", "participle-pileup", r",\s+\w+ing\b[^.]*,\s+\w+ing\b[^.]*,\s+\w+ing\b", "flag"),
    ("R10", "false-range", r"\bfrom \w+ to \w+\b", "flag"),
    ("R11", "conjunction-opener", r"(?m)^(And|But)\b", "flag"),
    ("R12", "standalone-because", r"(?m)^Because\b[^.]*\.", "flag"),
    ("R14", "ai-vocab-core",
     r"\b(delve|delves|delving|tapestry|interplay|intricacies|nuanced?|multifaceted|paradigm|"
     r"synergy|pivotal|crucial|vibrant|intricate|profound|compelling|poignant|evocative|"
     r"palpable|robust|holistic|cutting-edge|game-changing|transformative|seamlessly|"
     r"effortlessly|foster|fostering|garner|garnered|underscore|spearhead)\b", "fail"),
    ("R15", "filler-transition",
     r"\b(here'?s the thing|the truth is|spoiler alert|plot twist|let that sink in|"
     r"read that again|hot take|unpopular opinion)\b", "fail"),
    ("R16", "engagement-bait",
     r"\b(agree or disagree|am I wrong|tag someone|drop a|share if this resonated|"
     r"I said what I said)\b", "fail"),
]
# R6, R7, R11 and R12 key on a sentence-initial CAPITAL, so they are case-SENSITIVE.
# Folding them made R11 fire on every list continuation starting with "and", measured
# 2026-08-29 on the first run of this check.
BANNED_CASE_SENSITIVE = ("R6", "R7", "R11", "R12")
BANNED_RX = [(i, n, re.compile(p, 0 if i in BANNED_CASE_SENSITIVE else re.IGNORECASE), s)
             for i, n, p, s in BANNED_REGEX]

# Pass B, the ten phrase clusters. 3.1 is fail, the rest fall under the accumulation
# threshold. Matched whole-word, case-insensitive, verbatim from the rule.
BANNED_PHRASES = {
    # 3.1 splits in two, and the rule itself is what splits it. Half its entries carry a
    # QUALIFIER in parentheses (landscape figurative, ecosystem filler, navigate
    # emotions/challenges, unpack ideas, streamline unless a specific technical action),
    # which is a judgment no regex reaches: "navigate the stack" is the word doing work.
    # Those are `flag` and fall under the accumulation threshold. The unqualified ones
    # are banned outright and stay `fail`. Split 2026-08-29 after the first run put
    # "navigate" and "ecosystem" in the same severity as "showcase".
    "3.1 ai-vocabulary": ("fail", (
        "showcase", "leverage", "harness", "vital", "seemingly", "arguably", "notably",
        "importantly", "ultimately", "fundamentally", "inherently", "undeniably",
        "understandably")),
    "3.1 ai-vocabulary, qualified": ("flag", (
        "landscape", "dynamics", "ecosystem", "navigate", "unpack")),
    "3.2 promotional": ("flag", (
        "in the heart of", "boasts", "stunning", "breathtaking", "rich tapestry of",
        "bustling", "state-of-the-art", "best-in-class", "world-class", "next-level",
        "supercharge", "turbocharge", "skyrocket")),
    "3.3 legacy puffery": ("flag", (
        "stands as a testament to", "serves as a reminder of", "a testament to",
        "enduring legacy", "indelible mark", "deeply rooted", "steadfast dedication",
        "plays a vital role", "of paramount importance", "cannot be overstated",
        "at the end of the day", "when all is said and done", "make no mistake",
        "the bottom line is")),
    "3.4 vague intensity": ("flag", (
        "visceral", "primal", "bone-deep", "groundbreaking", "revolutionary",
        "mind-blowing", "eye-opening", "jaw-dropping")),
    "3.5 hollow process": ("flag", (
        "circle back", "move the needle", "low-hanging fruit", "table stakes",
        "double down on", "the reality is", "let me be honest",
        "stop me if you've heard this one")),
    "3.6 filler transition": ("flag", (
        "here's what most people miss", "here's what nobody talks about", "I'll wait",
        "think about that for a second", "but here's where it gets interesting")),
    "3.7 engagement bait": ("flag", (
        "this might ruffle some feathers", "comment below")),
    "3.8 linkedin cliche": ("flag", (
        "I'm excited to announce", "thrilled to share", "humbled and grateful",
        "beyond grateful", "it's been a journey", "the grind never stops", "level up",
        "crushing it", "killing it", "lessons learned", "fail fast",
        "move fast and break things", "growth mindset")),
    "3.9 competence performance": ("flag", (
        "surgical precision", "with practiced ease", "seamless", "effortless",
        "flawless execution", "well-oiled machine", "like clockwork", "fine-tuned")),
    "3.10 metaphor defaults": ("flag", (
        "silver bullet", "secret sauce", "the missing piece")),
}
# NOT machine-checked, and the rule is what says so. These entries carry an "unless"
# or an "allowed only", which names the legitimate use rather than the bad one:
# `flywheel (unless documented compounding mechanism)`, `playbook (unless actual
# document)`, `engine (allowed only for specific product architecture)`,
# `nestled (unless literal)`, `battle-tested (unless actual test with documented
# results)`, `streamline (unless specific technical action)`, `disruptive (unless
# market disruption with evidence)`. Whether the exception holds is a judgment, which
# is pass C of the rule and not pass A or B. Ruled by the operator 2026-08-29 on flywheel and
# playbook, both of which describe real mechanisms in our own documents. A parenthesis
# that names the BAD use instead, `landscape (figurative)`, `ecosystem (filler)`,
# stays machine-checked at `flag`, because there the default reading is the banned one.
# `north star` joined them on 2026-08-29 by gaining the qualifier it lacked, since it is
# the OKR artifact here: a section of its own in 10-data/objectives.md, a heading in
# company memory, and the north star deliverable of a strategy session.
BANNED_JUDGMENT_ONLY = ("flywheel", "playbook", "engine", "nestled", "battle-tested",
                        "streamline", "disruptive", "north star")

# `deep dive (verb)` is the rule's entry, and the parenthesis names the BAD use, so it stays
# machine-checked, on the verb alone. Matched as a bare phrase it hit the noun, and a client
# that sells a product whose name holds "Deep Dive" crossed the density threshold on every
# page naming it: measured 2026-10-07 on a client onboarding. The verb is read three ways:
# inflected, after a subject, a modal or `to`, or before `into` with no determiner in front.
# The phrase itself is matched lowercase or sentence-case, never title-case, because a
# product name is written "Deep Dive" and a verb never is.
DEEP_DIVE_DETERMINERS = ("a", "an", "the", "this", "that", "our", "your", "their", "its",
                         "his", "her", "my", "one", "each", "every", "another")
BANNED_PHRASE_PATTERNS = {
    "3.5 hollow process": (
        r"(?-i:[Dd]eep[- ](?:div(?:ing|ed)|dove))",
        r"(?:to|let's|let us|we|i|you|they|will|can|could|should|would|must|might)\s+"
        r"(?-i:deep[- ]dives?)",
        "".join(rf"(?<!\b{d} )" for d in DEEP_DIVE_DETERMINERS)
        + r"(?-i:[Dd]eep[- ]dives?)\s+into",
    ),
}

BANNED_PHRASE_RX = [
    (cluster, sev, re.compile(
        r"\b" + r"\b|\b".join([re.escape(w) for w in words]
                               + list(BANNED_PHRASE_PATTERNS.get(cluster, ()))) + r"\b",
        re.IGNORECASE))
    for cluster, (sev, words) in BANNED_PHRASES.items()
]

# The rule's own `paths:`, minus `09-sources/` which it never claimed: a transcript is
# verbatim evidence and is never rewritten for style.
BANNED_SCOPE = ("01-foundations/", "02-wiki/", "03-entities/", "05-projects/",
                "06-learning/", "07-memory/", "12-workspace/")
# Where a hit does not ship. Elsewhere in scope the same hit is reported only when the
# file crosses the accumulation threshold the rule sets in section 1.
BANNED_FAIL_TIERS = ("01-foundations/", "02-wiki/", "03-entities/", "content/02-artifacts/")
BANNED_THRESHOLD = 2
# The rule's own threshold, "more than 2 flagged sentences in one piece", was written for
# a LinkedIn post of a few hundred words. Applied as an absolute count to an 18,000-word
# canvas it is nonsense: measured 2026-08-29, that canvas carries 24 hits at 1.3 per
# thousand words while a 700-word brief carries 3 at 4.3, and the short one is the dirtier
# piece. So the count is kept AND corrected for length. Both conditions must hold.
BANNED_DENSITY = 3.0  # hits per 1000 words
# The rule file quotes every pattern it bans, and an APPLY block quotes whole rules.
BANNED_EXEMPT_FILES = (".claude/rules/banned-formulas.md",)
# `{project}/01-research/` holds material gathered from OUTSIDE, competitor positioning
# and vendor copy quoted so it can be read. It is the same species as `09-sources/`,
# which the rule excludes for the same reason: evidence is never rewritten for style.
# Measured 2026-08-29, it was 34 of the first 91 findings and every one was somebody
# else's marketing being reported accurately.
# `{project}/03-execution/episodes/{ep}/research/` is the same species one level down,
# added 2026-09-06 with a project restructure: the episode-first tree dissolved the
# path segment this exemption was keyed on, and the evidence did not change when it moved.
BANNED_EXEMPT_SEGMENTS = ("/01-research/", "/research/")

_FENCE = re.compile(r"(?m)^(?P<indent> *)(?P<ticks>`{3,}|~{3,}).*$")


def mask_prose(text, quotations=True):
    """Blank out everything that is not our own prose, keeping every offset.

    Five regions are not copy and must not be scanned: frontmatter, fenced code
    (which is also how an APPLY block carries a whole quoted rule), indented code,
    inline backticks, HTML comments (ground lives there), and blockquote lines,
    which carry somebody else's words verbatim and are never ours to rewrite.
    """
    chars = list(text)

    def blank(start, end):
        for i in range(start, min(end, len(chars))):
            if chars[i] != "\n":
                chars[i] = " "

    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            blank(0, end + 4)
    for m in re.finditer(r"<!--.*?-->", text, re.DOTALL):
        blank(m.start(), m.end())
    fences = list(_FENCE.finditer(text))
    i = 0
    while i < len(fences):
        opener = fences[i]
        marker = opener.group("ticks")[0]
        for j in range(i + 1, len(fences)):
            closer = fences[j]
            if closer.group("ticks")[0] == marker and \
                    len(closer.group("ticks")) >= len(opener.group("ticks")):
                blank(opener.start(), closer.end())
                i = j
                break
        else:
            blank(opener.start(), len(text))
            break
        i += 1
    masked = "".join(chars)
    for m in re.finditer(r"`[^`\n]+`", masked):
        blank(m.start(), m.end())
    for m in re.finditer(r"(?m)^(?: {4,}|\t).*$", masked):
        blank(m.start(), m.end())
    for m in re.finditer(r"(?m)^ *> .*$", masked):
        blank(m.start(), m.end())
    # Sixth region, an inline QUOTATION, and it is the blockquote rule above in its other
    # shape. A person page carries its evidence as `- Commented on our post: "..."` rather
    # than as a `>` block, because the quote sits inside the sentence that grounds it.
    # Added 2026-08-29 after the people layer went from 17 pages to 695 and reported 95
    # findings of which zero were on a sentence we wrote: R3 most-opener alone was 47, and
    # "Most people" is how LinkedIn commenters write. Two rules in force require the quote
    # to be there, the notability gate in 03-entities/people/README.md ("a quote is worth
    # more than a characterisation") and weight rule 4 of knowledge-format.md, so the fix
    # cannot be to stop quoting.
    # Scoped THREE ways, and each one is what keeps the hole small. A PAIR of double
    # quotes on ONE line, so an unclosed quote masks nothing. Our own prose around the
    # quote stays fully checked, which is not cosmetic: it caught two REAL findings on the
    # same run that a folder-level exemption would have missed. And at least four words
    # inside, so a SCARE QUOTE is still read: `The "interplay" here` cannot evade the
    # check by putting one banned word between quotes, while a real quotation of somebody
    # else's sentence is longer than that by construction.
    if quotations:
        # Pair the marks POSITIONALLY, first with second, third with fourth, and apply the
        # word floor to each pair on its own. A scan that walks left to right and skips a
        # pair under the floor resumes AFTER that pair's opening mark, so it then pairs a
        # closing mark with the next opening one and every span on the line is inverted:
        # the real quotations read as ours and the prose between them is masked. Found
        # 2026-08-31 on a line carrying a three-word scare quote followed by two real
        # ones. Third occurrence of the pairing defect in this function, after the `\s`
        # newline bug of 2026-08-30, and the reason it is positional now.
        line_start = 0
        for line in masked.split("\n"):
            marks = [i for i, ch in enumerate(line) if ch == '"']
            for a, b in zip(marks[::2], marks[1::2]):
                if len(line[a + 1:b].split()) >= 4:
                    blank(line_start + a, line_start + b + 1)
            line_start += len(line) + 1
    return "".join(chars)


def check_banned_formulas(docs):
    """Check 18. banned-formulas.md passes A and B, which the rule has always
    declared as `brain-lint` while only R13 actually ran.

    Severity is by tier and not flat. A hit in a layer that DEFINES or PUBLISHES
    does not ship and is reported per hit. Everywhere else in the rule's scope the
    same hit is reported once per file, and only past the accumulation threshold
    the rule itself sets: no single banned element makes copy bad, repetition does.
    """
    findings = []
    for doc in docs:
        rel = doc.rel
        if rel in BANNED_EXEMPT_FILES or is_imported_archive(rel.split("/")) \
                or any(seg in rel for seg in BANNED_EXEMPT_SEGMENTS):
            continue
        # A generated catalog repeats other files' `description` values, so a hit here is
        # the same hit reported twice, and reindex.py would write it straight back.
        if doc.path.name == "index.md":
            continue
        # A PUBLISHED post is a record of what actually went out and cannot be rewritten,
        # which is the same reason `09-sources/` is out of scope. `draft` and `scheduled`
        # are checked, because those can still change, and that is where this rule was
        # supposed to bite in the first place. The lifecycle is the one the `post` family
        # already declares in knowledge-format.md section 3.
        if doc.keys.get("status", ("", 0))[0].strip().strip('"\'') == "published":
            continue
        if not any(rel.startswith(root) for root in BANNED_SCOPE):
            continue
        prose = mask_prose(doc.text)
        # The DENOMINATOR keeps the quotations in. Masking them changes what is READ, and
        # it must not also change what the accumulation threshold is measured against: a
        # page that quotes heavily would otherwise look denser in its own copy and cross
        # the threshold on findings it already had. Two unrelated files did exactly that
        # when the quotation region shipped on 2026-08-29, which is how this line exists.
        countable = mask_prose(doc.text, quotations=False)
        hard = any(tier in rel for tier in BANNED_FAIL_TIERS)
        hits = []
        for rid, name, rx, sev in BANNED_RX:
            for m in rx.finditer(prose):
                hits.append((m.start(), rid, name, sev, m.group(0).strip()))
        for cluster, sev, rx in BANNED_PHRASE_RX:
            for m in rx.finditer(prose):
                hits.append((m.start(), cluster, "", sev, m.group(0).strip()))
        if not hits:
            continue
        words = max(1, len(countable.split()))

        def density(subset):
            return len(subset) / words * 1000

        if hard:
            for offset, rid, name, sev, hit in sorted(hits):
                if sev != "fail":
                    continue
                findings.append((rel, doc.text[:offset].count("\n") + 1,
                                 f"banned formula {rid} {name}".rstrip()
                                 + f": {hit!r}"))
            soft = [h for h in hits if h[3] == "flag"]
            if len(soft) > BANNED_THRESHOLD and density(soft) > BANNED_DENSITY:
                findings.append((rel, doc.text[:sorted(soft)[0][0]].count("\n") + 1,
                                 f"{len(soft)} flag-level banned patterns, "
                                 f"{density(soft):.1f} per 1000 words"))
        elif len(hits) > BANNED_THRESHOLD and density(hits) > BANNED_DENSITY:
            worst = sorted(hits)[0]
            findings.append((rel, doc.text[:worst[0]].count("\n") + 1,
                             f"{len(hits)} banned patterns, {density(hits):.1f} per 1000 "
                             f"words, first is {worst[1]} {worst[4]!r}"))
    return findings


def check_audience(docs):
    """Check 17. A deliverable-producing skill declares who reads it.

    knowledge-format.md section 4 already requires verification of any fact below
    0.9 in an EXTERNAL deliverable. Nothing said which skills produce one, so that
    rule could never fire. This reads the declared `outcome` path and makes it fire.
    """
    findings = []
    for doc in docs:
        if not doc.is_skill or doc.frontmatter is None:
            continue
        outcome_raw, outcome_offset = doc.keys.get("outcome", ("", 0))
        outcome = outcome_raw.strip().strip('"\'')
        deliverable = any(marker in outcome for marker in DELIVERABLE_PATHS)
        if "audience" in doc.keys:
            raw, offset = doc.keys["audience"]
            value = raw.strip().strip('"\'')
            if value and value not in AUDIENCE_VALUES:
                findings.append((doc.rel, doc.frontmatter_line + offset,
                                 f"audience={value} is not legal, expected one of "
                                 f"{', '.join(AUDIENCE_VALUES)}"))
        elif deliverable:
            findings.append((doc.rel, doc.frontmatter_line + outcome_offset,
                             "outcome is a deliverable, so audience is required "
                             f"({', '.join(v for v in AUDIENCE_VALUES if v != 'internal')})"))
    return findings


def check_frontmatter_profile(docs):
    """Check 11. Legal keys and legal values, per document family."""
    findings = []
    for doc in docs:
        if doc.frontmatter is None:
            continue  # already reported by check_frontmatter
        family = family_of(doc.rel, doc.path.name)
        profile = PROFILES[family]
        allowed = set(profile["required"]) | set(profile["optional"])
        # The two base shapes are covered by check 1. What only a family knows is
        # its own extra required keys: a call summary without `pitch-delivered`
        # cannot answer the question the family exists to answer.
        extra_required = [k for k in profile["required"]
                          if k not in KNOWLEDGE_KEYS and k not in SKILL_KEYS]
        missing = [k for k in extra_required if k not in doc.keys]
        if missing:
            findings.append((doc.rel, doc.frontmatter_line,
                             f"family requires: {', '.join(missing)}"))
        for key, (_raw, offset) in sorted(doc.keys.items(), key=lambda kv: kv[1][1]):
            if key not in allowed:
                findings.append((doc.rel, doc.frontmatter_line + offset,
                                 f"key not declared for this family: {key}"))
        for field, legal in (("status", profile["status"]),
                             ("scope", SCOPES if not doc.is_skill else None),
                             ("tier", ("infrastructure", "shared", "personal") if doc.is_skill else None),
                             ("validation", ("verifiable", "outcome-anchored") if doc.is_skill else None),
                             ("marker", MARKERS)):
            if legal is None or field not in doc.keys:
                continue
            raw, offset = doc.keys[field]
            value = raw.strip().strip('"\'')
            if value and value not in legal:
                findings.append((doc.rel, doc.frontmatter_line + offset,
                                 f"{field}={value} is not legal here, expected one of {', '.join(legal)}"))
        if family == "skill":
            for key in SKILL_PROSE_KEYS:
                if key in doc.keys and not DOUBLE_QUOTED.match(doc.keys[key][0]):
                    findings.append((doc.rel, doc.frontmatter_line + doc.keys[key][1],
                                     f"not a double-quoted scalar: {key}"))
    return findings


def check_retired_fields(docs):
    """Check 10. A retired field is drift wearing the shape of a contract.

    Two properties keep this from becoming noise, and both were found by running
    the naive version first on 2026-08-15.

    Scoped PER SHAPE. `scope` is mandatory on a knowledge page and retired on a
    skill, where `tier` carries the same axis. A flat repo-wide list would flag
    every page in the repo for the field the repo requires.

    FRONTMATTER ONLY, which comes free from reading `doc.keys`: that mapping is
    built from the frontmatter block alone and skips indented lines. A real file
    depends on it. `03-entities/org/_TEMPLATE/{slug}.md` writes
    `domain: <example.com>` in an indented Identity-anchors block, where it means
    a web domain and not the retired taxonomy key. It is legitimate, and a check
    matching the string anywhere kills it.
    """
    findings = []
    for doc in docs:
        retired = RETIRED_SKILL_KEYS if doc.is_skill else RETIRED_KNOWLEDGE_KEYS
        shape = "skill" if doc.is_skill else "knowledge"
        for key in retired:
            entry = doc.keys.get(key)
            if entry is None:
                continue
            _raw, offset = entry
            use = RETIRED_REPLACEMENT.get(key, "nothing")
            findings.append((doc.rel, doc.frontmatter_line + offset,
                             f"retired on a {shape} doc: {key}, use {use}"))
    return findings


# knowledge-format.md §4. The five mandatory fields, the conditional five, and the
# closed vocabularies. This check reads only the SHAPE: it never decides which
# claim should carry ground, which is the half §4 says cannot ship until a
# producer exists. A placeholder is legal on purpose, `YYYY-MM-DD` for a date and
# `<anything>` for a value, so a _TEMPLATE keeps showing the shape without lying
# about a value.
# A page whose every claim comes from one source at one moment declares its ground ONCE,
# after the H1, and a block then carries only what DIFFERS. Ruled 2026-09-20 on the
# client onboarding run: the five-field marker repeated above every section is the
# regime the operator called unreadable, and the rule already had the idea, applied to
# the conditional fields only.
GROUND_DEFAULT_RE = re.compile(r"<!--\s*ground-default\s*:(.*?)-->", re.S)
GROUND_RE = re.compile(r"<!--\s*(observed|status|trust|weight|source|valid_at|review_by|author|scope|owner)\s*:(.*?)-->", re.S)
GROUND_MANDATORY = ("observed", "status", "trust", "weight", "source")
GROUND_CONDITIONAL = ("valid_at", "review_by", "author", "scope", "owner")
GROUND_STATUS = ("active", "superseded", "contested")
GROUND_TRUST = ("candidate", "trusted")
GROUND_WEIGHTS = ("1.0", "0.9", "0.75", "0.55")
GROUND_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
GROUND_PLACEHOLDER = re.compile(r"^(YYYY-MM-DD|<.*>)$")


def _ground_fields(raw):
    """Parse `k: v | k: v` into an ordered dict. Splits on the FIRST colon only,
    because a source pointer is `aircall:call_84213#m12` and splitting on every
    colon would cut it in half."""
    out = {}
    for part in raw.split("|"):
        part = part.strip()
        if not part:
            continue
        key, sep, value = part.partition(":")
        out[key.strip()] = value.strip() if sep else None
    return out


def _ground_indented(text, start):
    """True when the match sits in an indented code block, so it is an EXAMPLE.

    A real marker sits at column 0 above the claim it covers. The rule file and the
    proposal that introduced `ground-default` both show it inside a four-space block,
    and a check that reads raw text sees an example and a declaration as the same
    string. Found 2026-09-20, the day the check learned the field.
    """
    bol = text.rfind("\n", 0, start) + 1
    return text[bol:start].startswith(("    ", "\t"))


def _ground_default(doc):
    """The page-level ground, when the page declares one. Returns (fields, line, error)."""
    hits = [m for m in GROUND_DEFAULT_RE.finditer(doc.text)
            if not _ground_indented(doc.text, m.start())]
    if not hits:
        return {}, None, None
    m = hits[0]
    line = doc.text.count("\n", 0, m.start()) + 1
    if len(hits) > 1:
        return _ground_fields(m.group(1)), line, "a page declares `ground-default` once, and this page declares it more than once"
    head = doc.text.find("\n## ")
    if head != -1 and m.start() > head:
        return _ground_fields(m.group(1)), line, "`ground-default` sits below the first heading: it is the page default, so it goes above them all"
    return _ground_fields(m.group(1)), line, None


def check_ground(docs):
    """Check 12. A ground comment is well formed, or it is not provenance.

    Five fields mandatory, five conditional, three closed vocabularies. The
    weight has to sit ON the provenance chain: a number off the chain looks
    like provenance and encodes nothing, which is worse than a blank.
    """
    findings = []
    for doc in docs:
        default, default_line, default_error = _ground_default(doc)
        if default_error:
            findings.append((doc.rel, default_line, default_error))
        if default:
            for key in GROUND_MANDATORY:
                if key not in default:
                    findings.append((doc.rel, default_line, f"`ground-default` is missing `{key}`: it stands in for every block that omits one"))
        for m in GROUND_RE.finditer(doc.text):
            if _ground_indented(doc.text, m.start()):
                continue
            line = doc.text.count("\n", 0, m.start()) + 1
            fields = _ground_fields(m.group(1) + ":" + m.group(2))
            for key in GROUND_MANDATORY:
                if key not in fields and key not in default:
                    findings.append((doc.rel, line, f"ground is missing `{key}`"))
            for key in fields:
                if key not in GROUND_MANDATORY and key not in GROUND_CONDITIONAL:
                    findings.append((doc.rel, line, f"ground carries an unknown field `{key}`"))
            for key, allowed in (("status", GROUND_STATUS), ("trust", GROUND_TRUST),
                                 ("weight", GROUND_WEIGHTS)):
                value = fields.get(key)
                if value is None or GROUND_PLACEHOLDER.match(value):
                    continue
                if value not in allowed:
                    findings.append((doc.rel, line,
                                     f"ground `{key}: {value}` is not one of {', '.join(allowed)}"))
            for key in ("observed", "valid_at", "review_by"):
                value = fields.get(key)
                if value is None or GROUND_PLACEHOLDER.match(value):
                    continue
                if not GROUND_DATE.match(value):
                    findings.append((doc.rel, line, f"ground `{key}: {value}` is not an ISO date"))
            source = fields.get("source")
            if source is not None and not source and "source" in fields:
                findings.append((doc.rel, line, "ground `source` is empty"))
    return findings


# 08-inbox/CLAUDE.md: a decided proposal moves to archive/{queue}/ in the same
# write that marks it. The rule shipped day 0 and nothing walked it, so on
# 2026-08-15 two proposals were marked [APPLIED] and left in the queue, which is
# the surface read as "what is still waiting for me".
INBOX_QUEUES = ("knowledge", "skills", "policy", "structural")
INBOX_TERMINAL = ("APPLIED", "REJECTED")
# The marker is read from a HEADING of any depth or from a Status/Type line, with an
# optional backtick, because those are the three shapes the queue actually uses. `^##`
# alone read only the first, and four applied proposals sat in `08-inbox/policy/`
# unflagged from 2026-08-28 to 2026-08-30, three of them carrying `APPLY` blocks that
# would have put a superseded rule back. Found by the renumber of 2026-08-30, not by
# this check.
#
# It stays anchored to a heading or a Status line rather than matching `[APPLIED]`
# anywhere, and the difference is load-bearing: these files QUOTE the marker vocabulary
# while explaining the routes into a change, so a bare match would read a rule's own
# prose as that rule's state. Same defect class as the mention-versus-target bug in
# bash-safety.sh, and it is why the second capture on a Status line is ignored too.
INBOX_MARKER = re.compile(
    r"(?m)^\s*(?:#{1,6}\s*`?|\*\*(?:Status|Type):\*\*\s*`?)\[([A-Z]+)")


def check_inbox_archived(docs):
    """Check 13. A decided proposal has left the queue.

    Flags only when EVERY marker in the file is terminal. A proposal file holding
    one applied row and one still open has to stay where the open row is read.
    """
    findings = []
    for doc in docs:
        parts = doc.rel.split("/")
        if len(parts) != 3 or parts[0] != "08-inbox" or parts[1] not in INBOX_QUEUES:
            continue
        markers = INBOX_MARKER.findall(doc.text)
        if not markers or not all(m in INBOX_TERMINAL for m in markers):
            continue
        state = ", ".join(sorted(set(markers)))
        findings.append((doc.rel, 1,
                         f"decided ({state}) and still in the queue, "
                         f"move it to 08-inbox/archive/{parts[1]}/"))
    return findings


MIRROR_HASH = re.compile(r"^\s+hash:\s*(\S+)\s*$")
MIRROR_WRAPPER = re.compile(r"\A\s*<!--.*?-->", re.S)


def mirror_payload(body):
    """The half of a mirrored file that is actually a copy of the surface.

    A verbatim mirror opens with a repo-side wrapper comment saying what the file is,
    where the canvas lives and that it must never be edited here. That comment is OURS:
    it is not on the canvas, the canvas has never seen it, and editing it changes
    nothing about whether the copy is still a copy.

    Hashing it anyway made `mirror-fresh` fire on repo-side prose. Found 2026-08-29,
    when a path sweep rewrote a wiki-link inside three of those wrappers: the check
    reported drift on three canvases whose content had not moved a byte. A drift
    detector that cannot tell our own note from the copied text is one people learn
    to re-hash past, and a laundered hash is a lie the check can never catch again.

    So the hash covers the payload: the body with a LEADING comment block removed. A
    comment anywhere else stays in, because only the opening one is the wrapper.
    """
    return MIRROR_WRAPPER.sub("", body, count=1)
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def check_mirror_fresh(docs, repo=None):
    """Check 15. A mirrored document still matches the surface it copies.

    `mirrors:` carries a SHA-256 of the BODY, and that hash is the only thing that
    proves the copy is still a copy. Edit the body without re-hashing and the file
    silently stops being evidence of anything, which is worse than having no mirror:
    a stale hash reads exactly like a fresh one.

    The hash covers the PAYLOAD: everything below the frontmatter, minus the leading
    wrapper comment, which is repo-side and was never on the surface. See
    `mirror_payload`. A hash stored inside the frontmatter it is hashing could never be
    stable, because writing it would change the file and invalidate itself. So a changed
    paragraph fires, and a changed `synced:` date, tag or wrapper line does not.

    [[.claude/rules/security-baseline.md]] section 10 has claimed since day 0 that
    brain-lint flags this drift, and nothing did until 2026-08-27, which is a rule
    kept as ceremony. It was found the honest way: [[02-wiki/10-operations/01-context/slack-taxonomy.md]]
    had been stale since at least 2026-08-21, its `last-reviewed` six days past its
    `synced`, and no check had noticed in either direction.

    A `hash:` that is not a SHA-256 fires too. A placeholder is a mirror nobody can
    verify, and silently skipping it would let `hash: TODO` pass forever.
    """
    findings = []
    for doc in docs:
        if not is_verbatim_mirror(doc):
            continue
        parts = doc.text.split("---\n", 2)
        if len(parts) < 3:
            continue
        actual = hashlib.sha256(mirror_payload(parts[2]).encode()).hexdigest()
        for offset, line in enumerate(doc.frontmatter):
            match = MIRROR_HASH.match(line)
            if not match:
                continue
            stored = match.group(1)
            if not SHA256.match(stored):
                findings.append((doc.rel, doc.frontmatter_line + offset,
                                 f"mirror hash is not a sha-256: {stored}"))
            elif stored != actual:
                findings.append((doc.rel, doc.frontmatter_line + offset,
                                 f"mirror hash is stale: body hashes to {actual[:12]}, "
                                 f"frontmatter says {stored[:12]}. Re-sync the surface, "
                                 f"then re-hash the body"))
    return findings


def check_catalog(scope):
    """The catalog in index.md must match what reindex.py would generate.

    Only meaningful over the whole repo: the generator reads every document, so
    a scoped run would compare a full catalog against a partial one.
    """
    if scope != REPO_ROOT:
        return []
    script = REPO_ROOT / ".claude" / "skills" / "brain-lint" / "scripts" / "reindex.py"
    if not script.exists():
        return [(f"{script.relative_to(REPO_ROOT).as_posix()}", 0, "generator missing")]
    proc = subprocess.run(
        [sys.executable, str(script), "--check"],
        capture_output=True, text=True,
    )
    if proc.returncode == 0:
        return []
    return [("index.md", 0, "catalog differs from the frontmatter on disk, run reindex.py")]


def check_inbox_routed(scope):
    """Check 27. A live proposal reached `main` through its own pull request.

    `08-inbox/CLAUDE.md` routes every write into this folder through
    `.claude/hooks/inbox-pr.sh`, which builds a branch carrying that one file so a client
    never holds a commit touching a gated path. Nothing enforced it. On 2026-09-11 a
    session wrote a proposal, the safety net of `git-bundle.sh` swept it onto `main` in
    the same commit as an unrelated index update, and the pipe was closed for that file
    for good: a branch carrying a file already identical on `main` has no diff to propose.

    So the check reads the COMMIT that introduced each live proposal and asks whether it
    was a merge. `git log --first-parent --diff-filter=A --format=%p`, asked after the pull request itself, gives the parents of the commit
    that added the file, and two parents is a merge. One parent means it arrived inside
    an ordinary commit and its only remaining route is the `[APPROVED]`-on-main signal,
    which the finding names rather than leaving the reader to work out.

    Scoped to live proposals: `archive/` holds decided ones, which are history and have
    no pipe left to race, and the door files at the root of the folder are contract
    rather than proposal.

    **It reads the MARKER first, corrected 2026-09-11 on its own first run.** The version
    that shipped an hour earlier asked the routing question of every file in the queue and
    reported two proposals as stuck on a pipe they no longer needed: both were `[APPLIED]`,
    approved in conversation and already written through `apply-constitutional.sh`. They
    owed the archive and not a pull request. A check that describes the wrong problem is
    worse than one that stays silent, because the reader acts on the description.
    """
    if scope != REPO_ROOT:
        return []
    inbox = REPO_ROOT / "08-inbox"
    if not inbox.is_dir():
        return []
    findings = []
    for path in sorted(inbox.rglob("*.md")):
        rel = path.relative_to(REPO_ROOT).as_posix()
        parts = rel.split("/")
        # A queue's README.md is its door: it explains the [APPLIED] and [REJECTED] markers
        # in prose, so reading it as a proposal reports every door as a decided row.
        if len(parts) < 3 or parts[1] == "archive" or parts[-1] == "README.md":
            continue                      # a door file, or a decided proposal
        try:
            head = path.read_text(encoding="utf-8")[:4000]
        except OSError:
            continue
        decided = "[APPLIED]" in head or "[REJECTED]" in head
        if decided:
            # A decided proposal owes the archive, not a pull request. 08-inbox/CLAUDE.md:
            # it moves to archive/{queue}/ in the SAME write that marks it, because the
            # queue is read as a list of what is still waiting and a decided row left in
            # it costs a re-read every time somebody opens the folder.
            findings.append((rel, 0,
                             "marked decided and still in the queue. Move it to "
                             "08-inbox/archive/{queue}/ in the same bundle, the marker travels with it"))
            continue
        # The pull request is asked first, corrected 2026-09-13. A proposal whose own pull
        # request is merged went through the pipe, whatever the commit that first added it
        # looks like, and `git log --diff-filter=A` without --first-parent lands on the
        # branch commit of that pull request, which has one parent. Measured on
        # 2026-09-13-claim-session-worktree-guard.md: merged as pull request 12 and reported
        # here as an ordinary commit, which named the wrong problem to the reader.
        try:
            pr = subprocess.run(
                ["gh", "pr", "view", f"inbox/{parts[1]}-{path.stem}", "--json", "state", "-q", ".state"],
                cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=20,
            )
            if pr.returncode == 0 and pr.stdout.strip() == "MERGED":
                continue
        except (OSError, subprocess.TimeoutExpired):
            pass                          # no gh or no network: fall back to the history
        proc = subprocess.run(
            ["git", "log", "--first-parent", "--diff-filter=A", "--format=%p", "--", rel],
            cwd=str(REPO_ROOT), capture_output=True, text=True,
        )
        if proc.returncode != 0:
            continue                      # no git, or the file is untracked: not our call
        lines = [l for l in proc.stdout.strip().split("\n") if l.strip()]
        if not lines:
            continue                      # never committed yet, nothing to judge
        parents = lines[-1].split()
        if len(parents) < 2:
            findings.append((rel, 0,
                             "still waiting, and it reached main inside an ordinary commit rather "
                             "than through its own pull request, so inbox-pr.sh can no longer open "
                             "one. Mark it [APPROVED] on main to apply it, and route the next one"))
    return findings


# (label, expected finding count, rel, text). The rel decides the tier, so a case that
# fires in `01-foundations/` and stays silent in `07-memory/` is the same payload twice.
BANNED_CASES = [
    ("a fail pattern in a defining layer", 1,
     "01-foundations/01-identity/x.md", "The interplay here is delicate.\n"),
    ("the same pattern once in a working layer stays under the threshold", 0,
     "07-memory/x.md", "The interplay here is delicate.\n"),
    ("three of them in a working layer crosses it", 1,
     "07-memory/x.md", "A robust and holistic and vibrant plan.\n"),
    ("inside a fenced block, silent", 0,
     "01-foundations/01-identity/x.md", "text\n```\nThe interplay is delicate.\n```\n"),
    ("inside a five-tick APPLY fence, silent", 0,
     "01-foundations/01-identity/x.md",
     "<!-- APPLY: a.md -->\n`````markdown\nThe interplay is delicate.\n`````\n"),
    ("inside inline backticks, silent", 0,
     "01-foundations/01-identity/x.md", "The field is called `interplay` in the schema.\n"),
    ("inside a blockquote, silent", 0,
     "01-foundations/01-identity/x.md", "> The interplay here is delicate.\n"),
    ("inside an inline quotation, silent, the blockquote rule in its other shape", 0,
     "03-entities/people/network/x.md",
     '- Commented on our post: "The interplay here is delicate."\n'),
    ("our own prose on the SAME line as a quotation still fires", 1,
     "01-foundations/01-identity/x.md",
     'The interplay here is what they meant by "a hard problem".\n'),
    ("an unclosed quote masks nothing", 1,
     "01-foundations/01-identity/x.md",
     'They said "the interplay here is delicate and never closed the quote.\n'),
    ("a two-character quotation is a scare quote and is still read", 1,
     "01-foundations/01-identity/x.md",
     'The "interplay" here is delicate.\n'),
    # The word-gap was `\s+` when this shipped, and `\s` matches a newline, so the closing
    # quote of one line paired with the opening quote of the next and every OTHER line of a
    # stacked-quote list stayed unmasked. Found by reading the two survivors rather than by
    # trusting the count drop. Three consecutive quoted lines is the smallest case that
    # reproduces it: with the leak, the middle line's quote is read.
    ("consecutive quoted lines do not pair across the newline", 0,
     "03-entities/people/network/x.md",
     '- Comments: "a quote with several words in it"\n'
     '- Comments: "the interplay here is quite delicate"\n'
     '- Comments: "another quote with several words"\n'),
    ("inside frontmatter, silent", 0,
     "01-foundations/01-identity/x.md",
     "---\ndescription: \"interplay of things\"\n---\n\nA clean sentence.\n"),
    ("inside a ground comment, silent", 0,
     "01-foundations/01-identity/x.md",
     "<!-- observed: 2026-08-29 | interplay -->\nA clean sentence.\n"),
    ("out of the rule's scope, silent", 0,
     "09-sources/call-summaries/x.md", "The interplay here is delicate.\n"),
    ("legacy is out, silent", 0,
     "01-foundations/01-identity/archive/legacy/x.md", "The interplay here is delicate.\n"),
    ("project research is out, it quotes somebody else's copy", 0,
     "05-projects/acme-rollout/01-research/x.md", "A robust and holistic and vibrant plan.\n"),
    ("a published post is a record and cannot be rewritten", 0,
     "12-workspace/01-workstreams/content/02-artifacts/posts/2026-02/x.md",
     "---\nstatus: published\n---\n\nThe interplay here is delicate.\n"),
    ("a draft post is still changeable, so it fires", 1,
     "12-workspace/01-workstreams/content/02-artifacts/posts/2026-02/x.md",
     "---\nstatus: draft\n---\n\nThe interplay here is delicate.\n"),
    ("R11 is case-sensitive: a lowercase list continuation is silent", 0,
     "07-memory/x.md", "and then it continues\nand again\nand once more\n"),
    ("R11 fires on the capitalised opener, three times, over the threshold", 1,
     "07-memory/x.md", "And then it continues\nAnd again\nAnd once more\n"),
    ("clean prose stays silent", 0,
     "01-foundations/01-identity/x.md",
     "We built it by hand for every client and it did not scale.\n"),
    # 3.5 bans `deep dive (verb)`. Three nouns in twenty words crossed the threshold
    # until 2026-10-07, which is how a product name became a finding on every page.
    ("deep dive as a product name is a noun, silent", 0,
     "01-foundations/03-offer/x.md",
     "A company books a Growth Deep Dive. The Growth Deep Dive runs three weeks, "
     "and a Growth Deep Dive ends on a jury.\n"),
    ("deep dive as a noun before into, behind a determiner, silent", 0,
     "01-foundations/03-offer/x.md",
     "A deep dive into the data, the deep dive into the calls, our deep dive into deals.\n"),
    ("deep dive as a verb fires: into, to, and the inflection", 1,
     "01-foundations/03-offer/x.md",
     "Teams deep dive into the data. We want to deep-dive the calls. Deep diving is it.\n"),
]


AUDIENCE_CASES = [
    ("internal outcome, no audience", 0,
     "---\nname: ingest\noutcome: \"01-foundations/{area}/{slug}.md\"\n---\n"),
    ("customer deliverable, no audience", 1,
     "---\nname: delivery-onepager\noutcome: \"04-customers/{slug}/artifacts/{slug}.md\"\n---\n"),
    ("published post, no audience", 1,
     "---\nname: content-post-write\noutcome: \"12-workspace/01-workstreams/content/02-artifacts/posts/{m}/{s}.md\"\n---\n"),
    ("customer deliverable, audience declared", 0,
     "---\nname: delivery-onepager\noutcome: \"04-customers/{slug}/artifacts/{slug}.md\"\n"
     "audience: customer-facing\n---\n"),
    ("illegal value", 1,
     "---\nname: delivery-onepager\noutcome: \"04-customers/{slug}/artifacts/{slug}.md\"\n"
     "audience: everyone\n---\n"),
    ("illegal value on a non-deliverable skill still fires", 1,
     "---\nname: ingest\noutcome: \"01-foundations/{area}/{slug}.md\"\naudience: public\n---\n"),
    ("a knowledge page named audience is not a skill", 0,
     "---\nstatus: emergent\noutcome: \"04-customers/x.md\"\n---\n"),
]


class Fixture:
    """A document that never touched the disk. Only `--selftest` builds these."""
    def __init__(self, rel, text, is_skill=False):
        self.rel = rel
        self.text = text
        self.path = REPO_ROOT / rel
        self.is_skill = is_skill
        self.frontmatter, self.frontmatter_line = split_frontmatter(text)
        self.keys = frontmatter_keys(self.frontmatter) if self.frontmatter else {}


# (label, expected finding count, document text). The rel is a real folder so
# that resolution relative to the linking file gets exercised for real.
BACKTICK_CASES = [
    ("shell variable", 0, "The key lives in `${ANTHROPIC_API_KEY}` and nowhere else."),
    ("globs", 0, "It blocks `*.env` and `*credentials*` before the write."),
    ("section name", 0, "Every skill carries a `## Output` section."),
    ("frontmatter field", 0, "The page declares `status: emergent` at the top."),
    ("a command", 0, "Run `git remote -v` to see whether a remote exists."),
    ("file KIND, two owners", 0, "The timeline goes in the entity's `history.md`."),
    ("file KIND, fifteen owners", 0, "A skill is never naked: it ships a `SKILL.md`."),
    ("file KIND that also exists at root", 0,
     "Every knowledge macro-folder carries a `CLAUDE.md` as its door."),
    ("a folder is not a file", 0, "Everything under `.claude/skills/` sits flat."),
    ("another repo", 0, "The old workspace is `~/Desktop/old-workspace/CLAUDE.md` and stays there."),
    ("slash command", 0, "Type `/graphify` to build the graph."),
    ("date placeholder", 0, "The weekly file is `10-data/kpis/telemetry/YYYY-Www.md`."),
    ("inside a fence", 0, "Example:\n\n```\nopen .claude/rules/skill-format.md\nand `index.md`\n```\n"),
    ("inside a markdown link", 0, "Pairs with [`.mcp.json`](../.mcp.json), both or neither."),
    ("inside frontmatter", 0, '---\ndescription: "see `index.md`"\ntags: []\n---\n\nBody with no path.'),
    ("full path from root", 1, "Open `.claude/rules/skill-format.md` before writing a skill."),
    ("root file, unique name", 1, "Read `.claude/tools/routing.md` when the doer is unclear."),
    # `index.md` STOPPED being a unique name on 2026-08-19, when the accumulating
    # folders gained one each. It is a file KIND now, exactly like `README.md` and
    # `CLAUDE.md`, so the check is right to stay silent and the coverage it loses is
    # real. Resolving a bare `index.md` to the root one was rejected: that is a
    # convenience path answering ahead of the ambiguity check, which is the defect
    # this repo already recorded once. A link to an index carries its full path.
    ("index.md is a KIND now, not one document", 0, "Read `index.md` before anything else."),
    ("unique path suffix", 1, "The ticket list lives in `complete-your-brain/map.md` today."),
    # The pair below is the proof of the verbatim-mirror exemption: identical payload,
    # identical PATH, and the only difference is whether the frontmatter declares
    # `mirrors:`. Before 2026-08-23 the pair differed by folder instead, which tested
    # the wrong thing: it proved a folder name was matched, not that a mirror was
    # recognised, and it stayed green while a mirrored canvas in another folder got
    # flagged four times. Testing only the silent half would pass on a check that had
    # stopped firing altogether.
    ("verbatim mirror, exempt wherever it sits", 0,
     "02-wiki/10-operations/anything.md",
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\nmirrors:\n  - surface: slack-canvas\n    url: https://x\n    synced: 2026-08-23\n    hash: deadbeef\n---\n\nIl report si sovrascrive: `05-projects/complete-your-brain/latest.md`."),
    ("same payload, same path, no mirrors key", 1,
     "02-wiki/10-operations/anything.md",
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\n---\n\nIl report si sovrascrive: `05-projects/complete-your-brain/latest.md`."),
]

# (label, expected finding count, document text). The em-dash check is repo-wide and
# `fail`, so its exemptions carry the same burden of proof as the checks themselves.
EM_DASH_CASES = [
    ("ordinary page with an em-dash", 1,
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\n---\n\nIl report si sovrascrive \u2014 sempre."),
    ("ordinary page, clean", 0,
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\n---\n\nIl report si sovrascrive, sempre."),
    ("verbatim mirror keeps the original's dash", 0,
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\nmirrors:\n  - surface: slack-canvas\n    url: https://x\n    synced: 2026-08-23\n    hash: deadbeef\n---\n\nIl report si sovrascrive \u2014 sempre."),
    ("verbatim mirror, en-dash too", 0,
     "---\nstatus: validated\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-23\ntags: [plan]\nrelated: []\nmirrors:\n  - surface: slack-canvas\n    url: https://x\n    synced: 2026-08-23\n    hash: deadbeef\n---\n\nDetto da qualcuno \u2013 verbatim."),
]


# (label, expected finding count, rel, text). The check is scoped, so the cases have to
# prove the SCOPE as much as the detector: a wrap inside `legacy/` and one under
# `.claude/rules/` are both real wraps that must stay silent.
HARD_WRAP_CASES = [
    ("a wrapped paragraph in a truth layer", 1,
     "03-entities/org/x/x.md",
     "---\nstatus: emergent\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-29\ntags: [entity]\nrelated: []\n---\n\nStage, owner, next step. The CRM is the system of record for deal state; this mirrors it for\nreading, and the sync date is what makes the copy checkable."),
    ("the same paragraph on one line", 0,
     "03-entities/org/x/x.md",
     "---\nstatus: emergent\nscope: company\ndescription: \"x\"\nlast-reviewed: 2026-08-29\ntags: [entity]\nrelated: []\n---\n\nStage, owner, next step. The CRM is the system of record for deal state; this mirrors it for reading, and the sync date is what makes the copy checkable."),
    ("two deliberate statements, each ending its sentence", 0,
     "07-memory/x.md",
     "Company: Open strategic questions 12 - Decisions log 20 - Recent learnings 30.\nOperator: Active work 12 - Mistakes log 25 - Recent learnings 30."),
    ("consecutive short lines are not a wrap", 0,
     "07-memory/x.md", "Segments and territories\nQuota and tenure"),
    ("consecutive list items", 0,
     "02-wiki/x.md",
     "- the first item, long enough to pass the length gate and ending on no full stop\n- the second item, equally long and equally unpunctuated at its own line end"),
    ("a wrapped line inside a fenced block", 0,
     "02-wiki/x.md",
     "```\nStage, owner, next step. The CRM is the system of record for deal state; this mirrors it for\nreading, and the sync date is what makes the copy checkable.\n```"),
    ("an indented block is code, not prose", 0,
     "02-wiki/x.md",
     "    Stage, owner, next step. The CRM is the system of record for deal state, mirrored for\n    reading, and the sync date makes the copy checkable."),
    ("a real wrap inside legacy stays silent", 0,
     "02-wiki/08-content/03-archive/legacy/README.md",
     "Stage, owner, next step. The CRM is the system of record for deal state; this mirrors it for\nreading, and the sync date is what makes the copy checkable."),
    ("a real wrap in a constitutional rule stays silent", 0,
     ".claude/rules/sop-format.md",
     "Stage, owner, next step. The CRM is the system of record for deal state; this mirrors it for\nreading, and the sync date is what makes the copy checkable."),
    ("a real wrap outside the scope stays silent", 0,
     "12-workspace/04-memory/x.md",
     "Stage, owner, next step. The CRM is the system of record for deal state; this mirrors it for\nreading, and the sync date is what makes the copy checkable."),
]

WIKILINK_CASES = [
    ("full path", 0, "See [[.claude/rules/skill-format.md]] for the contract."),
    ("full path, two owners by name", 0, "Company state lives in [[07-memory/MEMORY.md]]."),
    ("display text over a full path", 0, "See [[05-projects/complete-your-brain/map.md|the plan]]."),
    ("ambiguity shown as code", 0, "The syntax `[[README]]` is ambiguous fourteen ways."),
    ("inside a fence", 0, "Example:\n\n```\n[[README.md]]\n```\n"),
    ("root path that shares its name", 0,
     "The constitution is [[CLAUDE.md]], which Obsidian resolves from the vault root."),
    ("bare name, one owner per skill", 1, "See [[memory.md]] for what the skill learned."),
    # Was MEMORY.md until 2026-09-10. The desk copy stopped being tracked at the
    # 2026-08-30 renumber, git is what the index is built from, and the case has been
    # asserting a second owner that no longer exists since that commit.
    ("bare name, two owners", 1, "The record is in [[history.md]]."),
]


# (label, expected finding count, is_skill, document text). The two cases that
# matter most are the last two: they are the real files the naive version killed.
RETIRED_CASES = [
    ("scope on a knowledge page", 0, False,
     '---\nstatus: emergent\nscope: company\ntags: []\n---\n\nBody.'),
    ("tier on a skill", 0, True,
     '---\nname: x\ntier: shared\nstatus: active\n---\n\nBody.'),
    ("layer in a fenced APPLY block", 0, False,
     '---\nstatus: emergent\nscope: company\n---\n\n```\n---\nlayer: org\n---\n```\n'),
    ("domain indented in an anchors block", 0, False,
     '---\nstatus: emergent\nscope: company\n---\n\n## Identity anchors\n\n    domain:    <example.com>\n'),
    ("trigger inside the card.yaml fence", 0, False,
     '---\nstatus: canonical\nscope: company\n---\n\n```yaml\nruntime:  # claude-routine\ntrigger:  # schedule | event\n```\n'),
    ("layer on a knowledge page", 1, False,
     '---\nstatus: emergent\nlayer: org\ntags: []\n---\n\nBody.'),
    ("domain on a knowledge page", 1, False,
     '---\nstatus: emergent\nscope: company\ndomain: sales\n---\n\nBody.'),
    ("scope on a skill", 1, True,
     '---\nname: x\nscope: company\ntier: shared\n---\n\nBody.'),
    ("trigger on a skill", 1, True,
     '---\nname: x\ntier: shared\ntrigger: manual\n---\n\nBody.'),
]


# (label, expected finding count, document text). Ported from the real ground
# comments on disk on 2026-08-15, including the two that were already wrong.
GROUND_CASES = [
    ("five fields, all legal", 0,
     "<!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 0.9 | source: aircall:call_84213#m12 -->\n- a claim."),
    ("a conditional field beside the five", 0,
     "<!-- observed: 2026-07-15 | status: active | trust: candidate | weight: 0.75 | source: crm:note_221 | review_by: 2026-12-01 -->\n- a claim."),
    ("template placeholders stay legal", 0,
     "<!-- observed: YYYY-MM-DD | status: active | trust: trusted | weight: 0.9 | source: <where this came from> -->\n- a claim."),
    ("no ground comment at all", 0, "- a plain bullet with no provenance.\n"),
    ("a source pointer keeps its own colon", 0,
     "<!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 1.0 | source: gong:call_9912 -->\n- a claim."),
    ("trust missing, the 2026-08-14 contract change", 1,
     "<!-- observed: 2026-07-15 | status: active | weight: 0.9 | source: crm:note_221 -->\n- a claim."),
    ("weight off the provenance chain", 1,
     "<!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 0.7 | source: crm:note_221 -->\n- a claim."),
    ("status outside its vocabulary", 1,
     "<!-- observed: 2026-07-15 | status: validated | trust: trusted | weight: 0.9 | source: crm:note_221 -->\n- a claim."),
    ("trust outside its vocabulary", 1,
     "<!-- observed: 2026-07-15 | status: active | trust: high | weight: 0.9 | source: crm:note_221 -->\n- a claim."),
    ("a relative date instead of an ISO one", 1,
     "<!-- observed: last week | status: active | trust: trusted | weight: 0.9 | source: crm:note_221 -->\n- a claim."),
    ("a field nobody declared", 1,
     "<!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 0.9 | source: crm:note_221 | confidence: 0.4 -->\n- a claim."),
    ("the real _TEMPLATE line as it stood on 2026-08-15", 2,
     "<!-- observed: YYYY-MM-DD | status: active | weight: 0.7 | source: <where this came from> -->\n- a claim."),
    ("a page default, and a block carrying only what differs", 0,
     "# Page\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://x.com/ -->\nThe opening claim.\n\n## A section\n<!-- weight: 0.9 | source: https://y.com/ -->\n- a claim read somewhere else."),
    ("a page default, and a block that adds nothing", 0,
     "# Page\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://x.com/ -->\nThe opening claim.\n\n## A section\nA claim from the same source, inheriting the default."),
    ("a page default missing a mandatory field", 1,
     "# Page\n<!-- ground-default: observed: 2026-09-20 | status: active | weight: 0.75 | source: https://x.com/ -->\nThe opening claim."),
    ("a page default declared twice", 1,
     "# Page\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://x.com/ -->\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.9 | source: https://y.com/ -->\nThe claim."),
    ("a page default sitting below the first heading", 1,
     "# Page\nThe opening claim.\n\n## A section\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://x.com/ -->\n- a claim."),
    ("a block override still answers to the vocabularies", 1,
     "# Page\n<!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://x.com/ -->\nThe opening claim.\n\n## A section\n<!-- weight: 0.7 -->\n- a claim."),
    ("no page default, so a partial block marker is still incomplete", 3,
     "# Page\n<!-- weight: 0.9 | source: https://y.com/ -->\n- a claim."),
]

# (label, expected finding count, rel, document text).
INBOX_CASES = [
    ("every marker terminal", 1, "08-inbox/policy/2026-08-15-x.md",
     "# Proposal\n\n## [APPLIED 2026-08-15] a rule change\n\nbody.\n"),
    ("rejected counts as decided", 1, "08-inbox/skills/2026-08-15-x.md",
     "# Proposal\n\n## [REJECTED] a skill nobody needs\n\nbody.\n"),
    ("a marker outside the vocabulary is not decided", 0, "08-inbox/policy/2026-08-14-x.md",
     "# Proposal\n\n## [RESOLVED 2026-08-15] a marker the inbox contract does not declare\n\nbody.\n"),
    ("one applied beside one open stays", 0, "08-inbox/policy/2026-08-15-x.md",
     "# Proposals\n\n## [APPLIED] the first one\n\nbody.\n\n## [OPEN] the second one\n\nbody.\n"),
    ("still proposed", 0, "08-inbox/structural/2026-08-15-x.md",
     "# Proposal\n\n## [PROPOSED] a folder move\n\nbody.\n"),
    ("no marker at all", 0, "08-inbox/knowledge/2026-08-15-x.md",
     "# Notes\n\n## Context\n\nbody.\n"),
    ("already archived", 0, "08-inbox/archive/policy/2026-08-15-x.md",
     "# Proposal\n\n## [APPLIED] a rule change\n\nbody.\n"),
    ("the inbox README is not a proposal", 0, "08-inbox/CLAUDE.md",
     "# 08-inbox\n\n## [APPLIED] quoted as an example of the marker\n\nbody.\n"),
    # The three shapes the queue actually used while the check read only the first.
    # Added 2026-08-30 with the widened marker, each one written from a file that was
    # sitting unflagged in 08-inbox/policy/ that morning.
    ("the marker on an H1, backticked", 1, "08-inbox/policy/2026-08-29-x.md",
     "# `[APPLIED]` The desk mirrors the brain\n\nbody.\n"),
    ("the marker on a Status line", 1, "08-inbox/policy/2026-08-28-x.md",
     "# A change\n\n**Status:** [APPLIED] 2026-08-28.  [APPROVED IN CHAT] by Marco.\n"),
    ("the marker on a Type line", 1, "08-inbox/policy/2026-08-30-x.md",
     "# A change\n\n**Type:** [APPLIED 2026-08-30] constitutional\n"),
    ("the vocabulary QUOTED mid-sentence is not a state claim", 0,
     "08-inbox/policy/2026-08-29-y.md",
     "# A change\n\nIt goes into the queue as a typed `[PROPOSED]` row and stops there.\n"),
]

# (label, expected findings, entries) where entries is a list of (rel, text). The check
# is driven through its pure half, so a case can build a folder that does not exist on
# disk: the shapes worth proving are the BROKEN ones, and none of them are in the repo.
GOOD_DOOR = ("---\nstatus: emergent\nscope: company\ndescription: \"x\"\n"
             "last-reviewed: 2026-08-30\ntags: [wiki]\nrelated: []\nmarker: ARCHIVED\n---\n\n# archive\n")
GOOD_FILE = ("---\nstatus: superseded\nscope: company\ndescription: \"x\"\n"
             "last-reviewed: 2026-08-30\ntags: [wiki]\nrelated: []\n---\n\n# a page\n")

LEGACY_QUARANTINE_CASES = [
    ("a marked quarantine", 0, [
        ("02-wiki/03-gtm/03-archive/legacy/README.md", GOOD_DOOR),
        ("02-wiki/03-gtm/03-archive/legacy/personas/x.md", GOOD_FILE)]),
    ("a file still carrying the era it arrived with", 1, [
        ("02-wiki/03-gtm/03-archive/legacy/README.md", GOOD_DOOR),
        ("02-wiki/03-gtm/03-archive/legacy/x.md",
         GOOD_FILE.replace("status: superseded", "status: emergent"))]),
    ("a file with no frontmatter at all", 1, [
        ("01-foundations/01-identity/archive/legacy/README.md", GOOD_DOOR),
        ("01-foundations/01-identity/archive/legacy/x.md", "# a page\n")]),
    ("the door without its marker", 1, [
        ("01-foundations/01-identity/archive/legacy/README.md",
         GOOD_DOOR.replace("marker: ARCHIVED\n", "")),
        ("01-foundations/01-identity/archive/legacy/x.md", GOOD_FILE)]),
    ("no door at all", 1, [
        ("01-foundations/01-identity/archive/legacy/x.md", GOOD_FILE)]),
    ("a quarantine that is not inside an archive", 1, [
        ("02-wiki/03-gtm/legacy/README.md", GOOD_DOOR),
        ("02-wiki/03-gtm/legacy/x.md", GOOD_FILE)]),
    ("a quarantine outside the archive roots", 1, [
        ("04-customers/acme/archive/legacy/README.md", GOOD_DOOR),
        ("04-customers/acme/archive/legacy/x.md", GOOD_FILE)]),
    # The door is OUR prose about the material, not the material. It carries the era
    # marker and answers for itself, which is why it is the one file the walkers still
    # lint, and it owes no `superseded`.
    ("the door owes no superseded of its own", 0, [
        ("02-wiki/08-content/03-archive/legacy/README.md", GOOD_DOOR)]),
    # `legacy` in a FILE name is a word, not a quarantine: a project page named
    # legacy-marking.md is a live page.
    ("legacy in a filename is not a folder", 0, [
        ("05-projects/acme-rollout/02-plan/legacy-marking.md", GOOD_FILE)]),
]


# (label, expected findings, filename, text). Driven through the pure half, because the
# cases that matter are the ones the two real files must never contain.
_LOG = TIMELINE_SPEC["log.md"]
_CHG = TIMELINE_SPEC["changelog.md"]
_PAD = "x" * 400

LOG_SHAPE_CASES = [
    ("a line at the cap", 0, _LOG,
     "2026-09-01 | [meta] " + "y" * (320 - len("2026-09-01 | [meta] "))),
    ("one character over", 1, _LOG,
     "2026-09-01 | [meta] " + "y" * (321 - len("2026-09-01 | [meta] "))),
    # The boundary covers the whole repo today, so the case proves the FIELD works rather
    # than that any real entry is exempt: an entry dated before the era boundary is silent
    # however long it is, which is what a future era boundary would rely on.
    ("an entry from before the era boundary, however long", 0, _LOG,
     "2026-08-12 | [meta] " + _PAD),
    ("no tag after the date", 1, _LOG, "2026-09-01 | something happened"),
    ("a slashed tag is legal", 0, _LOG, "2026-09-01 | [brain/rules] a thing changed"),
    ("a STOP record keeps its own shape and owes no pointer", 0, _LOG,
     "2026-09-01 | [fold/stop] 07-memory/MEMORY.md + nothing sheds without losing a claim"),
    ("prose in the header is not an entry", 0, _LOG,
     "  YYYY-MM-DD | [area/entity-slug] one sentence -> [[pointer]]"),
    ("a month heading is not an entry", 0, _LOG, "## 2026-09"),
    ("a date with no separator is caught instead of skipped", 1, _LOG,
     "2026-09-03 [foundations] F4b ticket 02 audience resolved"),
    ("a date with the wrong separator is caught too", 1, _LOG,
     "2026-09-05 \u00b7 Ep 3 ticket 06: blind research run closed"),
    ("a malformed line from before the era boundary stays silent", 0, _LOG,
     "2026-08-12 [meta] written before the rule existed"),
    ("a date inside prose is not a line opening with a date", 0, _LOG,
     "  2026-09-01 | [meta] indented, so it is header prose"),
    ("changelog at its own wider cap", 0, _CHG,
     "2026-09-01 | [rule] " + "y" * (400 - len("2026-09-01 | [rule] "))),
    ("changelog one over", 1, _CHG,
     "2026-09-01 | [rule] " + "y" * (401 - len("2026-09-01 | [rule] "))),
    ("a surface outside the closed vocabulary", 1, _CHG,
     "2026-09-01 | [governance] a rule moved | because | supersedes: x"),
    ("every declared surface passes", 0, _CHG,
     "\n".join(f"2026-09-01 | [{s}] a thing | because" for s in sorted(_CHG["surfaces"]))),
    # log takes any tag, changelog takes ten. Same check, two specs, and this proves the
    # log half is not silently enforcing the changelog vocabulary.
    ("log takes a tag changelog would refuse", 0, _LOG,
     "2026-09-01 | [account/qomodo] the deal moved to proposal"),
]


ORDER_CASES = [
    ("newest on top", 0, "## 2026-08-30, a case\nbody\n\n## 2026-08-29, another\nbody\n"),
    ("oldest on top", 1, "## 2026-08-29, a case\nbody\n\n## 2026-08-30, another\nbody\n"),
    ("same day twice is not an inversion", 0,
     "## 2026-08-30, one\nbody\n\n## 2026-08-30, two\nbody\n"),
    ("an undated heading between two dated ones does not break the run", 0,
     "## 2026-08-30, a case\nbody\n\n## Retired meta-rules\nbody\n\n## 2026-08-29, older\nbody\n"),
    # The exception the check is scoped around: rows keep the order they had at the
    # source, because an import is one event whatever range it covers.
    ("rows inside a block are not read", 0,
     "## Imported blocks, 2026-08-28\n\n| 2026-05-05 | a | b |\n| 2026-06-23 | c | d |\n"),
    ("three sections, the inversion is reported once at the offender", 1,
     "## 2026-08-30, a\nx\n\n## 2026-08-28, b\nx\n\n## 2026-08-29, c\nx\n"),
]


ITALIAN_CASES = [
    ("an English line", 0, "The check reads the line and the rule is written in the door file."),
    ("an Italian line", 1,
     "Il journal del giorno si claima sempre nella radice condivisa, e non altrove."),
    ("one Italian word inside English is not Italian", 0,
     "The trigger fires when a page declares its own status and nothing else changes."),
    ("a short line is never read", 0, "Una cosa che non esiste piu"),
    # A quotation is evidence. These four cases are the ones that cost two sweeps.
    ("an Italian quotation inside an English line", 0,
     'Marco corrected it live: "non hai capito niente, questo non e\' quello che volevo".'),
    ("a quotation that OPENS on this line and wraps", 0,
     'Marco, verbatim: "Acme pagava una cosa che non esiste piu, dell\'era crm,\nsmettila di dirmi che va bene cosi e non funziona affatto".\n'),
    ("a scare quote does not silence the real quotation beside it", 0,
     'The "interplay" here and "una cosa che non esiste piu nel nostro mondo" beside it.'),
    ("a blank line closes a quotation nobody closed", 1,
     'He said "qualcosa\n\nIl journal del giorno si claima sempre nella radice condivisa, non altrove.'),
]


# Check 33 reads .github/CODEOWNERS through the module git-bundle.sh reads before a push,
# .claude/hooks/codeowners-match.py, loaded by path because the file keeps its kebab name
# and `import` cannot spell a hyphen: one reader of the file, so the two never disagree
# on what is gated and a pattern is read in one place.
_CODEOWNERS_PATH = Path(__file__).resolve().parents[4] / ".claude" / "hooks" / "codeowners-match.py"
_spec_co = _ilu.spec_from_file_location("codeowners_match", _CODEOWNERS_PATH)
_CODEOWNERS = _ilu.module_from_spec(_spec_co)
_spec_co.loader.exec_module(_CODEOWNERS)


def _gated_by_merge(commits, is_gated, since):
    """Pure over (sha, date, subject, files) rows read off main's first parent, non-merge.

    Such a commit arrived by push. One dated from `since` that touches a gated path is the
    finding: the route security-baseline section 9 declares is a pull request the code
    owner merges.
    """
    findings = []
    for sha, date, subject, files in commits:
        if date < since:
            continue
        held = [f for f in files if is_gated(f)]
        if not held:
            continue
        more = f" and {len(held) - 3} more" if len(held) > 3 else ""
        findings.append(("main", 0,
                         f"{sha} {date} {subject[:60]}: reached main by push, never merged, "
                         f"and it touches {', '.join(held[:3])}{more}. The route is the pull "
                         "request git-bundle.sh opens on gated/, merged with a merge commit"))
    return findings


def check_gated_by_merge(scope):
    """Check 33. A commit touching a CODEOWNERS path reached main by push.

    `.github/CODEOWNERS` names the paths a code owner reviews, and security-baseline
    section 9 says a pull request touching one waits for that review. The file bites on
    the remote only: an operator whose push to main succeeds, an organisation admin with
    `enforce_admins` off, carries a gated commit past it without noticing, and the
    script's silence reads as the gate's consent. This check reads the same module
    git-bundle.sh reads before a push, so the two never disagree on what is gated.

    It reads `origin/main`, not local `main`: a gated commit waiting on its open pull
    request sits on local main by design. With no remote it reads `main`. A commit older
    than the CODEOWNERS file itself is history and stays silent: the boundary is the day
    that file was first committed, read off git. A squash merge lands as a first-parent
    commit and fires, which the pull request body says: merge with a merge commit.
    """
    if scope != REPO_ROOT:
        return []
    codeowners = REPO_ROOT / ".github" / "CODEOWNERS"
    if not codeowners.exists():
        return []
    rules = _CODEOWNERS.parse(codeowners.read_text(encoding="utf-8"))
    born = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ad", "--date=short",
                           "--", ".github/CODEOWNERS"],
                          cwd=str(REPO_ROOT), capture_output=True, text=True)
    days = born.stdout.split() if born.returncode == 0 else []
    if not days:
        return []                         # the file is not committed yet: no boundary
    since = days[-1]
    probe = subprocess.run(["git", "rev-parse", "--verify", "-q", "origin/main"],
                           cwd=str(REPO_ROOT), capture_output=True, text=True)
    ref = "origin/main" if probe.returncode == 0 else "main"
    proc = subprocess.run(
        ["git", "log", "--first-parent", "--no-merges", f"--since={since}",
         "--date=short", "--format=%x1e%h%x1f%ad%x1f%s", "--name-only", ref],
        cwd=str(REPO_ROOT), capture_output=True, text=True,
    )
    if proc.returncode != 0:
        return []                         # no git: not our call
    commits = []
    for chunk in proc.stdout.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        head, _, rest = chunk.partition("\n")
        parts = head.split("\x1f")
        if len(parts) != 3:
            continue
        files = [line.strip() for line in rest.split("\n") if line.strip()]
        commits.append((parts[0], parts[1], parts[2], files))
    return _gated_by_merge(commits, lambda f: bool(_CODEOWNERS.owners_of(f, rules)), since)


# (label, expected finding count, commit rows). Driven against the module's own rule
# text and a fixed boundary, so the case reads GitHub's semantics and never this
# repository's current file.
GATED_CASES = [
    ("a foundations page pushed after the boundary", 1,
     [("abc1234", "2026-09-26", "foundations: packaging", ["01-foundations/03-offer/packaging.md", "log.md"])]),
    ("a working-tier bundle", 0,
     [("abc1234", "2026-09-26", "gtm: links", ["02-wiki/03-gtm/02-docs/links.md", "log.md"])]),
    ("a gated push before the boundary is history", 0,
     [("abc1234", "2026-09-24", "foundations: offer archive", ["01-foundations/README.md"])]),
    ("a nested door", 1,
     [("abc1234", "2026-10-01", "door: kpis", ["10-data/" + "CLAUDE.md"])]),
    ("a decision inside an ordinary push", 1,
     [("abc1234", "2026-10-01", "memory: decision", ["07-memory/decisions/2026-10/x.md"])]),
    ("two rows, one gated", 1,
     [("a", "2026-10-01", "x", ["log.md"]), ("b", "2026-10-01", "y", ["08-inbox/archive/policy/x.md"])]),
    ("nothing on the first parent", 0, []),
]


def _fm(**kv):
    """Build a frontmatter-only fixture from key/value pairs, order preserved."""
    body = "\n".join(f"{k.replace('__', '-')}: {v}" for k, v in kv.items())
    return f"---\n{body}\n---\n\n# page\n"


KNOWN_GOOD = dict(status="emergent", scope="company", description='"x"',
                  last__reviewed="2026-08-15", tags="[]", related="[]")

SKILL_GOOD = dict(name="x", description='"x"', when_to_use='"x"', goal='"x"', outcome='"x"',
                  inputs="[]", tier="shared", validation="verifiable", status="draft", mcps_used="[]")

PROFILE_CASES = [
    # (label, expected findings, path, filename, text)
    ("a clean knowledge page", 0, "02-wiki/01-company/x.md", "x.md", _fm(**KNOWN_GOOD)),
    ("a knowledge page with a skill status", 1, "02-wiki/01-company/x.md", "x.md",
     _fm(**{**KNOWN_GOOD, "status": "active"})),
    ("a knowledge page with an invented scope", 1, "02-wiki/01-company/x.md", "x.md",
     _fm(**{**KNOWN_GOOD, "scope": "public"})),
    ("a knowledge page carrying an undeclared key", 1, "02-wiki/01-company/x.md", "x.md",
     _fm(**KNOWN_GOOD, pitch__delivered="yes")),
    ("a folder index is not of the family it catalogs, decisions", 0,
     "07-memory/decisions/index.md", "index.md", _fm(**KNOWN_GOOD)),
    ("a folder index is not of the family it catalogs, call summaries", 0,
     "09-sources/call-summaries/index.md", "index.md", _fm(**KNOWN_GOOD)),
    ("a real decision still owes the decision status vocabulary", 1,
     "07-memory/decisions/2026-08-19-x.md", "2026-08-19-x.md", _fm(**KNOWN_GOOD)),
    ("a call summary with its five required keys", 0,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC", schema__version="2")),
    ("a call summary carrying account and the legacy stage key", 0,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC", schema__version="1", account="acme", stage="demo")),
    # The cell rebuild of 2026-09-05: subcase is the second axis on every type, and the
    # two pitch keys travel together when a cell opened the scorecard.
    ("a call summary carrying subcase and the two pitch keys", 0,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC", schema__version="2", account="acme",
         subcase="discovery", pitch__verdict="perceived", pitch__stake="high")),
    ("a call summary missing schema-version", 1,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC")),
    ("a call summary missing source", 1,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         schema__version="2")),
    # The keys retired on 2026-08-19 must FIRE on a call summary, not stay silent, and
    # `pitch-delivered` stayed retired through the 2026-09-05 rebuild: the axis was
    # removed outright, so readmitting it is still a finding.
    ("the retired judgment keys on a call summary", 3,
     "09-sources/call-summaries/2026-08-15-prospect-x.md", "2026-08-15-prospect-x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC", schema__version="2", subject="none",
         outcome="achieved", pitch__delivered="yes")),
    ("the same four keys on an ordinary page", 4, "02-wiki/01-company/x.md", "x.md",
     _fm(**KNOWN_GOOD, type="prospect", date="2026-08-15", participants="[]",
         source="notetaker:01ABC")),
    ("a door file with its marker", 0, "06-learning/CLAUDE.md", "README.md",
     _fm(**KNOWN_GOOD, marker="CANONICAL")),
    ("a door file with an invented marker", 1, "06-learning/CLAUDE.md", "README.md",
     _fm(**KNOWN_GOOD, marker="DRAFT")),
    ("a _TEMPLATE README is not a door, so no marker is owed", 0,
     "03-entities/org/_TEMPLATE/README.md", "README.md", _fm(**KNOWN_GOOD)),
    ("a rule with no paths is always-on, not a finding", 0,
     ".claude/rules/naming-and-paths.md", "naming-and-paths.md", _fm(**KNOWN_GOOD)),
    ("a decision with its own status vocabulary", 0,
     "07-memory/decisions/2026-08-15-x.md", "2026-08-15-x.md",
     _fm(**{**KNOWN_GOOD, "status": "needs-review"})),
    ("that same status on an ordinary page", 1, "02-wiki/01-company/x.md", "x.md",
     _fm(**{**KNOWN_GOOD, "status": "needs-review"})),
    # skill-format.md §3, the four prose values double-quoted. The two broken shapes are
    # the real ones found on 2026-09-13: a bare goal holding a colon, and a when_to_use
    # opening on a quoted phrase.
    ("a skill with its four prose values double-quoted", 0, ".claude/skills/x/SKILL.md", "SKILL.md", _fm(**SKILL_GOOD)),
    ("a skill goal left bare with a colon inside", 1, ".claude/skills/x/SKILL.md", "SKILL.md",
     _fm(**{**SKILL_GOOD, "goal": "Both loops fed in one sitting: the delta captured"})),
    ("a skill when_to_use opening on a quoted phrase", 1, ".claude/skills/x/SKILL.md", "SKILL.md",
     _fm(**{**SKILL_GOOD, "when_to_use": '"chiudo qui", "task chiuso"'})),
    ("a skill description in single quotes", 1, ".claude/skills/x/SKILL.md", "SKILL.md",
     _fm(**{**SKILL_GOOD, "description": "'x'"})),
    ("a bare description on a knowledge page is not a skill finding", 0, "02-wiki/01-company/x.md", "x.md",
     _fm(**{**KNOWN_GOOD, "description": "x"})),
]

_MIRROR_BODY = "\nThe canvas said this, and this file is the proof it did.\n"
_MIRROR_GOOD = hashlib.sha256(_MIRROR_BODY.encode()).hexdigest()


def _mirror_doc(hash_line, body=_MIRROR_BODY):
    """A page carrying a mirrors block. `hash_line` is the whole indented line, or ''."""
    return ('---\nstatus: emergent\nscope: company\ndescription: "x"\n'
            "last-reviewed: 2026-08-27\ntags: [plan]\nrelated: []\n"
            "mirrors:\n  - surface: slack-canvas\n    url: https://x\n"
            "    synced: 2026-08-27\n" + hash_line + "---\n" + body)


MIRROR_CASES = [
    ("hash matches the body", 0, _mirror_doc(f"    hash: {_MIRROR_GOOD}\n")),
    ("body edited, hash never updated", 1, _mirror_doc(f"    hash: {'a' * 64}\n")),
    ("mirrors block with no hash at all", 0, _mirror_doc("")),
    ("placeholder instead of a digest", 1, _mirror_doc("    hash: TODO\n")),
    ("truncated digest", 1, _mirror_doc(f"    hash: {_MIRROR_GOOD[:16]}\n")),
    ("no mirrors key, not a mirror at all", 0,
     '---\nstatus: emergent\nscope: company\ndescription: "x"\n'
     "last-reviewed: 2026-08-27\ntags: [plan]\nrelated: []\n---\n\nOrdinary page.\n"),
    # `hash` as a top-level key belongs to no mirror and must not be read as one.
    ("the word hash in the body", 0,
     _mirror_doc(f"    hash: {_MIRROR_GOOD}\n",
                 "\nThe canvas said this, and this file is the proof it did.\n")),
    # The wrapper is ours and the canvas never saw it. Editing it is not drift.
    ("wrapper comment above an unchanged payload", 0,
     _mirror_doc(f"    hash: {_MIRROR_GOOD}\n",
                 "<!-- MIRROR. Never edited here. -->" + _MIRROR_BODY)),
    ("a longer wrapper, same payload", 0,
     _mirror_doc(f"    hash: {_MIRROR_GOOD}\n",
                 "<!-- MIRROR.\n     Two more lines\n     of repo-side prose. -->"
                 + _MIRROR_BODY)),
    # The exemption stops at the wrapper: the copied text underneath still fires.
    ("wrapper intact, payload edited", 1,
     _mirror_doc(f"    hash: {_MIRROR_GOOD}\n",
                 "<!-- MIRROR. Never edited here. -->\nThe canvas said something else.\n")),
    # A comment that is not the opening one is payload, because the canvas may hold it.
    ("comment lower down stays inside the hash", 1,
     _mirror_doc(f"    hash: {_MIRROR_GOOD}\n",
                 _MIRROR_BODY + "<!-- this one is on the canvas -->\n")),
]



# --- constitutional-intact -------------------------------------------------------
# A tripwire, not a gate. [[.claude/hooks/constitutional-gate.sh]] denies the agent's
# Write and Edit, and [[.claude/hooks/bash-safety.sh]] denies shell commands that NAME
# a constitutional path. Neither can see a path the command builds at runtime: on
# 2026-08-29 a `sed` reached [[.claude/rules/naming-and-paths.md]] through `xargs` from
# a variable and nothing stopped it. That is not fixable by reading the command string,
# because the command can always assemble the path later.
#
# So the defence moves from prevention to DETECTION, which is the same shape
# `mirror-fresh` already has: record what the file hashed to when it was last applied
# through the sanctioned route, and compare on every lint. An edit that skipped the
# script is visible at the next run instead of never.
#
# The baseline is written ONLY by [[.claude/hooks/apply-constitutional.sh]], via
# `lint.py --write-constitutional-baseline`, so the logic lives once. The gate protects
# the baseline file itself: an agent that could edit both the rule and its record would
# defeat the tripwire in one turn.

CONSTITUTIONAL_BASELINE = ".claude/constitutional-baseline.txt"


def constitutional_files(root):
    """Every path in the constitutional tier, from disk, sorted."""
    found = []
    top = root / "CLAUDE.md"
    if top.is_file():
        found.append("CLAUDE.md")
    rules = root / ".claude" / "rules"
    if rules.is_dir():
        for path in rules.rglob("*"):
            if path.is_file():
                found.append(path.relative_to(root).as_posix())
    return sorted(found)


def compare_baseline(baseline_text, actual):
    """Pure comparison. `actual` maps rel path to its current sha256.

    Three findings, and they are three different events. A MISMATCH is a file edited
    outside the script. A file on disk that the baseline does not list is a rule that
    appeared without going through it. A file the baseline lists and disk does not is
    one deleted the same way. Recording only the first would let a whole new rule file
    be introduced silently, which is the more useful attack.
    """
    recorded = {}
    for line in baseline_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, _, rel = line.partition("  ")
        if rel:
            recorded[rel] = digest
    findings = []
    for rel in sorted(set(recorded) | set(actual)):
        if rel not in actual:
            findings.append((rel, "listed in the baseline and missing from disk"))
        elif rel not in recorded:
            findings.append((rel, "constitutional file not in the baseline: it was "
                                  "created outside apply-constitutional.sh"))
        elif recorded[rel] != actual[rel]:
            findings.append((rel, f"edited outside apply-constitutional.sh: disk hashes "
                                  f"to {actual[rel][:12]}, the baseline records "
                                  f"{recorded[rel][:12]}"))
    return findings


def constitutional_digests(root):
    return {rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
            for rel in constitutional_files(root)}


def write_constitutional_baseline(root):
    lines = [f"{d}  {rel}" for rel, d in sorted(constitutional_digests(root).items())]
    header = ("# Written ONLY by .claude/hooks/apply-constitutional.sh.\n"
              "# Hand-editing this file is the thing it exists to detect.\n")
    (root / CONSTITUTIONAL_BASELINE).write_text(header + "\n".join(lines) + "\n",
                                                encoding="utf-8")
    return len(lines)


def check_constitutional_intact(root=None):
    """Check 16. Every constitutional file still hashes to what the script recorded."""
    root = root or REPO_ROOT
    baseline = root / CONSTITUTIONAL_BASELINE
    if not baseline.is_file():
        return [(CONSTITUTIONAL_BASELINE, 1,
                 "no constitutional baseline on disk. Run "
                 "`python3 .claude/skills/brain-lint/scripts/lint.py "
                 "--write-constitutional-baseline` once to record the current state")]
    return [(rel, 1, msg) for rel, msg in
            compare_baseline(baseline.read_text(encoding="utf-8"),
                             constitutional_digests(root))]


BASELINE_CASES = [
    ("everything matches", 0, "aaa  CLAUDE.md\nbbb  .claude/rules/x.md\n",
     {"CLAUDE.md": "aaa", ".claude/rules/x.md": "bbb"}),
    ("a rule edited outside the script", 1, "aaa  CLAUDE.md\n", {"CLAUDE.md": "zzz"}),
    ("a rule file that appeared on its own", 1, "aaa  CLAUDE.md\n",
     {"CLAUDE.md": "aaa", ".claude/rules/new.md": "ccc"}),
    ("a rule file deleted outside the script", 1,
     "aaa  CLAUDE.md\nbbb  .claude/rules/x.md\n", {"CLAUDE.md": "aaa"}),
    ("comments and blank lines are not entries", 0,
     "# written by the script\n\naaa  CLAUDE.md\n", {"CLAUDE.md": "aaa"}),
    ("two files changed, two findings", 2, "aaa  CLAUDE.md\nbbb  .claude/rules/x.md\n",
     {"CLAUDE.md": "zzz", ".claude/rules/x.md": "yyy"}),
]

def selftest():
    """Prove both new checks on cases that must fire and cases that must not.

    A check is only as good as what it refuses to flag. `${VAR}`, `*.env`,
    `## Output` and a file-kind mention all have to pass clean, or the check
    becomes noise and gets ignored, which is the same as not having it.
    """
    repo = Repo(REPO_ROOT)
    rel = "05-projects/acme-rollout/03-execution/tasks/selftest.md"
    failures = 0
    for name, check, cases in (("backtick-should-be-link", check_backtick_links, BACKTICK_CASES),
                               ("wikilink-ambiguous", check_wikilink_ambiguous, WIKILINK_CASES),
                               ("mirror-fresh", check_mirror_fresh, MIRROR_CASES)):
        print(f"## {name}")
        for case in cases:
            # A case is (label, expected, text), or (label, expected, rel, text) when
            # the OUTCOME DEPENDS ON THE PATH. Both shapes stay in one list so the
            # path-sensitive cases sit next to the payload they share.
            label, expected, text = case[0], case[1], case[-1]
            got = len(check([Fixture(case[2] if len(case) == 4 else rel, text)], repo))
            ok = got == expected
            failures += 0 if ok else 1
            verb = "fires" if expected else "stays silent"
            print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
                  + ("" if ok else f"   (expected {expected}, got {got})"))
        print()

    print("## page-history")
    for label, expected, case_rel, text in PAGE_HISTORY_CASES:
        got = len(check_page_history([Fixture(case_rel, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## desk-link")
    for label, expected, case_rel, text in DESK_LINK_CASES:
        got = len(_desk_link_findings(case_rel, text))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## constitutional-intact")
    for label, expected, baseline_text, actual in BASELINE_CASES:
        got = len(compare_baseline(baseline_text, actual))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## banned-formulas")
    for label, expected, case_rel, text in BANNED_CASES:
        got = len(check_banned_formulas([Fixture(case_rel, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## audience")
    for label, expected, text in AUDIENCE_CASES:
        is_skill = "name:" in text
        got = len(check_audience([Fixture(rel, text, is_skill=is_skill)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## em-dash")
    for label, expected, text in EM_DASH_CASES:
        got = len(check_em_dashes([Fixture(rel, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## hard-wrap")
    for label, expected, wrel, text in HARD_WRAP_CASES:
        got = len(check_hard_wrap([Fixture(wrel, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## retired-field")
    for label, expected, is_skill, text in RETIRED_CASES:
        got = len(check_retired_fields([Fixture(rel, text, is_skill=is_skill)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## ground-wellformed")
    for label, expected, text in GROUND_CASES:
        got = len(check_ground([Fixture(rel, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## english-in-files")
    for label, expected, text in ITALIAN_CASES:
        got = len(_italian_lines("x.md", text))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## entity-timeline-order")
    for label, expected, text in TIMELINE_ORDER_CASES:
        got = len(_timeline_order_findings("x.md", text))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## entity-row-shape")
    for label, expected, text in ENTITY_ROW_SHAPE_CASES:
        got = len(_entity_row_findings("x.md", text))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## newest-first")
    for label, expected, text in ORDER_CASES:
        got = len(_order_findings("x.md", text))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## timeline-row-order")
    for label, expected, text in TIMELINE_ROW_ORDER_CASES:
        got = len(_timeline_row_order("x.md", text, ROOT_TIMELINES["log.md"]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## log-line-shape")
    for label, expected, spec, text in LOG_SHAPE_CASES:
        got = len(_timeline_shape("x.md", text, spec))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## legacy-quarantine")
    for label, expected, entries in LEGACY_QUARANTINE_CASES:
        got = len(_legacy_quarantine(entries))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## inbox-archived")
    for label, expected, rel_path, text in INBOX_CASES:
        got = len(check_inbox_archived([Fixture(rel_path, text)]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## frontmatter-profile")
    for label, expected, rel_path, filename, text in PROFILE_CASES:
        fixture = Fixture(rel_path, text, is_skill=(filename == "SKILL.md"))
        fixture.path = REPO_ROOT / rel_path
        got = len(check_frontmatter_profile([fixture]))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## gated-by-merge")
    _rules = _CODEOWNERS.parse(_CODEOWNERS.RULES_TEXT)
    for label, expected, rows in GATED_CASES:
        got = len(_gated_by_merge(rows, lambda f: bool(_CODEOWNERS.owners_of(f, _rules)), "2026-09-25"))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print("## --path")
    for label, expected, case_rel in PATH_SCOPE_CASES:
        got = len(collect_docs(REPO_ROOT / case_rel))
        ok = got == expected
        failures += 0 if ok else 1
        verb = "fires" if expected else "stays silent"
        print(f"  {'ok  ' if ok else 'FAIL'}  {verb:12}  {label}"
              + ("" if ok else f"   (expected {expected}, got {got})"))
    print()

    print(f"selftest: {failures} failure(s)")
    return 1 if failures else 0


def report(name, findings):
    if not findings:
        print(f"## {name}: clean")
        return
    print(f"## {name}: {len(findings)} finding(s)")
    for rel, line, message in findings:
        location = f"{rel}:{line}" if line else rel
        print(f"  {location}  {message}")


def main():
    parser = argparse.ArgumentParser(description="brain-lint deterministic checks")
    parser.add_argument("--path", default=".", help="lint this subtree only (relative to repo root)")
    parser.add_argument("--selftest", action="store_true",
                        help="prove the reference checks on cases that must and must not fire")
    parser.add_argument("--write-constitutional-baseline", action="store_true",
                        help="record the sha256 of every constitutional file. Called by "
                             "apply-constitutional.sh, never by hand")
    args = parser.parse_args()

    if args.selftest:
        return selftest()

    if args.write_constitutional_baseline:
        n = write_constitutional_baseline(REPO_ROOT)
        print(f"constitutional baseline written: {n} file(s)")
        return 0

    scope = (REPO_ROOT / args.path).resolve()
    if not scope.exists():
        print(f"brain-lint: no such path: {scope}", file=sys.stderr)
        return 2

    docs = collect_docs(scope)
    repo = Repo(REPO_ROOT)
    print("brain-lint, deterministic checks")
    print(f"repo:  {REPO_ROOT}")
    print(f"scope: {scope.relative_to(REPO_ROOT).as_posix() or '.'}  ({len(docs)} markdown files)")
    print()

    checks = [
        ("frontmatter", check_frontmatter(docs)),
        ("description", check_description(docs)),
        ("links", check_links(docs)),
        ("skill-folders", check_skill_folders(scope)),
        ("variant-folder", check_variant_folder(scope)),
        ("em-dash", check_em_dashes(docs)),
        ("tags", check_tags(docs)),
        ("retired-field", check_retired_fields(docs)),
        ("ground-wellformed", check_ground(docs)),
        ("inbox-archived", check_inbox_archived(docs)),
        ("backtick-should-be-link", check_backtick_links(docs, repo)),
        ("wikilink-ambiguous", check_wikilink_ambiguous(docs, repo)),
        ("desk-link", check_desk_link(docs)),
        ("legacy-inbound", check_legacy_inbound(docs)),
        ("legacy-quarantine", check_legacy_quarantine(scope)),
        ("log-line-shape", check_log_line_shape(scope)),
        ("newest-first", check_newest_first(scope)),
        ("entity-timeline-order", check_entity_timeline_order(scope)),
        ("timeline-row-order", check_timeline_row_order(scope)),
        ("entity-row-shape", check_entity_row_shape(scope)),
        ("english-in-files", check_english_in_files(docs)),
        ("audience", check_audience(docs)),
        ("banned-formulas", check_banned_formulas(docs)),
        ("frontmatter-profile", check_frontmatter_profile(docs)),
        ("mirror-fresh", check_mirror_fresh(docs)),
        ("constitutional-intact", check_constitutional_intact()),
        ("hard-wrap", check_hard_wrap(docs)),
        ("page-history", check_page_history(docs)),
        ("inbox-routed", check_inbox_routed(scope)),
        ("gated-by-merge", check_gated_by_merge(scope)),
        ("catalog", check_catalog(scope)),
    ]
    for name, findings in checks:
        report(name, findings)
        print()

    total = sum(len(findings) for _, findings in checks)
    print(f"total: {total} finding(s) across {len(checks)} checks")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
