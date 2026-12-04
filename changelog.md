---
status: canonical
scope: company
description: "How the workspace changed shape, by era"
last-reviewed: 2026-09-11
tags: [changelog, governance]
related: []
---

# Changelog

Changes to the FORM of the system: a rule, a folder, a door contract, a template, a skill, a routine, a hook, a check, a vocabulary, an SOP. Not events, those go to [[log.md]].

**The test, one question: does this change what a future agent MUST do, or where something MUST live?** Yes lands here. No lands in [[log.md]] alone. Read this file as an outsider: it is the one that explains the evolution of the workspace to somebody who never saw the work.

**A form change writes BOTH files, and they are not duplicates.** [[log.md]] says what was DONE, with its cost, its findings and its proofs. This file says what the workspace now IS. Neither carries the other's job, and one bundle holds the two together.

## Format

    YYYY-MM-DD | [surface] what the workspace now is | why | supersedes: what it replaced -> `[[pointer]]`

`[surface]` is one of: check, door, hook, routine, rule, skill, sop, template, tree, vocabulary.

**400 characters, hard.** A line over the cap is two changes.

## Eras

**This file starts empty and that is correct.** The first line is written by the first change that moves the form.

2026-12-03 | [sop] [[.claude/sops/deal-chain.md]] section 6 names `call-mining` as the writer of objections and voice of customer, and `distil/learning` as what raises a lesson | from gtm-brain -> [[.claude/sops/learning-chain.md]]
2026-12-02 | [skill] skills and their doors carried from gtm-brain 36d87d3, ticket 27 of GTM brains v1: the weekly learning-chain SOP, scrutinize, audit in three variants, list-build on Connections.csv, contact pages behind privacy_check.py, two new skills, sift and reconcile deleted -> [[.claude/sops/learning-chain.md]]