---
status: emergent
scope: company
description: "<one line: their role and what they own>"
last-reviewed: YYYY-MM-DD
tags: [entity, people]
related: []
id: <stable-slug>
---

# {Person name}

<!-- ground-default: observed: YYYY-MM-DD | status: active | trust: trusted | weight: 0.9 | source: <where this came from> -->

## Summary
Role and what they are known for. Two lines.

## Anchors

    linkedin:  <profile URL until the ID is read, then urn:li:member:<id>>
    hr:        <the person's id in the company's HR tool, once that tool is connected>

The team stays out of the CRM, so the anchor is `hr:`, never `crm:`: `/` until the HR tool is connected.

## State
As of YYYY-MM-DD. What is open with them today, in one or two lines of words.

Waiting for:
- <two lines at most: what, and from whom>

## Reports to
Their manager, or `/` when top of chain.

## Role

Whichever case fits, as one block and nothing else.

**A quota-carrying role:**

    segments:     <which ICP segments>
    territories:  <geography or named accounts>
    quota:        <the number, and the period>
    since:        YYYY-MM-DD   <tenure start, absolute date>

**A leadership, founder or advisor role:**

    function:     <the area they own, in three or four words>
    objectives:   <which objectives they own, by name>
    reports:      <who reports into them, or / >
    since:        YYYY-MM-DD   <tenure start, absolute date>

Numbers, key results and deadlines are never restated here: name the objectives and link [[10-data/objectives.md]].

## Expertise
Three bullets at most, one line each, with their inline ground: a domain they are good at (`Enterprise software sales`), never a thing they did or a title read on a profile.

## Performance
Numbers only, against the quota or the objectives in Role, linked to `10-data/` and never restated. No numbers, no section: anything else is a History row.

## History
Advisors only: a founder's page carries no History.

- YYYY-MM-DD [kind] text | src: <pointer>
