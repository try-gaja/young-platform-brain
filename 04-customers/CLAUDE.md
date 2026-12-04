---
status: emergent
scope: company
description: "Customer delivery: one folder per client, shared"
last-reviewed: 2026-11-22
tags: [client, contract]
related: []
marker: CANONICAL
---

# 04-customers, the delivery

One folder per signed customer, named by the entity slug, flat. This is where the engagement is worked: plans, specs, artifacts, state. It is shared by construction, because delivery and account success are worked by more than one person, so none of it belongs on a desk.

**The split with `03-entities/`.** The entity page says WHO they are: identity anchors, why they matter, the typed timeline. This folder says WHAT IS BEING DONE for them. The two point at each other: the entity page links `04-customers/{slug}/`, and durable facts learned during delivery, from calls, product usage or their own words, propagate to the entity `history.md` as first-party rows. Delivery material never gets restated on the entity page, and identity never gets restated here.

**Why this is not `05-projects/`.** A project starts and ends; the customer relationship continues across engagements. The engagement's terms live in `{slug}/governance/charter.md`, and when one engagement ends and another begins, the charter is superseded in place and `history.md` records the transition. The folder never moves and never gets renamed.

## How a customer folder is born

1. The deal closes: the signature is an `[outcome]` row in the entity `history.md` and the account status moves to Customer in the CRM. The entity page stays where it is, [[03-entities/CLAUDE.md]].
2. `mkdir 04-customers/{slug}/` with the structure in [[04-customers/_TEMPLATE/README.md]].
3. Charter written from the signed terms by [[.claude/skills/customer-handoff/SKILL.md]], `latest.md` opened, `history.md` starts at the signature.
4. The entity page's State section links here.

## Who writes

Working tier: free-write during a session for everybody on the account. Client-facing files in `governance/` change only on a decision, recorded in `history.md` in the same bundle.
