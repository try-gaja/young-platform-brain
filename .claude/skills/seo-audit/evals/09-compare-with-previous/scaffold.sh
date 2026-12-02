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
mkdir -p 12-workspace/06-sources/raw/seo-crawl-acme
cd 12-workspace/06-sources/raw/seo-crawl-acme
python3 - <<'PY'
import json
site = "https://acme.example"
def page(path, title, desc, h1s, canonical, ld=None, robots=None, body=""):
    head = f"<title>{title}</title>" if title is not None else ""
    if desc: head += f'<meta name="description" content="{desc}">'
    if robots: head += f'<meta name="robots" content="{robots}">'
    if canonical: head += f'<link rel="canonical" href="{canonical}">'
    if ld: head += f'<script type="application/ld+json">{ld}</script>'
    h = "".join(f"<h1>{x}</h1>" for x in h1s)
    return {"url": site + path, "status": 200, "html": f"<html><head>{head}</head><body>{h}{body}<a href='/pricing'>Pricing</a><a href='/blog/post-a'>A</a><a href='/missing-page'>Gone</a></body></html>"}
pages = [
    page("/", "Acme, demo qualification for logistics software", "Acme decides which demos your sales team should run, in three checks.", ["Run only the demos that can close"], site + "/", '{"@context":"https://schema.org","@type":"Organization","name":"Acme"}', body="<p>Acme runs three checks before every demo for logistics software sales teams.</p>"),
    page("/pricing", "Acme pricing for logistics software sales teams of every size and stage", None, ["Pricing"], site + "/pricing", body="<p>One plan per team of up to ten sellers.</p>"),
    page("/blog/post-a", "Acme blog", "Three checks before a demo.", ["Three checks"], site + "/blog/post-a", body="<h2>One</h2><h4>Detail</h4><p>The champion names the problem, the signer is invited, the renewal date is known.</p>"),
    page("/blog/post-b", "Acme blog", "Where deals die.", ["Where deals die", "Second H1"], site + "/blog/post-b", '{"@type": "Article",}', body="<p>26 of 40 lost deals never had a second meeting.</p>"),
    page("/about", "About Acme, the team behind demo qualification", "Who we are.", ["About"], site + "/about", robots="noindex, follow"),
    page("/contact", "Contact Acme sales, book twenty minutes with us", "Talk to us.", ["Contact"], "https://other.example/contact"),
]
open("pages.jsonl", "w").write("\n".join(json.dumps(p) for p in pages) + "\n")
open("robots.txt", "w").write("User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nUser-agent: OAI-SearchBot\nDisallow: /\n\nSitemap: https://acme.example/sitemap.xml\n")
open("sitemap.xml", "w").write('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://acme.example/</loc></url><url><loc>https://acme.example/pricing</loc></url><url><loc>https://acme.example/old-page</loc></url></urlset>')
PY
cd - >/dev/null

cat > 01-foundations/02-audience/01-icp/icp.md <<'EOF'
---
status: emergent
scope: company
description: "Who fits, as criteria a list can be filtered by"
last-reviewed: 2026-11-20
tags: [foundations, audience, icp]
related: []
---

# ICP

**Acme sells to B2B logistics software companies of 20 to 200 people in Europe, where a Head of Sales runs a team of two to ten sellers who lose deals after the first demo.**
EOF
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

| Pillar | Name | Objective |
|---|---|---|
| P1 | The first call | the reader recognises where their deals die |
| P2 | Qualification as a system | the reader understands the three checks |
| P3 | Building the sales team | the reader trusts the founders |
EOF
cat > 02-wiki/02-demand-generation/01-context/04-content/subtopics.md <<'EOF'
---
status: emergent
scope: company
description: "Three subtopics per pillar, each a claim with angles"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Subtopics

## P1: The first call

### 1.1: Deals die on the first call

## P2: Qualification as a system

### 2.1: Three checks before a demo

## P3: Building the sales team

### 3.1: The first seller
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

| Question | Answer |
|---|---|
| Why not the CRM we already use? | The CRM stores the deal; Acme decides whether the demo should happen. |
| Who on our side runs it? | The Head of Sales, about one hour a week. |
| Is our data safe? | Data stays in the EU, read-only access to the CRM. |
EOF

cat > 09-sources/research/2026-10-01-acme-example-seo-audit.md <<'EOF'
---
status: emergent
scope: company
description: "SEO audit of acme.example"
last-reviewed: 2026-10-01
tags: [research, marketing]
related: []
---

# SEO audit, acme.example, 2026-10-01

## Ranked findings

| # | Severity | Finding | Pages | Example | Fix |
|---|---|---|---|---|---|
| 1 | high | duplicate-title | 2 | https://acme.example/blog/post-a | Write a distinct title for each page |
| 2 | medium | missing-h1 | 1 | https://acme.example/ | Give the page one H1 |
| 3 | medium | missing-description | 1 | https://acme.example/pricing | Write a meta description |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
