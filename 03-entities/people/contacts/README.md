---
status: emergent
scope: company
description: "Contacts: the people at the companies you work"
last-reviewed: 2026-11-22
tags: [entity, navigation]
related: []
marker: CANONICAL
---

# contacts

**What goes in.** One page per named person at a company in `03-entities/org/`, from `03-entities/people/_TEMPLATE/`. Its company has its page in `03-entities/org/` and either an `in` verdict of `icp-qualifier` or a record in the CRM; the CRM record is linked with `crm:` when the team runs a CRM, `/` otherwise, [[03-entities/people/README.md]].

**How it fills.** Filled from the CRM, Gmail and the notetaker by a ticket of `05-projects/complete-your-brain/`, then by `sync` and `enrich-persona` as calls and messages arrive. Business identity only, [[.claude/rules/security-baseline.md]] section 3.
