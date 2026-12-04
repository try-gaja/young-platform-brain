#!/usr/bin/env python3
"""fileref.py, the one predicate: does this string point at ONE specific file?

Two consumers import it, the wiki-link sweep and the brain-lint checks
`backtick-should-be-link` and `wikilink-ambiguous`. It is written once because
two copies of a predicate diverge, and defects of exactly that shape are how a
sweep and a check stop agreeing about the same string.

Resolution follows `lint.py:link_resolves`, the same three ways a reader
resolves a pointer: from the repo root, relative to the file doing the
pointing, and by bare filename when that name is unique in the repo.

Three answers, and the two that are not `resolved` carry as much information as
the one that is:

    resolved         exactly one file on disk answers to this string
    ambiguous        a bare name several files answer to. README.md is many files
    not-a-reference  a glob, a placeholder, a variable, a space, or nothing

The index is built from git, not from the filesystem walk `link_resolves` does.
A git-ignored file exists on this machine and on no other, so `.operator`
resolving here would produce a link that breaks for the next operator.

    from fileref import Repo
    repo = Repo()
    repo.resolve("05-projects/CLAUDE.md").kind          # resolved
    repo.resolve("README.md").kind                      # ambiguous, many owners
    repo.resolve("*.env").kind                          # not-a-reference
"""

import re
import subprocess
from collections import namedtuple
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

RESOLVED = "resolved"
AMBIGUOUS = "ambiguous"
NOT_A_REFERENCE = "not-a-reference"

#: kind is one of the three above. `path` is the repo-relative path when the
#: kind is `resolved`, None otherwise. `owners` lists every candidate when the
#: kind is `ambiguous`, so a caller can print what it is ambiguous between.
Reference = namedtuple("Reference", ("kind", "path", "owners"))

NOT_A_REFERENCE_RESULT = Reference(NOT_A_REFERENCE, None, ())

# A glob, a template placeholder, a shell variable or a space. Any of them and
# the string is describing a shape, not pointing at a file. This is the rule
# that makes the sweep self-limiting: `*.env` and `${VAR}` are never touched
# because they cannot resolve, not because a list exempts them.
REJECT = re.compile(r"[\s*?\[\]{}<>|$`\\]")
EXTERNAL = re.compile(r"^(https?:|mailto:|tel:|ftp:|#)")

SKIPPED_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
# Under `.claude/` these cannot be a path part: `telemetry` alone would eat the tracked
# `10-data/kpis/telemetry/`. `.obsidian/` keeps its root form for a machine whose editor
# override is not set.
SKIPPED_PREFIXES = (".claude/telemetry/", ".claude/obsidian/", ".obsidian/")

# A single-backtick span. The lookarounds keep double-backtick spans out, where
# the content is a literal backtick and never a path.
BACKTICK = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
FENCE = re.compile(r"^\s*(```|~~~)")
# A markdown link is already a pointer. A backtick inside its label is decoration
# on a link that exists, and rewriting it nests brackets into `[[[x]]](y)`.
MD_LINK_SPAN = re.compile(r"\[[^\]\n]*\]\([^)\s\n]*\)")


def backtick_spans(text):
    """Yield (line number, line, backticked content) for live prose only.

    Frontmatter is configuration, a fenced block is code by definition, and a
    markdown link already points somewhere. None of the three is a place where a
    backtick could be a reference waiting to become one.

    It lives beside the predicate because both consumers need exactly this pair:
    the sweep converts what it finds, `brain-lint` flags it. A second copy of the
    scanner would drift from a second copy of the predicate, twice over.
    """
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.strip() in ("---", "..."):
                start = index + 1
                break
    inside_fence = False
    for number, line in enumerate(lines[start:], start=start + 1):
        if FENCE.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        taken = [m.span() for m in MD_LINK_SPAN.finditer(line)]
        for match in BACKTICK.finditer(line):
            if any(lo <= match.start() and match.end() <= hi for lo, hi in taken):
                continue
            yield number, line, match.group(1)


