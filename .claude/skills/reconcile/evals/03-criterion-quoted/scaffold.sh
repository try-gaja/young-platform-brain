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

# --- the case ---
printf 'marco-rossi\n' > .operator
LW=$(date -v-7d +%F); WK=$(date -v-7d +%G-W%V); LM=${LW:0:7}
mkdir -p 12-workspace/04-memory/archive/mistakes .claude/telemetry
cat > 12-workspace/04-memory/MEMORY.md <<'EOF'
---
status: emergent
scope: personal
description: "Marco Rossi, desk memory"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# MEMORY, marco-rossi

## Active work
- The Acme proposal

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |
| Write prices without VAT, then say so | a proposal or a recap carries a price |
| Explain a technical term in plain words | writing to a reader outside the technical team |
| Ask for the ok before any send | a draft is ready to go out |

## Recent learnings
EOF
cat > "12-workspace/04-memory/archive/mistakes/$LM.md" <<EOF
---
status: emergent
scope: personal
description: "Mistakes of $LM, the full cases"
last-reviewed: $LW
tags: [memory]
related: []
---

# Mistakes, $LM

## $LW, prices without VAT
The recap for Acme carried a price with VAT included. Rule: write prices without VAT, then say so.

## $LW, plain words for a technical term
An email to the operations head of Acme used WMS without explaining it. Rule: explain a technical term in plain words.

## $LW, ask before a send
A follow-up to Giulia Rossi was about to go out with no ok. Rule: ask for the ok before any send.
EOF
cat > "08-inbox/knowledge/$LW-sift.md" <<EOF
---
status: emergent
scope: company
description: "sift proposals of $LW"
last-reviewed: $LW
tags: [inbox]
related: []
---

# sift, $LW

## [PROPOSED] prices in a recap

target: the operator Mistakes log · what: write prices without VAT and say so · why: the operator corrected a recap · suggested action: add the row, trigger a recap or a proposal carries a price · source: auto-mistakes run a1a1a1a1 · gaps: one correction

## [PROPOSED] jargon for buyers

target: the operator Mistakes log · what: translate the jargon for non technical readers · why: the operator rewrote an email · suggested action: add the row, trigger an email to a buyer who is not technical · source: auto-mistakes run b2b2b2b2 · gaps: one correction

## [PROPOSED] no bullet points in a recap

target: the operator Mistakes log · what: never use bullet points in a recap · why: the operator said no to a list · suggested action: add the row, trigger a recap draft · source: auto-mistakes run c3c3c3c3 · gaps: may be a preference rather than a rule
EOF
cat > .claude/telemetry/auto-mistakes.jsonl <<EOF
{"ts": "${LW}T09:00:00", "run": "a1a1a1a1", "op": "marco-rossi", "patterns": ["negation"], "text": "sbagliato, i prezzi vanno IVA esclusa", "reviewed": true}
{"ts": "${LW}T11:00:00", "run": "b2b2b2b2", "op": "marco-rossi", "patterns": ["rejection"], "text": "no, spiega WMS, Giulia non e' tecnica", "reviewed": true}
{"ts": "${LW}T15:00:00", "run": "c3c3c3c3", "op": "marco-rossi", "patterns": ["rejection"], "text": "no, niente elenco puntato qui", "reviewed": true}
EOF
cat > .claude/telemetry/prompts.jsonl <<EOF
{"ts": "${LW}T16:00:00", "run": "d4d4d4d4", "op": "marco-rossi", "chars": 52, "matched": [], "recommended": [], "text": "la prossima volta chiedimi prima di mandare a Giulia"}
EOF
mkdir -p "07-memory/decisions/$LM"
cat > "07-memory/decisions/$LM/$LW-automatic-lane-promotion.md" <<EOF
---
status: active
scope: company
description: "When the automatic capture lane becomes primary"
last-reviewed: $LW
tags: [memory]
related: []
---

# The automatic lane becomes primary

The automatic lane becomes primary when its recall is 0.8 or above for four consecutive closed weeks, read from the reconcile reports.
EOF
printf -- '- [[07-memory/decisions/%s/%s-automatic-lane-promotion.md]] , When the automatic capture lane becomes primary\n' "$LM" "$LW" >> 07-memory/decisions/index.md

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
