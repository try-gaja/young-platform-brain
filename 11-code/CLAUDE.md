---
status: canonical
scope: company
description: "Contract of code: automations, one folder per workflow"
last-reviewed: 2026-09-11
tags: [contract, automation]
related: []
marker: CANONICAL
---

# 11-code, the automations

One folder per workflow, plus a manifest. Scripts live in the repo; an external engine (n8n) keeps only the skeleton that calls them, so the logic stays versioned and reviewable here.

    {workflow}/
      card.yaml     ID card + trigger + last_run / status / last_success
      script        the deterministic part
      prompts/      skill-private, if the workflow needs them
      runs/         JSONL per run, git-ignored exhaust, rotated after 90 days
    manifest.md     the registry of ACTIVE automations

## Rules

- **No silent automation.** If it runs, it is in [[11-code/manifest.md]] and it has its `card.yaml`. An automation nobody registered is one nobody can stop.
- Three run surfaces, and only three: [[log.md]] (the event), `runs/` (the detail), [[11-code/manifest.md]] + `card.yaml` (the health). [[changelog.md]] is NOT a run surface, it records method changes only.
- **Untrusted input produces output to review**, never a direct write. Scraped web, inbound email and social replies are untrusted by construction.
- Blast radius: every workflow declares a maximum number of changes per run.

Empty at scaffold except this contract. The folder fills with the first real workflow.
