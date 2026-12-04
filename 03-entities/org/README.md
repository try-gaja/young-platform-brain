---
status: canonical
scope: company
description: "Door of org: one folder per company you deal with"
last-reviewed: 2026-11-22
tags: [entity, navigation]
related: []
marker: CANONICAL
---

# org, one folder per company

Every company you deal with has ONE folder here, `org/{slug}/`, whatever the relationship: a prospect, a customer, a former customer, a partner, an investor, a vendor.

**The relationship is never a folder.** Where a company stands in the sales motion is its account status in the CRM, [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]]. What kind of relationship it is, Account or Network, is its Relationship field there, or one line in § Summary. A page never moves when either changes, so no link to it ever breaks.

**A competitor is not an entity.** A company you are compared against and want nothing from gets no folder here, and its one page is in `02-wiki/01-product-marketing/01-context/04-competitive/`. The moment it is worked commercially it is born here like any other.

**A disqualification is not a folder either.** A company ruled out as a buyer keeps its page if it was ever worked, and what happened to it is a `[decision]` line in its `history.md`.

## What a folder holds

From `03-entities/org/_TEMPLATE/`, copied and renamed to the slug, with the template README deleted in the copy.

| File | Owed | What it carries |
|---|---|---|
| `{slug}.md` | always | § Summary, § Relevance, § Anchors, § State |
| `history.md` | always | the append-only timeline, six typed kinds, newest first |
| `org-chart.md` | from the second named contact | the current roster only |
| `projects/`, `archive/` | on demand | |

Which question each place answers is stated in full in [[03-entities/CLAUDE.md]].

## How to fill it

- **Say what is known today, never what a retired system thought.** Scores, segment labels and stage vocabularies from an old CRM are not facts about the account. Where a judgment is worth keeping, write the observation behind it and drop the label.
- **A gap is written `/`**, which means somebody looked and found nothing. Blank means nobody looked, and the two are different states a reader has to be able to tell apart.
- **An absent record is not an absent event.** Where a channel is unreadable, say the contact status is unknown rather than writing that the account was never contacted.
- **A named person belongs in `org-chart.md`**, never in § Summary as a roster entry. Name somebody there only when the fact is a process or an authority pattern.
- Client delivery lives in `04-customers/{slug}/` and never here.

<!-- CTA -->
---

## Want a page for every account you work?

This folder ships empty. The accounts your team works are already in your CRM, your inbox and your call recordings.

gaja reads them, writes one page per company with its timeline and its org chart, and adds each call, email and deal change to the timeline as it happens. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
