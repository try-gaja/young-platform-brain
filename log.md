---
status: canonical
scope: company
description: "Append-only event timeline, entity-tagged"
last-reviewed: 2026-09-11
tags: [log]
related: []
---

# Event log

Entity-tagged timeline of what HAPPENED, newest-first. Its twin is [[changelog.md]], which says what the workspace IS.

**Nobody reads this file whole.** It is greped by tag and sliced by date, and several skills write to it, so an entry is written for the grep that finds it and never for a pass over the file.

    YYYY-MM-DD | [area or kind/slug] one sentence, what changed in the world -> `[[pointer]]`

**320 characters, hard.** A line over the cap is usually TWO events: split it, each half taking its own tag and pointer, rather than writing a longer one.

**The tag is the SUBJECT.** An area from the closed set, mirroring the `02-wiki/` departments plus the system families, or `{kind}/{slug}` for a counterpart, the kind read off the `03-entities/` clusters. What part of the SYSTEM moved is the changelog's axis and not this one.

**What survives the cap, in order.** This file is append-only and never rewritten, while the file it points at is edited. So the pointer holds the truth of NOW and the line holds what was true THEN, and what must survive is what the pointer will not keep: the date and the tag, the VERDICT, the MEASUREMENT, the AUTHORITY, the pointer. The origin story, the enumeration and the proof runs go to the file the line points at. **If the detail has no home, create the home**, a decision file or a project history row, never a longer line.

**This file starts empty and that is correct.** The first line is written by the first bundle that changes something.

2026-12-03 | [brain] README counts 59 skills, the number on disk -> [[README.md]]
2026-12-02 | [brain] **The skills of gtm-brain 36d87d3**: call-mining once a week as stop 1 of the learning-chain, scrutinize reads the week's conversations, audit gains data-model and sends, campaign-review and customer-handoff born, sift and reconcile gone -> [[.claude/sops/learning-chain.md]]## 2026-12

2026-12-04 | [brain] README says the brain improves itself once a week through the learning chain, each write on the operator's yes; the voice rule names roles -> [[README.md]]