def tracked_files(repo_root=REPO_ROOT):
    """Every file that exists for EVERY operator, repo-relative and sorted.

    Tracked plus untracked-not-ignored, which is what a fresh clone would carry
    once the working tree is written. Staged deletions are dropped by the
    on-disk check, so a file git still lists and the sweep can no longer read is
    not a link target.

    Falls back to a filesystem walk when git is unavailable, and then a
    git-ignored file can slip in. That is a degraded mode, not the contract.
    """
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "ls-files", "--cached", "--others",
             "--exclude-standard", "-z"],
            capture_output=True, text=True, check=True,
        )
        names = [n for n in proc.stdout.split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = [p.relative_to(repo_root).as_posix()
                 for p in repo_root.rglob("*")
                 if p.is_file()
                 and not p.relative_to(repo_root).as_posix().startswith(SKIPPED_PREFIXES)
                 and not any(part in SKIPPED_DIRS
                             for part in p.relative_to(repo_root).parts)]
    seen = {}
    for name in names:
        if (repo_root / name).is_file():
            seen[name] = True
    return sorted(seen)


class Repo:
    """The file index, built once and asked many times.

    `link_resolves` runs an rglob per bare name, which is fine for a few
    hundred links and quadratic for a sweep. Same three answers, one walk.
    """

    def __init__(self, repo_root=REPO_ROOT, files=None):
        self.root = Path(repo_root)
        self.files = list(files) if files is not None else tracked_files(self.root)
        self.paths = set(self.files)
        self.by_name = {}
        for rel in self.files:
            self.by_name.setdefault(Path(rel).name, []).append(rel)

    def owners_of(self, name):
        """Every file answering to this bare name. The ambiguity detector."""
        return tuple(self.by_name.get(name, ()))

    def resolve(self, target, from_path=None, extension_optional=True):
        """Answer the predicate for one string.

        `from_path` is the file the string was read from, repo-relative or
        absolute, and it is what makes the second resolution way possible.
        `extension_optional` mirrors the wiki-link affordance where `[[page]]`
        finds `page.md`. Callers reading backticks pass False, because a bare
        prose word is not a path just because a markdown file shares its name.
        """
        clean = self.clean(target)
        if clean is None:
            return NOT_A_REFERENCE_RESULT

        candidates = [clean]
        if extension_optional and not Path(clean).suffix:
            candidates.append(clean + ".md")

        # 1. from the repo root
        for candidate in candidates:
            if candidate in self.paths:
                return Reference(RESOLVED, candidate, ())

        # 2. relative to the file doing the pointing
        base = self._base_of(from_path)
        if base is not None:
            for candidate in candidates:
                rel = self._normalise(f"{base}/{candidate}" if base else candidate)
                if rel and rel in self.paths:
                    return Reference(RESOLVED, rel, ())

        # 3. by path suffix, the Obsidian way, and the one that can be ambiguous.
        # A bare name is the one-segment case of it: `README.md` matches many files
        # and is ambiguous, `plan/README.md` matches one and is not.
        for candidate in candidates:
            owners = self.suffix_owners(candidate)
            if len(owners) == 1:
                return Reference(RESOLVED, owners[0], ())
            if len(owners) > 1:
                return Reference(AMBIGUOUS, None, owners)

        return NOT_A_REFERENCE_RESULT

    def suffix_owners(self, candidate):
        """Files whose path ends with this string, on a segment boundary.

        `plan/README.md` must not match `myplan/README.md`, so the boundary is
        part of the comparison and not an afterthought.
        """
        if "/" not in candidate:
            return self.owners_of(candidate)
        tail = "/" + candidate
        return tuple(rel for rel in self.files if rel.endswith(tail))

    def is_reference(self, target, from_path=None, extension_optional=True):
        """True only for `resolved`. Ambiguous is not a pointer at one file."""
        return self.resolve(target, from_path, extension_optional).kind == RESOLVED

    def names_a_kind(self, target):
        """True when a BARE name is owned by several files, so the prose means a SPECIES.

        This is a judgment about the SENTENCE and not about resolution, which is
        why it is separate from `resolve`. "The timeline goes in the entity's
        `history.md`" describes a shape; the reader is not being sent anywhere.
        Resolution would answer it anyway, twice over and both times wrongly:
        `CLAUDE.md` matches the root constitution exactly, and `MEMORY.md` read
        from `07-memory/CLAUDE.md` matches the sibling. Converting either turns a
        statement about a file kind into a claim about one document, and that puts
        the operator's Mistakes log inside company memory in the very table that
        exists to keep the two apart.

        A full path is never a kind: `[[07-memory/MEMORY.md]]` says which one.
        """
        clean = self.clean(target)
        if clean is None or "/" in clean:
            return False
        return len(self.owners_of(clean)) > 1

    def clean(self, target):
        """Strip what a link carries around the path, or refuse the string.

        Public because a caller wanting to tell a dead pointer from a word in
        backticks needs the same normalisation, and a second copy of it is the
        divergence this module exists to prevent.
        """
        if not isinstance(target, str):
            return None
        raw = target.strip()
        if not raw or EXTERNAL.match(raw) or "://" in raw:
            return None
        # `~/Desktop/old-workspace/CLAUDE.md` is another workspace and `/query` is
        # a slash command. Neither is a path inside this repo, and resolving either
        # by suffix would point a link at a file that merely shares a name.
        if raw[0] in "~/":
            return None
        raw = raw.split("#")[0].split("?")[0].strip().rstrip("/")
        if not raw or REJECT.search(raw):
            return None
        normalised = self._normalise(raw)
        return normalised or None

    @staticmethod
    def _normalise(path):
        """Collapse `.` and `..` without touching the disk. Escapes return ''."""
        parts = []
        for part in path.split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                if not parts:
                    return ""
                parts.pop()
                continue
            parts.append(part)
        return "/".join(parts)

    def _base_of(self, from_path):
        """The repo-relative folder of the linking file, or None."""
        if from_path is None:
            return None
        path = Path(from_path)
        if path.is_absolute():
            try:
                path = path.relative_to(self.root)
            except ValueError:
                return None
        return path.parent.as_posix().strip(".")
