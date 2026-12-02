---
status: canonical
scope: company
description: "Contract of the inbox: the human gate, four typed queues"
last-reviewed: 2026-09-11
tags: [inbox, contract, governance]
related: []
marker: CANONICAL
---

# 08-inbox, the human gate

Four queues plus an archive. Append-only. Nothing here is truth: these are PROPOSALS waiting for a human.

    knowledge/    proposed changes to foundations and wiki
    skills/       proposed new skills or skill changes
    policy/       proposed rule and convention changes
    structural/   proposed folder, template and architecture changes
    archive/      what has been decided, mirrored by type: archive/{queue}/

Every queue holds proposals to CHANGE something, judged one row at a time. Captured raw material is not a proposal and does not belong here.

## The archive, and why it mirrors the types

The four queues answer one question: what is still waiting for me. A queue that keeps its closed rows stops answering it, so a decided proposal moves to `archive/{its queue}/`.

**It mirrors the four types instead of being one flat folder**, because the queue name is the only place that says what KIND of proposal it was. Flattening the archive would throw that away at the moment it becomes history. The subfolder is created when the first proposal of that type is archived, never in advance.

Two rules on the move:

- **The file keeps its marker**, `[APPLIED]` or `[REJECTED]` with its reason. The folder is for a human scanning the tree; the marker is what a machine reads. Neither replaces the other.
- **Moving updates the links that point at the file, in the same bundle.** `brain-lint` check 3 fails on a dead link, so this is enforced rather than remembered.

## The test: does it ADD, or does it REPLACE?

**A fact that adds writes directly. A fact that supersedes asks.** The test is mechanical, so a
workflow applies it without judgment: am I writing a new line, or am I marking an existing claim
`status: superseded`? Marking superseded means the inbox.

Worked example, one call with an account, two extractions:

- *"The CTO raised the security objection."* A new `[feedback]` line on the account timeline and a
  new entry in the objection library. Nothing existing changes. **Additive, writes directly.**
- *"The decision maker moved from the COO to the CFO in July."* The account page says COO. Writing
  CFO means marking the COO claim superseded. **Substitutive, comes through here.**

Without this test every fact extracted from every call lands in the queue, which is how a gate
that exists on paper gets approved in bulk without being read. The queue stays small by
construction rather than by discipline.

## What does NOT come through here

- **Entities**: a new account or person is created directly, gated by the notability rule.
- **Content seeds**: they belong to the operator who captured them, on their desk, at `12-workspace/05-inbox/{YYYY-MM}-seeds.md`. A call with two operators writes two files, one per desk.
- **Company decisions**: they land directly in `07-memory/decisions/`.
- **Desk writing**: a desk is free-write by geography, it never asks permission.

## The typed line

Every proposal is one row: `target · what · why · suggested action · source · gaps`. One sentence per field.

`gaps` is the **self-audit**, and it is the newest field: what this proposal does not know, and what it might contradict. It costs one sentence at write time and it is the cheapest form of the check a reviewer would otherwise have to run themselves. A proposal that claims no gaps has not looked for them.

An approve or a reject WRITES BACK a typed line:

- rejected with no reason recorded = `Outcome`
- rejected with a reason = `Feedback`

Without that, the loop is blind: we would know what we accepted and never learn why we refused the rest.

## The pull request, and who opens it

**A proposal written here opens its own pull request.** One branch, carrying that one file and nothing else:

    .claude/hooks/inbox-pr.sh 08-inbox/{queue}/{file}.md

The pull request is the pipe and disappears when it closes, this file is the reasoning and survives as a document. The branch carries the proposal alone so a client never holds a commit that touches `01-foundations/`.

**Who calls it is read from the DESTINATION and never from a list of skills.** Any skill whose declared `outcome` lands in `08-inbox/` routes its write through the script, which today means `sift`, `ingest` and `brain-lint`. That is the rule [[.claude/skills/update/SKILL.md]] already states for the four memory homes, and it is written this way because a list of callers goes stale the day a fourth writer exists.

The script never checks out a branch and never touches HEAD, the index or the working tree: the commit is built with plumbing from `origin/main` plus one blob, so a parallel session in the same clone sees nothing move. It bases on `origin/main` rather than local HEAD because local `main` was two commits ahead the first time it ran, and building on it would have put another session's work into a pull request meant to carry one file.

## Lifecycle

`[PROPOSED]` -> `[APPROVED]` -> `[APPLIED]` -> archived. Only `[APPLIED]` touches the canonical file, and applying is a separate act from approving.

**For a constitutional proposal the APPROVAL happens on GitHub**, and applying follows from it without asking again. Two signals, because one of them cannot always exist:

- **Its pull request is merged.** The normal path for a proposal `inbox-pr.sh` filed.
- **The file on `origin/main` carries `[APPROVED]`.** The path for a proposal that reached `main` inside an ordinary commit, which can never get a pull request: a branch carrying a file already identical on `main` has no diff to propose. It is the case a pull-request-only rule cannot see.

`.claude/hooks/apply-merged-proposals.sh` reads both at every session open and hands the approved ones to `.claude/hooks/apply-constitutional.sh` with `--yes`. **That script stays the only writer** of a constitutional file and of `.claude/constitutional-baseline.txt`: the backup, the baseline re-record and the lint run are the parts that were never a duplicate question, and they still happen. What is skipped is a question already answered: without it the same text would be approved three times, in chat, on the pull request, and at the script's prompt.

**An applied proposal moves to `archive/{queue}/` in the same write that marks it `[APPLIED]`.** Not housekeeping: a queue is read as a list of things still waiting, so a decided item left in it costs a re-read every time somebody opens the folder. The archive keeps the reasoning, which is the part worth keeping, out of the surface that is scanned daily.
