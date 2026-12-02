---
status: canonical
scope: company
description: "People template: the shape of a person page"
last-reviewed: 2026-11-22
tags: [entity, template]
related: []
---

# _TEMPLATE, a person

Two shapes. `{slug}.md` is the base, for contacts, investors, advisors and network: one file, § Summary, § Anchors, § State, § History, and what each section holds is in [[03-entities/people/README.md]]. `{slug}-team.md` is the variant for a colleague: the same Summary, Anchors and State, with `hr:` in place of `crm:`, the id in the company's HR tool once it is connected, because the team stays out of the CRM, plus their Role, three lines of expertise with their evidence, and their performance once there are numbers; History only on an advisor's page. Copy the right one into the cluster and rename it to the slug.

**`{slug}-team.md` carries two cases in one file**, a quota-carrying role and a leadership or founder role, because both run the same logic and differ only in inputs. A third template would fail the variation-axis test of [[.claude/rules/knowledge-format.md]] section 1.

The split is a variation axis and not a preference: a team member has structure a contact does not, and merging them would put empty sections on every contact page. A person earns a FOLDER only when their material outgrows one page.

A person belongs to the cluster that describes the RELATIONSHIP (contact, team, investor, advisor, hiring, network). Someone who changes relationship moves, and the move is an event worth a [[log.md]] line.
