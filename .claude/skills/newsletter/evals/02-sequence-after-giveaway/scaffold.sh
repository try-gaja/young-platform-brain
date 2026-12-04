#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD` into an empty
# folder, never the live repo, which is refused by its .git.
# The skill texts and the eval cases stay out, so the run without the skill finds no
# procedure to read and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case's input, Acme data ---
cat > 02-wiki/02-demand-generation/01-context/04-content/pillars.md <<'EOF'
---
status: emergent
scope: company
description: "The three themes, and each founder's viewpoint"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Pillars

**Acme's content has three pillars, and every post belongs to one of them and to one of its subtopics.**

| Pillar | Name | Objective |
|---|---|---|
| P1 | The first call | the reader recognises where their deals die |
| P2 | Qualification as a system | the reader understands how Acme qualifies in three checks |
| P3 | Building the sales team | the reader trusts the founders who sold it first |
EOF
cat > 02-wiki/02-demand-generation/01-context/04-content/funnel.md <<'EOF'
---
status: emergent
scope: company
description: "What a post asks at each stage, and the week"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Funnel

**Each stage asks one thing: TOFU a comment, MOFU the giveaway, BOFU a DM to the author.**

| Stage | What the post does | Pillar | Where it sends the reader |
|---|---|---|---|
| TOFU | the reader recognises a problem | P1, P3 | the comments |
| MOFU | the reader takes the giveaway | P2, P1 | the three-checks demo checklist |
| BOFU | the reader evaluates Acme | P2 | a DM to the author, or a 20-minute call |

## Giveaways

1. The three-checks demo checklist, a one-page PDF, tied to subtopic 2.1.
EOF
cat > 02-wiki/01-product-marketing/01-context/01-messaging/faq.md <<'EOF'
---
status: emergent
scope: company
description: "The questions that decide a first conversation"
last-reviewed: 2026-11-20
tags: [marketing]
related: []
---

# FAQ

**The questions that decide whether Acme is worth a conversation.**

| Question | Answer |
|---|---|
| Why not the CRM we already use? | The CRM stores the deal; Acme decides whether the demo should happen at all. |
| Who on our side runs it? | The Head of Sales, about one hour a week. |
EOF

mkdir -p 12-workspace/01-workstreams/content/01-knowledge
cat > 12-workspace/01-workstreams/content/01-knowledge/voice.md <<'EOF'
---
status: emergent
scope: personal
description: "The operator's writing voice"
last-reviewed: 2026-11-20
tags: [voice]
related: []
---

# Voice

1. Short sentences, one idea each.
2. No exclamation marks.
3. Numbers before adjectives.
4. Sign off as Marco.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
