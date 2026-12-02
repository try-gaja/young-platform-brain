#!/usr/bin/env bash
# Guard (PreToolUse on Bash). Blocks the small set of commands that are
# unrecoverable, not the ones that are merely untidy. A guard that cries wolf
# gets disabled, so this list stays short on purpose.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# GATE: fails CLOSED. A write that cannot be inspected is refused, because a gate
# that waves writes through when its interpreter is missing is the silent failure
# this resolver exists to end.
[ -n "$PY" ] || { brain_python_missing; echo "BLOCKED: the gate could not run." >&2; exit 2; }

"$PY" - << 'PYEOF'
import os, json, re, shlex, sys
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
cmd = (data.get("tool_input") or {}).get("command", "")
if not cmd:
    raise SystemExit(0)

DANGEROUS = [
    (r"\brm\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*[rf][a-zA-Z]*\s+/(\s|$)", "rm -rf on the filesystem root"),
    (r"\brm\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*[rf][a-zA-Z]*\s+~/?(\s|$)", "rm -rf on the home directory"),
    (r"\bgit\s+push\s+.*--force(?!-with-lease)", "git push --force (use --force-with-lease)"),
    # A push typed around git-bundle.sh and inbox-pr.sh is a push the CODEOWNERS gate never
    # read: both scripts push internally and are invoked as `bash .claude/hooks/...`, which
    # this string reader does not match. A command that merely QUOTES the verb is refused
    # too, so a commit message says "a push" and never spells it.
    (r"\bgit\s+push\b", "a push from the agent. Every push goes through .claude/hooks/git-bundle.sh "
     "or .claude/hooks/inbox-pr.sh, where the CODEOWNERS gate reads the commit"),
    (r"\bgit\s+reset\s+--hard\s+origin/", "git reset --hard against the remote, discards local work"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f[a-zA-Z]*d", "git clean -fd, deletes untracked files with no recovery"),
    (r"\bmkfs\b|\bdd\s+.*of=/dev/", "a disk-level write"),
    (r":\(\)\s*\{.*\|.*&.*\}", "a fork bomb"),
    (r"\bchmod\s+-R\s+777\s+/", "recursive 777 from the root"),
    # constitutional-gate.sh and the guard at the bottom of this file both refuse to
    # WRITE the constitutional tier, and a guard that stops the write and not the
    # delete lets `rm -rf` on .claude/rules/ exit 0. A deletion arrives on the remote
    # as a pull request removing every rule file, which is the pull request the local
    # gate exists to make unnecessary.
    #
    # Flags are optional on purpose. Removing one rule file by name produces the
    # same pull request as removing the folder, so the verb is what this row reads
    # and not the recursion.
    #
    # Nested CLAUDE.md door files are structural and stay reachable from the shell:
    # the class before the name refuses a slash, the same distinction CONSTITUTIONAL
    # makes below and for the same reason, `git mv 10-data/README.md
    # 10-data/CLAUDE.md` has to keep working. `.claude/rules` keeps the slash,
    # because it is legitimately reached through $CLAUDE_PROJECT_DIR.
    #
    # It reads the command STRING, so a command that merely quotes this shape is
    # refused too. One more occurrence of the mention-versus-target cost in this
    # file, accepted rather than narrowed away: write such a file with the Write or
    # Edit tool, or assemble the literal from pieces the way prove-gates.py does.
    # The run of arguments before the target is OPTIONAL, and that is not cosmetic:
    # with it required, `rm .claude/rules/x.md` passes because the separator class
    # has nothing left to match after \s+ has eaten the only space. Caught by the
    # two prover cases, not by reading the pattern.
    (r"\brm\s+(?:[^|;&\n]*[\s'\"=(/])?\.claude/rules"
     r"|\brm\s+(?:[^|;&\n]*[\s'\"=(])?(?:\./)?CLAUDE\.md",
     "an rm reaching the constitutional tier, .claude/rules/ or the root CLAUDE.md"),
]
for pattern, what in DANGEROUS:
    if re.search(pattern, cmd):
        sys.stderr.write(f"BLOCKED: this command is {what}. If it is genuinely intended, run it yourself outside the agent.\n")
        raise SystemExit(2)

# Constitutional tier, the shell half of the gate.
#
# constitutional-gate.sh denies Write and Edit on CLAUDE.md and .claude/rules/,
# but it matches TOOL calls: a constitutional change applied from a shell script
# never passes through it. This closes the ordinary shell routes. It does not
# close the shell, which is unbounded: the complete gate is CODEOWNERS plus
# branch protection on the remote.
#
# Reading is untouched. grep, cat, head, git diff and git log all pass.
#
# Two alternatives, not one, and the difference is a single slash. Constitutional
# tier is the ROOT CLAUDE.md, never a nested one: constitutional-gate.sh already
# says so and lets nested door files through on Write and Edit, and
# .claude/rules/security-baseline.md section 9 files them under structural. A
# single pattern allowing a slash before the name makes every nested door file
# unreachable from the shell, which stops `git mv 10-data/README.md
# 10-data/CLAUDE.md` for every top folder. So CLAUDE.md matches at a word start
# or after `./` only, while .claude/rules/ keeps the slash, because it is
# legitimately reached through $CLAUDE_PROJECT_DIR.
# `>` joins the characters that may precede a protected name. A redirect written with no
# space, `>CLAUDE.md` or `>>.claude/rules/x.md`, would otherwise never reach the redirect
# pattern at all, because this pre-filter would not see the path.
CONSTITUTIONAL = (
    r"(?:^|[\s'\"=(>])(?:\./)?CLAUDE\.md"
    r"|(?:^|[\s/'\"=(>])\.claude/rules/"
)
WRITES = [
    # (?<!-) so the arrow in a markdown link, "-> [label](path)", is not a redirect.
    #
    # Every negated class below excludes \n, and the run after a redirect is
    # [ \t] rather than \s, for one reason: a write target sits on the SAME LINE
    # as the verb that writes it. A class that crosses newlines reads the BODY of
    # a heredoc as the destination, so `cat > desk/README.md <<EOF` followed three
    # lines later by a link to a door file is refused as a write to that door.
    # It is the same defect class as the mention-vs-target bug: the guard matches
    # a surface instead of resolving the thing it protects.
    #
    # The redirect TARGET is the first token after the redirect sign, and nothing past it.
    # A pattern that runs to the end of the line reads any `>` as a redirect onto every
    # protected path named later on that line: the `>` closing the address in a commit
    # signature, `Co-Authored-By: X <noreply@anthropic.com>`, followed by the rule file
    # the commit carries, refuses the commit of a sanctioned apply. A quoted target,
    # `> "$R/CLAUDE.md"`, and a target with no space, `>./CLAUDE.md`, are still one token
    # and still block.
    (r"(?<![-=])>>?\|?[ \t]*[\"']?[^\s|&;<>\"']*(?:CLAUDE\.md|\.claude/rules/)", "a shell redirect"),
    (r"\btee\b[^|;&\n]*(?:CLAUDE\.md|\.claude/rules/)", "tee"),
    (r"\b(?:cp|mv|install|rsync)\b[^|;&\n]*(?:CLAUDE\.md|\.claude/rules/)", "a copy or a move"),
    (r"\bsed\b[^|;&\n]*-i", "sed in place"),
    (r"\b(?:truncate|touch)\b[^|;&\n]*(?:CLAUDE\.md|\.claude/rules/)", "truncate or touch"),
    (r"\bgit\s+(?:checkout|restore|stash)\b[^|;&\n]*(?:CLAUDE\.md|\.claude/rules/)", "a git restore"),
    (r"\.write_text\s*\(|open\s*\([^)]*['\"][wa]\+?['\"]", "a python write"),
    (r"\bperl\b[^|;&\n]*-[a-z]*i", "perl in place"),
]
# The two patterns above that carry no path of their own (a python write, sed and
# perl in place) match anywhere in the command, so on their own they block a script
# that merely NAMES a rule file while writing somewhere else, a patch to lint.py that
# quotes a rule filename among them. These two resolve the target instead of the mention.
PATH_AGNOSTIC = {"a python write", "sed in place", "perl in place"}
# The copy and move family does NOT join the set above, because its target is
# positional rather than syntactic: the destination is the last argument. It gets
# its own resolver, copy_targets_constitutional() below. The bare pattern fires
# whether the protected path is the SOURCE or the DESTINATION, and a copy FROM a
# protected file writes nothing protected, so refusing it is a refusal of a read:
# copying an old door file into an archive folder is blocked, and the block is wrong.
# Another occurrence of the mention-vs-target defect in this file.
COPY_MOVE = "a copy or a move"
WRITE_VERB = re.compile(
    # `open(` must carry a WRITE MODE to count as a write verb. Bare `open(` matches
    # `open(".claude/rules/x.md").read()`, a pure READ, and blocks it, which stops the
    # sanctioned route itself: generating a proposal whose only write target is
    # 08-inbox/. This is the same predicate the WRITES table two definitions above
    # already uses for "a python write", so the two agree instead of contradicting
    # each other. Same defect class as the mention-vs-target bug: the guard matched a
    # surface instead of resolving the thing.
    r"\.write_text\s*\(|open\s*\([^)]*['\"][wa]\+?['\"]"
    r"|\bsed\b[^|;&]*-[a-z]*i|\bperl\b[^|;&]*-[a-z]*i"
    # A redirect is `>` or `>>`, never the `>` that closes an HTML comment.
    # Bare `>>?` matches the `-->` of `<!-- APPLY: .claude/rules/x.md -->`, which
    # is the marker apply-constitutional.sh REQUIRES, so the guard would block the
    # one format sanctioned for changing these files. Same lookbehind the WRITES
    # table above already carries, and it also excludes `->` and `=>`.
    r"|(?<![-=])>>?|\btee\b")


def split_args(statement):
    """(verb found, positional arguments after it). shlex, but an unbalanced quote
    must never crash the guard.

    The first half of the pair is what separates a COPY from a sentence about one.
    `\\b(?:cp|mv)\\b` matches inside backticks, and a log line quoting
    `` `cp x/CLAUDE.md .claude/` `` tokenises to `` `cp `` , whose basename is not the
    verb, so no destination is found; without this flag the caller reads "no destination"
    as "unresolvable, refuse" and blocks a write to log.md that merely describes a copy.
    Another occurrence of the mention-versus-target defect in this file.
    """
    try:
        parts = shlex.split(statement)
    except ValueError:
        parts = statement.split()
    verbs = ("cp", "mv", "install", "rsync")
    out, seen_verb = [], False
    for part in parts:
        if not seen_verb:
            # skip everything up to and including the verb: sudo, env, the verb itself
            if os.path.basename(part) in verbs:
                seen_verb = True
            continue
        if part.startswith("-"):
            continue
        out.append(part)
    return seen_verb, out


# The copy family needs a WIDER pre-filter than CONSTITUTIONAL, and only for the
# pre-filter. CONSTITUTIONAL refuses a slash before CLAUDE.md on purpose, so a nested
# door file stays reachable from the shell, but that also makes the guard blind to
# `cp ~/somewhere/gtm/CLAUDE.md .claude/`, whose SOURCE carries the slash while the
# thing it creates carries none: the statement never reaches copy_targets_constitutional.
# Widening here is safe because this function does not stop at the mention: it
# resolves the destination before answering.
CONSTITUTIONAL_MENTION = (
    r"(?:^|[\s/'\"=(])(?:\./)?CLAUDE\.md"
    r"|(?:^|[\s/'\"=(])\.claude/rules/"
)


def copy_creates_root_door(dest, sources):
    """True when `cp <src>/CLAUDE.md <dir>` would create a CONSTITUTIONAL door file.

    `<dir>/CLAUDE.md` is constitutional in exactly two directories, and the tier is
    read from the destination rather than from the filename:

      - the REPO ROOT, because the root door file IS the constitution
      - `.claude/`, which naming-and-paths.md section 3 says takes no nested door file
        at all, so anything landing there is either the constitution in the wrong place
        or a file the tree forbids

    Every other directory takes a NESTED door file, which is structural tier and which
    constitutional-gate.sh lets through on Write and Edit. Blocking those is the cost
    of the simpler check and it is refused: a guard that stops
    `cp 02-wiki/CLAUDE.md 03-entities/` is stopping ordinary structural work, which is
    the mention-versus-target defect this file records more than once. Naming the
    destination file explicitly is always free.
    """
    if not any(os.path.basename(src) == "CLAUDE.md" for src in sources):
        return False
    if not (dest.endswith("/") or os.path.isdir(dest)):
        return False
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    plain = os.path.expanduser(dest.rstrip("/") or "/")
    plain = plain.replace("${CLAUDE_PROJECT_DIR}", root).replace("$CLAUDE_PROJECT_DIR", root)
    try:
        if os.path.realpath(plain) == os.path.realpath(root):
            return True
    except OSError:
        return True  # unresolvable destination: refuse, never guess allow
    return os.path.basename(plain) == ".claude"


def copy_targets_constitutional(command):
    """True when a cp/mv/install/rsync would WRITE a constitutional path.

    A copy's destination is POSITIONAL: it is the last argument of the statement.
    Two ways it can be constitutional, and only two:

      1. the destination itself is CLAUDE.md or sits under .claude/rules/
      2. the destination is a DIRECTORY in which `CLAUDE.md` would BE the
         constitution, which is the repo root or `.claude/`. See
         copy_creates_root_door.

    Anything else is a copy FROM a protected path, or a copy of a door file into a
    folder that takes a nested one. Neither writes anything protected, and reading
    these files is explicitly not restricted.

    When the destination cannot be read off the statement at all, the answer is
    True. A guard that cannot resolve its target refuses; it never guesses allow.
    """
    for statement in re.split(r"[|;&\n]", command):
        if not re.search(r"\b(?:cp|mv|install|rsync)\b", statement):
            continue
        if not re.search(CONSTITUTIONAL_MENTION, statement):
            continue
        seen_verb, args = split_args(statement)
        if not seen_verb:
            continue  # the verb was quoted prose, not a command. Nothing is copied
        if len(args) < 2:
            return True  # no destination expressed: unresolvable, so refuse
        sources, dest = args[:-1], args[-1]
        if re.search(CONSTITUTIONAL, " " + dest):
            return True
        if copy_creates_root_door(dest, sources):
            return True
    return False


def targets_constitutional(command):
    """True when a constitutional path is plausibly the TARGET of a write."""
    lines = command.splitlines()

    # 1. same statement: path and write verb on one line.
    for line in lines:
        if re.search(CONSTITUTIONAL, line) and WRITE_VERB.search(line):
            return True

    # 2. through a variable: name = <...constitutional path...>, then name is written.
    assigned = set()
    for line in lines:
        m = re.match(r"\s*([A-Za-z_]\w*)\s*=", line)
        if m and re.search(CONSTITUTIONAL, line):
            assigned.add(m.group(1))
    for name in assigned:
        if re.search(rf"\b{re.escape(name)}\s*\.\s*write_text\s*\(", command):
            return True
        if re.search(rf"open\s*\(\s*{re.escape(name)}\b", command):
            return True
        if re.search(rf"(?<![-=])>>?\s*[\"']?\$?\{{?{re.escape(name)}\b", command):
            return True

    return False


# ---------------------------------------------------------------------------
# The BLIND SWEEP family. A rename that sweeps hundreds of references through find
# piped into a stream editor can rewrite constitutional files with every gate silent.
#
# Everything below this file's CONSTITUTIONAL guard starts from re.search on the
# command STRING, so the command has to NAME the thing it is about to write. A
# sweep does not: `find . -name '*.md' | xargs sed -i ''` names `.` and `*.md`,
# assembles every path at runtime, and reaches CLAUDE.md with nothing to match on.
# That shape is not fixable by reading the TARGET. What is readable is the SHAPE: an
# in-place writer whose path set comes from a producer the command does not enumerate.
#
# The test is one property and it composes with the guard below instead of
# duplicating it. A sweep must MENTION both constitutional roots. Mention them as
# an exclusion and this check passes, which is the whole ask: you thought about
# them. Mention them as an inclusion and the guard below blocks you, because then
# the command does name what it writes. Naming is the only state we can read, so
# naming is what we require, and neither check has to understand exclusion syntax.
#
# The cost is stated rather than discovered later. This family reads the command
# text, so a command that merely CONTAINS the sweep shape is blocked too: a heredoc
# writing a test case, or a document quoting the pattern. That is the mention-vs-
# target defect taken from the other side, and it is accepted instead of narrowed
# away, because every remedy is cheap and none of them weakens the check. Edit the
# file with the Write or Edit tool, or assemble the string from pieces the way
# prove-gates.py does. Narrowing the pattern to guess at quoting would trade a
# real detection for a convenience.
BLIND_WRITER = re.compile(
    r"\b(?:sed|gsed)\b[^|;&\n]*\s-[a-zA-Z]*i\b"
    r"|\b(?:perl|ruby)\b[^|;&\n]*\s-[a-zA-Z]*i\b")
PATH_PRODUCER = re.compile(
    r"\bxargs\b"
    r"|\bfind\b[^|;&\n]*-exec\b"
    r"|\|\s*while\s+read\b"
    r"|\$\(\s*(?:find|ls|grep|rg|git\s+ls-files)\b"
    r"|`\s*(?:find|ls|grep|rg)\b")

if (BLIND_WRITER.search(cmd) and PATH_PRODUCER.search(cmd)
        and "apply-constitutional.sh" not in cmd
        and not (re.search(r"\.claude/rules", cmd) and re.search(r"CLAUDE\.md", cmd))):
    sys.stderr.write(
        "BLOCKED: this is a WRITE SWEEP over a path set the command does not spell out.\n"
        "An in-place writer fed by find, xargs or a command substitution resolves its\n"
        "targets at runtime, so nothing here can tell whether CLAUDE.md and\n"
        ".claude/rules/ are among them. A sweep of exactly this shape can rewrite\n"
        "constitutional files with no gate firing.\n"
        "\n"
        "Name both constitutional roots in the command and this check passes:\n"
        "  find . -type f -name '*.md' \\\n"
        "    -not -path './.claude/rules/*' -not -name 'CLAUDE.md' ... \n"
        "\n"
        "If the sweep is MEANT to reach them, it goes through a proposal:\n"
        "  .claude/hooks/apply-constitutional.sh <proposal> [--yes]\n"
        "Run the find alone first, with -print and no writer, to see what it matches.\n"
        "\n"
        "Editing a FILE that merely contains this pattern is not a sweep: this check\n"
        "reads the command text and cannot tell a quote from an execution. Use the\n"
        "Write or Edit tool for that, or build the string from pieces.\n")
    raise SystemExit(2)


# A constitutional path sitting inside an EXCLUSION flag is a mention, never a
# target: `-not -path './.claude/rules/*'` protects the file, it does not write it.
# Without this, the escape hatch the BLIND SWEEP message hands you is blocked by the
# guard below, and a check whose only remedy is refused is a wall. Another occurrence
# of the mention-vs-target defect in this file, and the one where the mention is
# somebody doing the right thing.
EXCLUSION = re.compile(
    r"(?:!\s+)?-not\s+-(?:path|name|iname|wholename)\s+\S+"
    r"|!\s+-(?:path|name|iname|wholename)\s+\S+"
    r"|--exclude(?:-dir)?=\S+"
    r"|-path\s+\S+\s+-prune")


def strip_exclusions(text):
    """The command with its exclusion clauses blanked out.

    Blanked rather than deleted, so every offset the callers rely on is preserved
    and a scrub can never splice two unrelated fragments into a new match.
    """
    return EXCLUSION.sub(lambda m: " " * len(m.group(0)), text)


cmd_targets = strip_exclusions(cmd)

# The copy family gets its own way in, because the thing it creates can be
# constitutional while nothing written in the command is. See CONSTITUTIONAL_MENTION.
if ((re.search(CONSTITUTIONAL, cmd_targets) or copy_targets_constitutional(cmd_targets))
        and "apply-constitutional.sh" not in cmd):
    for pattern, what in WRITES:
        if not re.search(pattern, cmd):
            continue
        if what in PATH_AGNOSTIC and not targets_constitutional(cmd_targets):
            continue
        if what == COPY_MOVE and not copy_targets_constitutional(cmd_targets):
            continue
        if True:
            sys.stderr.write(
                f"BLOCKED: this command reaches a CONSTITUTIONAL path ({what}).\n"
                f"CLAUDE.md and .claude/rules/ are never written by an agent, from a tool\n"
                f"or from a shell. Propose the exact diff, get an ok on THAT diff, write the\n"
                f"full new text into 08-inbox/policy/, then apply with:\n"
                f"  .claude/hooks/apply-constitutional.sh <proposal> [--yes]\n"
                f"Reading these files is not restricted.\n")
            raise SystemExit(2)
PYEOF
exit $?
