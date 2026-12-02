---
status: emergent
scope: company
description: "Data-model variant: the CRM's structure into its pages"
last-reviewed: 2026-12-02
tags: [skills, revops]
related: []
---

# audit, variant data-model

How the CRM is built, read through the same read-only key and written into the pages that describe it: [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] and [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]]. It reads the schema, the objects, the fields with their types and option sets, the pipelines and their stages and the lifecycle stages, and it counts how many records fill each field when the snapshot of variant `crm` is there. It reads no record of its own and writes nothing into the CRM. The shared path, the key and the HubSpot adapter are in [[.claude/skills/audit/SKILL.md]].

### Stop 1, the schema and the snapshot

Open the day folder `scope.json` names, the one variant `crm` read into. `schema/schema.json` there is the input. Missing: write the connection keys into `scope.json` and run `python3 .claude/skills/audit/scripts/schema.py <scope.json>`, which reads the schema alone and no record, as stop 0 step 2 of [[.claude/skills/audit/variants/crm.md]] describes. It ends on `no key:`: `STOP: no key`, the variable named.

`raw/` in the same folder is the snapshot, and it is what says which fields the team actually fills. Without it the run goes on and the pages say that only the fields the team created were read.

### Stop 2, the digest, by script

Run `python3 .claude/skills/audit/scripts/datamodel.py <scope.json> [<day_dir>]`. It writes `derived/data-model.json` and `derived/data-model.md` beside the snapshot, outside the repository:

- the objects the key opens and the ones it cannot, with their record counts, and the custom objects;
- for the company, contact and deal records, each field the team uses with its label, slug, type, group, whether the team or the CRM defined it, whether the CRM computes it, whether its value is unique, how many records of the snapshot fill it, and its option set with the count per value; then the fields the team created and never fills;
- each pipeline's stages in the CRM's order, with id, set probability, closed or open, won or lost, and the deal count;
- the lifecycle stages of contacts and companies with their counts, the association labels, the activity objects the key reads, the owner count;
- `awareness_basis`: `lifecycle`, `deal-stages` or `none`, which stop 4 reads.

Work from the digest, never from `schema.json`: a few hundred properties per object do not fit a reading, and a count retyped by hand is a count nobody can check.

### Stop 3, the four data model pages

Open each page first. A page that no longer carries its `What this page is for` block was already written: `STOP: pages already written` for that page, unless the operator asks for it again, and then the run adds, replaces or removes one entry at a time, never a rewrite.

Each page is written in the shape it declares, by the page rules of [[.claude/skills/brain-fill/SKILL.md]] stop 2: the guidance leaves, the routing stays, the `<!-- CTA -->` block is untouched, the ground is declared once. What this variant adds to them:

- **The ground.** `ground-default: observed: {snapshot_date} | status: active | trust: candidate | weight: 1.0 | source: hubspot:schema@{snapshot_date}`, because the schema is the CRM itself, verified on the primary source. A fill count carries its own marker, `source: hubspot:raw@{snapshot_date}`. A reading of what a name means is ours: `[HYPOTHESIS]` in the text.
- **The CRM's names.** Every field under its label, its slug copied from the digest in backticks, never derived from a label. The opening sentence each page asks for names the CRM, the object, and the date the schema was read, and, without a snapshot, that only the fields the team created were read.
- **Each field in the section its role fits**, the sections a frame the page lets the CRM regroup. Identifiers: the field HubSpot deduplicates on, the email of a contact and the domain of a company, and every field the digest marks unique. What the CRM computes: the computed fields the section asks for, the last interaction per channel, the first contact, the next meeting. Status values: the option set of the field that says where the record stands, with the count per value. Relations: the association labels. Who writes a field and on which event is what a schema never holds: the column takes our reading from the field's group and name, `[HYPOTHESIS]`, or `/`.
- **The data model page**: the objects the key opens with their record pages, a custom object included. When each record is born and what each event sets are the team's answer: the rows take our reading, `[HYPOTHESIS]`, and go to stop 5.
- **The deal record**: one stage table per pipeline in `pipelines` of `scope.json`, every deal pipeline when the scope names none, the stages in the CRM's order with each id. What puts a deal in a stage is our reading of the stage name, `[HYPOTHESIS]`. The probability the CRM sets goes to Forecast categories as the setting it is. The rate each stage actually converts at is not written here: it comes from the CRM analysis source of variant `crm`, written into this page by `brain-fill`.
- **The starting model.** Delete each row the tables above already hold, under any name. Each row left is a field the CRM lacks, and its middle column says what the company loses without it. A field the team created and never fills is named under its own section as a field that exists and records nothing.
- **Counts, never records.** No value of a single record enters a page: no company name, no person, no email, no deal.

### Stop 4, the awareness stages

`awareness_basis` decides, and nothing else does:

- **`lifecycle`**: the CRM holds lifecycle stages a record carries. Where it lives names the field, on the contact and on the company, and the stages with their counts. Each stage the CRM sets sits beside the one of the five stages of the page it reads as, by the page's own definitions, `[HYPOTHESIS]`; a stage past the deal, such as a customer, is named as outside the five. The outcomes the CRM records against a person, from the activity objects the key reads, fill the table of the CRM's channel, with points and caps proposed by the page's own rule, the cost of the gesture to the person who makes it, `[HYPOTHESIS]`.
- **`deal-stages`**: no lifecycle stage is in use, and the deal pipeline is the only stage the CRM holds. Selecting is written from it, a deal record existing; Where it lives says no field holds the other four, and What the score cannot read says what the CRM never records. The outcomes table and its points are proposed as above.
- **`none`**: the page is not written, and its question goes to stop 5. Nothing is written from memory in place of the CRM.

The thresholds of the five stages are the team's to set on its own last ninety days: they are proposed as `[HYPOTHESIS]` and asked at stop 5.

### Stop 5, the questions for ticket 6

What the schema cannot say becomes questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], under `## The questions`, one `###` per page with its link, one `- [ ] {question}` per line, written as that ticket says: one fact, at most 18 words, our reading already in it so a yes is a full answer. They are, at most: what each stage means and the event that moves a deal into it, the closed states where a stage's name and its setting disagree, the forecast bands, when each record is born, who writes each judgment field, the points and thresholds of the awareness stages, and, on `none`, the awareness page whole.

### Stop 6, prove and hand over

For each page written: list its `##` headings against the template's, minus an optional section deleted, and repair a difference; check that no `What this page is for` is left; run `python3 .claude/skills/brain-lint/scripts/lint.py --path <page>` and fix every finding. Then [[.claude/skills/brain-lint/scripts/reindex.py]], one [[log.md]] line tagged `[operations]` naming the pages and the snapshot date, and the pages, the ticket 6 questions, the index and the log committed through [[.claude/hooks/git-bundle.sh]].

Show the operator one row per page: what it says, its `[HYPOTHESIS]` and `/` cells, and the questions it sent to ticket 6.
