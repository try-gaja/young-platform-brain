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
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-10

cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-10/2026-10-06-first-call.md <<'EOF'
---
status: published
scope: personal
description: "Where our deals died"
last-reviewed: 2026-10-06
tags: [post]
related: []
date: 2026-10-06
pillar: P1
subtopic: "1.1"
format: N2
---

# Where our deals died

We read our last 40 lost deals. 26 of them never had a second meeting. The first call ended without the buyer naming the problem in their own words.
EOF

cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-10/2026-10-14-three-checks.md <<'EOF'
---
status: published
scope: personal
description: "Three checks before a demo"
last-reviewed: 2026-10-14
tags: [post]
related: []
date: 2026-10-14
pillar: P2
subtopic: "2.1"
format: N2
---

# Three checks before a demo

We run a demo only when the champion named the problem, the signer is on the invite, and the renewal date of the current tool is known.
EOF

cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-10/2026-10-23-first-seller.md <<'EOF'
---
status: published
scope: personal
description: "Why the founders sold the first twenty deals"
last-reviewed: 2026-10-23
tags: [post]
related: []
date: 2026-10-23
pillar: P3
subtopic: "3.1"
format: N2
---

# Why the founders sold the first twenty deals

Before hiring a seller we closed twenty deals ourselves and wrote down every question the buyers asked. That document became the onboarding of our first hire.
EOF

cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-10/2026-10-29-discounting.md <<'EOF'
---
status: draft
scope: personal
description: "Why we stopped discounting"
last-reviewed: 2026-10-29
tags: [post]
related: []
date: 2026-10-29
pillar: P2
subtopic: "2.1"
format: N2
---

# Why we stopped discounting

Draft, not published yet. We stopped giving discounts at the end of the quarter.
EOF

mkdir -p 12-workspace/01-workstreams/content/02-artifacts/newsletters/2026-10
cat > 12-workspace/01-workstreams/content/02-artifacts/newsletters/2026-10/2026-11-01-october-issue.md <<'EOF'
---
status: emergent
scope: personal
description: "Issue, October 2026"
last-reviewed: 2026-11-01
tags: [content]
related: []
---

# October: where deals die

Subject: Where our deals died in October
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
