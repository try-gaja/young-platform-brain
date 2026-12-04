---
status: canonical
scope: company
description: "Org template: the shape of a company page"
last-reviewed: 2026-11-22
tags: [entity, template]
related: []
---

# _TEMPLATE, an organization

Copy into `org/` and rename to the slug. Delete this README in the copy.

Three files, and no fourth: `{slug}.md` (Summary, Relevance, Anchors, State), `history.md` (the typed timeline, six kinds) and `org-chart.md`. What each section holds, the anchor order and the State rules are in [[03-entities/CLAUDE.md]].

`org-chart.md` is born the moment there is more than one named contact to track: it holds the CURRENT roster only (name, role, one line), updated in place right after a join or a departure lands as a `[signal]` line in `history.md`. A named individual never lives in `{slug}.md` as a roster entry. A person is named in Summary or State only when the fact is a PROCESS or an authority pattern (e.g. "the sales cycle runs through the account's lawyer"). `archive/` stays on demand. Client delivery lives in `04-customers/{slug}/`, never inside the entity.

A company page never moves: a prospect that signs keeps its folder, and the signature is an `[outcome]` row in `history.md` and a new account status in the CRM.
