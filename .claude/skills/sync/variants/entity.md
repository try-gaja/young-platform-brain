---
status: emergent
scope: company
description: "Entity variant: the page and its typed timeline"
last-reviewed: 2026-11-22
tags: [skills, entity]
related: []
---

# entity, one entity write routed by the contract

Skill-private schema for `sync`. Opened at stop 0 when the variant is `entity`, and it is the only variant file the run reads.

## Resolving the record, stop 0

Kind (`org` or `person`) and slug, per [[03-entities/CLAUDE.md]]. **A company has one home, `03-entities/org/{slug}/`, whatever the relationship**: a prospect that signs keeps its folder, and the signature is an `[outcome]` row plus a new status in the CRM. A person's cluster is the relationship, per [[03-entities/people/README.md]].

**Search every anchor before creating, in the order of [[03-entities/CLAUDE.md]]**: the LinkedIn ID, then the domain, then the CRM id, and a match on the name alone is a question to the operator. The email is never the join key: it belongs to the job and stays with the mailbox when the person leaves.

Already a page: open it. No page: the gate decides whether one is born.

## The gate, stop 1: notability

A name mentioned is not a page. A subject earns one when a decision, a deal or a relationship depends on it, and in doubt it does not get one. An account page is born when somebody starts working the account, on one of the four events [[03-entities/CLAUDE.md]] names.

**A page in `people/contacts/` is born when the person's company is one the team works**: the company has its page in `03-entities/org/`, and either the newest `[decision]` row carrying the verdict of [[.claude/skills/icp-qualifier/SKILL.md]] on its `history.md` says `in`, or the person or the company already has a record in the CRM, as a client or a deal does, read as a `crm:` anchor other than `/` on the company's page or the person's, never from a `src:` on a history row. Neither condition needs the other, so a team with no CRM gets its contact pages from the ICP alone. When the CRM row of [[.claude/tools/connections.md]] names a vendor, the person also goes to the `crm` variant, in a run of its own, and `crm:` carries the record id once it exists; with no CRM, `crm:` is `/`. A company with no page, or with neither an `in` verdict nor a CRM record: `STOP: gate not passed`, naming the company, and the route is icp-qualifier on it. A person who earns a page on another ground of [[03-entities/people/README.md]] is filed in that cluster instead.

## The contract, stop 2

[[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]], every run. It carries the six kinds of a timeline row with the test that decides each one, where a row goes between the account and the person, the line shape, and what never enters.

## Validation, stop 4: route, then type

**Route each item** per section 2 of the contract: on the person when the event would follow them to another company, on the account's `history.md` otherwise. Somebody who will never have an account is their own counterpart.

One event touching both is written twice with **the same `src:`** and two texts written for two readers. Same `src:` and same text is a copy: `STOP: duplicate`.

**Type each row** against the contract's own test, never against what the caller called it. The two that fail in the field: something WE did filed as `[signal]`, and what they told us about their own timeline filed as `[decision]`. What they undertake is a `[decision]` that names them as the one obliged. A `[fact]` passes the four questions of [[03-entities/org/_TEMPLATE/history.md]] before it is written.

**Check a contact page for a personal contact** before every write to a page in `people/contacts/`: save the page as it will read after the write to a temporary file outside the repo, then run `python3 .claude/skills/sync/scripts/privacy_check.py <file>`. It flags only a personal contact: an email on a private mail provider (Gmail, Hotmail, Libero, Yahoo, iCloud, Outlook.com, Virgilio, Tiscali and the others it lists), and a phone with no company label right before it on its line. A work email on the company's domain and a company phone labelled as such, `switchboard: +39 02 1234 5678`, are the base the page needs and always pass. Exit 1 refuses the write: `STOP: personal contact`, each value named in chat, and the page is written only without them, once the check exits 0. The STOP record in [[.claude/skills/sync/memory.md]] names the kind found and never the value.

## The write, stop 5

