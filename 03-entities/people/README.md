---
status: canonical
scope: company
description: "Door of people: which cluster a person goes in"
last-reviewed: 2026-12-02
tags: [entity, navigation]
related: []
marker: CANONICAL
---

# people, individuals by cluster

One person, one page, whatever else changes. `people/{cluster}/{slug}.md`, a single file rather than a folder.

    contacts/{slug}.md    individuals at an account
    team/{slug}.md        yours
    investors/{slug}.md   people at funds, and angels
    advisors/{slug}.md    people who advise you
    hiring/{slug}.md      candidates
    network/{slug}.md     peers, engagers with your posts, relationships with no other role

`contacts/` and `team/` ship with the brain. The other clusters are created the day the first person needs one.

## Which cluster, and what happens when it changes

The cluster is the RELATIONSHIP with the person, not the company they work at. Someone who leaves an account keeps their page and MOVES; the page is the person, and the account they used to be at is a line in their history rather than their address.

A person can be one thing here at a time. An advisor who also works at a prospect is filed on what you deal with them AS, and the other role is stated on the page.

## Who gets a page

A page is born for anyone who is one of these:

1. **An engager.** A like or a comment on your posts is enough, whatever their company, competitors included. They go to `network/` until another role applies.
2. **A named contact on an account you work**, or someone who holds authority over a decision that concerns you.
3. **An investor, an advisor, a candidate or one of you.**

A name that appears once in someone else's sentence, and is none of the three, stays in that sentence.

**A page in `contacts/` is born when the person's current company is one the team works**: the company has its page in `03-entities/org/`, and either the newest verdict [[.claude/skills/icp-qualifier/SKILL.md]] wrote on its `history.md` is `in`, read against [[01-foundations/02-audience/01-icp/icp.md]] and [[01-foundations/02-audience/01-icp/exclusion-rules.md]], or the person or the company already has a record in the CRM, its `crm:` anchor other than `/`. A CRM record is never required on its own: when the team runs a CRM, the person also enters it with the fields of [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]] and `crm:` links the record, otherwise `crm:` is `/`. [[.claude/skills/sync/SKILL.md]], variant `entity`, writes the page. Someone whose company does not pass, and who earns a page on one of the grounds above, is filed in another cluster, `network/` by default.

## What a page holds

One file from [[03-entities/people/_TEMPLATE/{slug}.md]]: four sections, each answering one question. A team member takes the team variant, which adds the sections only an internal page needs.

**Expertise on a team page is three domains at most, one line each**: a field the person is good at (`Enterprise software sales`, `Positioning`), never a thing they built, a project they ran or a title read on a profile. The shape is in [[03-entities/people/_TEMPLATE/{slug}-team.md]].

| Section | The question | What never goes in |
|---|---|---|
| § Summary | who they are: role, company, why they matter to you, two lines | how you found them, who follows them on your side, anything about the CRM |
| § Anchors | which person this is | a personal email, a private phone |
| § State | `As of YYYY-MM-DD`, where you stand in one or two lines, `Waiting for:` two lines at most | owner, stage, any CRM field, an event, a sentence about the page itself |
| § History | what happened or what you learned, one dated row each, the six kinds of [[03-entities/org/_TEMPLATE/history.md]] with its four questions before a `[fact]` | state, a deduction |

**Where an event goes**: on this page when it would follow the person to another company, on the account's `history.md` otherwise, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] section 2.

**A like with no words is one `[outcome]` row the first time**, and a count after that, never a row each: rule 5 of [[03-entities/org/_TEMPLATE/history.md]]. A comment with words is a row each time, with the quote.

**A person active in several companies** has one company in `org:`, the one they lead, and names the others in § Summary.

**`linkedin:`** holds the profile URL until the ID is read, then `urn:li:member:<id>`, read through the route in [[.claude/tools/connections.md]].

## How to fill it

- **Business identity only.** Name, role, company, public professional history, a work email on the company's domain and a company phone are fine: they are the base a contact page needs. A personal email or a private phone, identification and tax numbers, health and financial data do not enter the repo, per [[.claude/rules/security-baseline.md]] section 3, and [[.claude/skills/sync/scripts/privacy_check.py]] refuses a contact page holding a personal email or a private phone before it is written.
- **A quote is worth more than a characterisation.** A worded comment or a sentence from a call is an event and carries its own weight; an impression of somebody is not a fact about them.
- **An inferred remit is marked as inferred.** Writing that somebody probably owns a decision, without saying that it is a guess, is how a guess becomes a plan.

<!-- CTA -->
---

## Want a page for every person you sell to?

The people your team sells to are in your CRM, your email threads and your call recordings, each with the words they used and the role they played in a deal.

gaja writes one page per person from them, keeps the role and the company current when someone changes job, and tells your team when a champion moves to an account you could sell to. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
