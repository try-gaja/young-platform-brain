---
status: emergent
scope: company
description: "The shape of a customer folder, three access levels"
last-reviewed: 2026-11-22
tags: [client, template]
related: []
---

# _TEMPLATE, how a customer folder is shaped

No files to copy. This README holds the structure; create what has content, leave out the rest. Folders on demand: an empty folder held open by a `.gitkeep` is a promise the catalog cannot honour.

The shape is cut on WHO READS each folder, because a customer engagement always has an audience outside the team: the client. The three classes of file, baseline, record and report, are the ones of [[05-projects/CLAUDE.md]].

    04-customers/{slug}/
      README.md                    the door: who the client is, the engagement in two
                                   lines, link to the entity page, who reads what
      links.md                     external references: CRM records, shared docs,
                                   their tools. One-stop, no URL hunting in threads
      governance/                  READ BY THE CLIENT. Changing anything here is a
                                   decision, never a silent edit
        charter.md                 the engagement: scope, terms, ramp, success
                                   criteria, definition of done. Superseded in place
                                   when a new engagement replaces it
        open-decisions.md          customer-facing open topics, when they exist
        change-requests.md         append-only register, born at the first change
                                   request, one row per change to the charter
      management/                  READ ON A CADENCE by whoever follows the account
        latest.md                  the report: where delivery stands, next step,
                                   blockers. Overwritten. Ends with "## Open", the
                                   working to-do section, pruned as items close
        history.md                 the record: append-only, typed
                                   [milestone|decision|deviation]
        plan/                      client-facing plans and roadmaps, on demand
      implementation/              READ BY WHOEVER DOES THE WORK
        research/                  working evidence: extractions, target lists,
                                   analyses
        tasks/                     work packages, the plans and build specs that
                                   drive them included, grouped by ISO week
                                   (2026-W28/) once past a week of work, flat before
        artifacts/                 what delivery produced: data models, integration
                                   specs and docs, guides, reports, decks. Grouped
                                   in subfolders named for what holds them together
                                   (onboarding/, reports/, crm/, kickoff-2026-07-07/),
                                   never a file loose at its root. Superseded
                                   versions move to artifacts/archive/, marked,
                                   never deleted

## The three rules that hold

1. **One class per file**: `{slug}/governance/charter.md` is baseline, `history.md` is record, `latest.md` is report. A file carrying two classes is the file that goes stale.
2. **`latest.md` is never older than `history.md`**: a session that leaves the report stale has not closed.
3. **Call summaries do not live here.** They live in `09-sources/call-summaries/` like every other call. `history.md` carries the one-line consequence, and durable facts about the counterpart go to the entity `history.md`.

## What does not belong

- Verbatim outreach messages and sequences: desk only, nothing verbatim in the brain.
- The client's own knowledge base: it lives on their infrastructure, and this folder holds the delivery of it.
- Personal contact data: business identity only, per [[.claude/rules/security-baseline.md]] section 3.