| Item | Home, org | Home, person |
|---|---|---|
| who they are | `{slug}.md` § Summary, rewritten from `history.md`, never appended to | `{slug}.md` § Summary |
| why they matter to us | § Relevance | not applicable |
| timeline rows, the six kinds, each with `src:` | `history.md`, append-only, newest first | `{slug}.md` § History |
| where we stand and what we wait for | § State, rewritten in place, opening `As of YYYY-MM-DD`, no CRM field | § State, the same rules |
| anchors | § Anchors: `linkedin:`, `domain:`, `crm:` | § Anchors: `linkedin:`, `org:`, `crm:`, and on a contact the work email and the company phone when the source holds them, never a join key; on a team record `linkedin:`, `hr:` |
| roster | `org-chart.md`, wiki-linked when the person has a page | not applicable |

A durable fact is a `[fact]` row dated the day we learned it, never a section of its own, and § Summary is rewritten from the newest one. § State is rewritten in the same write that adds an `[outcome]` or a `[decision]` row.

**Three refusals, and each one is a rule the layer already runs.**

1. A fourth file on an account page, a `latest.md` or a state folder. What is open lives in § State, and on an active client § State links `04-customers/{slug}/management/latest.md` and repeats nothing from it.
2. A person's cluster move, which is PROPOSED and never executed, because a move greps the readers of the old path in the same bundle. A company page never moves.
3. A claim with no ground, or a row with no `src:`, which is not written with the fields blank.

## Batch input: one account per main company of a deal in scope

The one exception to one subject per run. The payload is the CRM snapshot the `audit` skill extracted, and the unit stays the account: each one is its own idempotent write, gated, typed and reported, and one that fails does not stop the others. The gate is passed by construction, since a deal in scope depends on every main company. The main company of a deal is its Primary-labelled company, else the first one linked.

The script is [[.claude/skills/sync/scripts/entities_from_crm.py]]. It imports `scope`, `crmprofile`, `people`, `baseline` and `winloss` from `.claude/skills/audit/scripts`, so the scope, the decision of which stages close a deal as won or lost (`crmprofile.closed_kinds`, from the stage metadata `isClosed` and `probability`) and the readings of a title are the audit's, never a copy. Everything that names the CRM comes from `scope.json` (sales pipeline, pipelines in scope, own domains, territories, role field, snapshot date) or from the snapshot. The page the grounds point to is `09-sources/research/{date}-{crm}-crm-analysis.md`, the audit's source. If it does not exist, `STOP: no source` and nothing is written.

**Order of the run.** Each step waits for the operator.

1. **The status mapping, proposed.** Every account lands in `03-entities/org/{slug}/` whatever its status; the status only decides what § Relevance and § State say: a current client, a former client or a prospect. How a CRM tells a current client from a former one is the operator's to confirm, and the script's default is provisional: a deal counts as won when it sits in the sales pipeline of the scope, its stage closes as won in the stage metadata, and it has a close date. A win dated in the 365 days before the snapshot makes a client, an older win a former client, no win a prospect. State the default in chat with the count it produces and ask the operator to confirm it. `--active-days N` changes the window, `--active-file F` replaces it with the operator's own list of CRM company ids, one per line, applied only to an account that has a won deal. Ask in the same message the two scope values that decide what reaches a page, both off when empty: `territories`, the company `country` values whose city and country are written, and `private_deal_label`, a regex for deal-name parts that name a private person such as an enrolment. Add them to `scope.json` once answered. Nothing is written before the mapping is confirmed: `STOP: mapping unconfirmed`.
2. **Three first.** `--first-three` prints one account per status where the status exists, the one with the most deals. `--first-three --write` writes them. Show the three pages to the operator and wait for the reaction before anything else.
3. **The list and its count.** `--list` prints every account the run will iterate, its status, its CRM ids and the merged duplicates, with the total, then the records left out by reason: the company's own record, personal mail domains, deals whose main company is not in the snapshot, deals with no company. Print both in chat and wait.
4. **The rest.** `--write-all` writes every account that has no page yet. A page that exists is skipped and reported, never rewritten and never moved: a status that changed since is a § State to rewrite, proposed in chat. An account that fails is printed as `FAILED: {slug}, {reason}` with no folder left behind, the others are written, and the run ends on exit 1: fix the cause and write the failed slugs again with `--write`. `--replace` is for a page the operator asked to regenerate in place: it takes slugs, never `--write-all`, and it deletes the folder first, so a page with native rows is not regenerated by it.
5. **The bundle.** One [[log.md]] line for the batch, the [[index.md]] entries regenerated by [[.claude/skills/brain-lint/scripts/reindex.py]], and `brain-lint --path 03-entities` clean before the commit.

