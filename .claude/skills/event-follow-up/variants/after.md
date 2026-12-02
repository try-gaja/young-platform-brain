---
status: emergent
scope: company
description: "After variant: the follow-up for each person by attendance"
last-reviewed: 2026-11-22
tags: [skills, outbound]
related: []
---

# after, the follow-up by attendance

Skill-private schema for `event-follow-up`. Opened at stop 0 when the event is past, and it is the only variant file the run reads.

## Who gets a follow-up, stop 6

Every person whose company's verdict is `in` or `conversation`, at most 15 a run, `met` first, then `attended`, then `missed`. `outside` and `kill` get none and are listed. A person whose attendance the export does not carry is asked about once, as a group: "these N people have no attendance, did they attend?". With no answer they take the `registered` message below.

## The message, by attendance

| Attendance | Opens on | The one ask | Send within |
|---|---|---|---|
| `met` | what was said in person, from the operator's notes, and the next step agreed there | the step agreed | 24 hours |
| `attended` | the session they attended, by its title, and one point of it that bears on their role | a reply, or 15 minutes the next week | 48 hours |
| `missed` | the event they registered for, and the one takeaway or the recording | the recording, or a reply | 72 hours |
| `registered` | the event, and the one takeaway, never claiming they were there | a reply | 72 hours |

**A `met` message is written only from what the operator says was said.** No notes for a person: ask one question per person, what you talked about and what you agreed. A person with no answer gets no `met` draft and is listed.

## The gate

| Check | Pass |
|---|---|
| the event | named in the first two lines |
| attendance | the message says nothing about being there that the attendance does not show |
| one ask | one question in the message |
| `met` | every detail of the conversation is in the operator's notes |
| timing | the send-within column, counted from the event date, is shown beside each draft |
