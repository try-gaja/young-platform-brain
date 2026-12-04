---
status: emergent
scope: company
description: "The two registers a Slack message takes"
last-reviewed: 2026-11-22
tags: [skills, contract]
related: []
---

# registers, how a message reads and why

Read at stop 4 of [[.claude/skills/slack/SKILL.md]], after the channel is resolved and before a line is drafted. It holds the RULE; which register a channel takes is read from that channel's own `purpose` on Slack, returned with its id.

## The two registers

| Register | The channel's purpose says | How it reads |
|---|---|---|
| `teaching` | a body of work being explained | no greeting and no close, an emoji plus a bold heading per section, the reader is there to learn one thing |
| `room` | people talking | a greeting naming the moment, one `:emoji:` opening each paragraph, people named, a counterpart quoted in their own words, a close in the operator's own register |

**Neither is the default.** A purpose fitting neither is `STOP: register unresolved`, and the channel's purpose on Slack is what has to change, never this file.

**Fill this from your own published messages, not from this table.** Take the last three messages that worked in each room and write down what they actually did: where the subject sits, what marks a section, whether people are named, how it closes. The two rows above are what one workspace measured, and the shape a room takes is a property of that room.

## The three surface rules, and each one is the surface rather than a taste

**No table in the body.** Slack does not render a markdown table, it posts the pipes. Material that is genuinely tabular reads worse in the message than anywhere else, and the message is the one place it cannot be fixed afterwards.

**A table goes to a canvas and the message links it.** A canvas is a living surface, so it keeps `mirrors:` with its body hash; a message is an event and keeps none. Stop 7 of the skill carries that split.

**A blockquote is a quotation.** Slack renders it, and a reader takes it for somebody's words. Using it to isolate a rule spends that meaning on a sentence nobody said.

## What this file is not

Not the channel list, which is the workspace's own and is read live. Not the message templates, which are [[.claude/skills/slack/variants/update.md]] and [[.claude/skills/slack/variants/alert.md]]. Not the operator's voice, which is a writing question and lives on the desk.