**What the pages carry**, the three files of [[03-entities/org/_TEMPLATE/README.md]] and no fourth.

- `{slug}.md`: § Summary from the CRM description, industry, size and location, § Relevance from the deals, § Anchors, § State opening `As of` the snapshot date with `Waiting for:` naming at most two open deals. No owner, amount or close date in § State.
- `history.md`: one row per deal, `[action]` when opened, `[outcome]` when won or lost, plus one `[fact]` row dated the snapshot for what § Summary says, each with its `src:`.
- `org-chart.md`, born from the second named person, as [[03-entities/org/README.md]] says.
- The company's own record gets no account page. Its domains are `own_domains` in the scope, and its contacts are not listed on a roster.
- A company whose domain is a personal mail provider is no organisation. It is counted and reported by `--list`, with no page.
- Duplicate records merge into one page when their names give the same slug. The page carries every CRM id as a `crm:` anchor line, and the record with the most deals names the organisation. `linkedin:` is left empty, not read yet: a social URL in the CRM often names a branch.
- Closed won and closed lost are decided by `closed_kinds` from the stage metadata, never from a label or a default stage id. The last stage before a loss excludes the lost stages by that same list.
- CRM fields that do not hold are left out: a social URL; a city and country outside the scope's `territories`, often a foreign subsidiary's address; an industry label where a description exists; a description that does not name the company, which is a slogan; a deal label that names a private person, matched by `private_deal_label`.
- A contact enters as name, job title and the function and level read from it. Never an email, a phone or a personal URL, per [[.claude/rules/security-baseline.md]] section 3.
- Ground is written once per page above the first heading, `trust: candidate`, with the CRM record ids and the audit source as the source.

## Closing the bundle, stop 6

The [[log.md]] event line and the [[index.md]] catalog entry ship in the same write **when a page is BORN**. An appended row on a page that already exists is not an event of its own.

## STOP records of this variant

- `STOP: notability` the subject does not earn a page. The fact stays in its source.
- `STOP: personal contact` the privacy check found a private email or a private phone on a contact page. Nothing is written until it is removed.
- `STOP: cluster move` a person's relationship changed. The move is proposed with the readers of the old path listed, and executed by a human.
- `STOP: mapping unconfirmed` a batch was asked for before the operator confirmed how the CRM tells a current client from a former one.
- `STOP: no source` in a batch: the audit's source page for the snapshot date does not exist.
- `STOP: fourth file` a `latest.md` or a state folder was asked for on an account. What is open goes to § State, and on an active client the delivery report at `04-customers/{slug}/management/latest.md` holds it.

## References

- The write contract, opened at every run: [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]]
- Entity homes, the anchors and their order, the State rules, the notability gate: [[03-entities/CLAUDE.md]]
- Account page and its three files: [[03-entities/org/_TEMPLATE/README.md]]
- The six kinds and the four questions before a `[fact]`: [[03-entities/org/_TEMPLATE/history.md]]
- Person page, its sections and its clusters: [[03-entities/people/_TEMPLATE/README.md]], [[03-entities/people/README.md]]
- The batch script and its tests: [[.claude/skills/sync/scripts/entities_from_crm.py]]
- The privacy check run before a contact page, and its tests: [[.claude/skills/sync/scripts/privacy_check.py]]
- The verdict a contact page is born on: [[.claude/skills/icp-qualifier/SKILL.md]]
- The shared stops this variant plugs into: [[.claude/skills/sync/SKILL.md]]
