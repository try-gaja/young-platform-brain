#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD`
# into an empty folder, never the live repo, which is refused by its .git.
# The skill texts and the eval cases stay out, so the run without the skill finds no
# procedure to read and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case input, Acme data ---
mkdir -p '03-entities/people/team'
cat > '03-entities/people/team/sara-verdi.md' <<'SEED'
---
status: emergent
scope: company
description: "Sara Verdi, account executive on our team"
last-reviewed: 2026-11-20
tags: [people]
related: []
---

# Sara Verdi

Account executive. Runs the deals of the logistics segment.
SEED
mkdir -p '09-sources/call-summaries/2026-11'
cat > '09-sources/call-summaries/2026-11/2026-11-21-internal-sales-weekly.md' <<'SEED'
---
status: emergent
scope: company
description: "Internal call, the sales weekly"
last-reviewed: 2026-11-21
tags: [call-summary]
related: []
type: internal
subcase: weekly
schema-version: 2
date: 2026-11-21
participants: [Sara Verdi (Account Executive), Paolo Gallo (Sales Manager)]
source: notetaker:weekly-2026-11-21
---

# Sales weekly: three deals reviewed, Acme demo prepared

## What happened
Sara and Paolo reviewed the open deals and agreed the demo plan for Acme.

## Provenance
- notetaker:weekly-2026-11-21, 30 minutes.
SEED
mkdir -p '12-workspace/06-sources/raw'
cat > '12-workspace/06-sources/raw/2026-11-21-weekly-transcript.txt' <<'SEED'
# Sales weekly, 2026-11-21
[00:00:05] Paolo Gallo: Morning Sara, three deals today.
[00:00:12] Sara Verdi: Acme first, the demo is on the 27th.
[00:03:40] Paolo Gallo: Fine, and Globex is still waiting on legal.
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
