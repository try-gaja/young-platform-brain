---
status: emergent
scope: company
description: "Transcript corruption checks before quoting"
last-reviewed: 2026-11-22
tags: [skills, call-summary, contract]
related: []
---

# quality-bar, the checks before a quote

Run every check before quoting a line. A line that fails a check is paraphrased and never quoted, and the garble is named in one line of `## Provenance`.

## The source

| Check | Tell | Action |
|---|---|---|
| Empty record | `Sentences` is zero while title, participants and duration are intact | `STOP: no transcript`, write nothing. The metadata proves a bot joined, never that a conversation happened |
| Wrong transcript | the `Id` in the payload differs from the id requested | stop and fetch again. Stage every transcript to a path carrying its own id |
| One meeting, two recordings | two records share the meeting link and start minutes apart | write ONE summary, and use the second recording only for what the first missed |
| Auto-summary | the text is the notetaker's summary and not the transcript | never quote it, never take a date, an action or an agreement from it. A claim resting only on it says so where it stands |

## The transcript

| Check | Tell | Action |
|---|---|---|
| Auto-translation | the call mixes two languages | quote only spans that stayed in the source language |
| Phonetic mangling | a product or proper name reads wrong inside a sentence that reads fine | never quote the name as transcribed, name the garble |
| Speaker mis-mapping | two people carry the same label | attribute from content, and say so |
| Hallucinated tail | a long final stretch with one speaker, thinning content, no interruptions | find where the conversation ended, quote nothing after it, name the cutoff |
| Boilerplate splice | a subtitle credit or a sign-off inside live speech | treat it as an artefact, and never quote the sentence it cuts |

## The summary

1. A decision, a verdict or a condition is proved by the one line that settles it, never by the most striking line.
2. A gap is declared and never filled: `/` when we looked and found nothing.
3. A cell that does not fit the call is named in `## Provenance`, never forced.
4. Write the consequence somebody can act on, never an adjective.
