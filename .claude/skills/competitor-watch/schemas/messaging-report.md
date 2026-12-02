---
status: emergent
scope: company
description: "The shape of the competitor messaging report"
last-reviewed: 2026-11-22
tags: [skills, competitor, messaging]
related: []
---

# The messaging report, what the competitors say

Skill-private format for the `messaging` variant of `competitor-watch`. Written by the orchestrator from the evidence files, read by the operator before a messaging or positioning session. It lives in `09-sources/research/` as `{YYYY-MM-DD}-competitor-messaging.md`.

## Who reads it and what it owes them

The operator, before writing messaging. It owes them the findings that change what they write first, and the evidence behind each one second. Every section opens with what it found in three lines, then its tables.

## Frontmatter

    ---
    status: emergent
    scope: company
    description: "Competitor messaging report, {YYYY-MM-DD}"
    last-reviewed: {YYYY-MM-DD}
    tags: [research, sources, competitor, messaging]
    related: []
    ---

When the report is mirrored to the Document store, the frontmatter gains:

    mirrors:
      - surface: {the Document store}
        url: {the document URL}
        synced: {YYYY-MM-DD}
        hash: {SHA-256 of the body below the frontmatter, as scripts/mkdoc.sh prints it}

## The sections, in this order

1. **Read this first.** The eight to twelve findings that change what the operator writes, one paragraph each, naming the companies behind it. No table.
2. **The vocabulary map.** Words against companies: the category words, the mechanism words, the promise words. A cell is a tick with a source; the last column counts. Under it, which word each company owns, meaning uses in its headline, and which words are crowded.
3. **Headlines and taglines, verbatim.** Company, headline, subheadline, tagline, date read, URL.
4. **Positioning anchors.** Company, category claimed, primary anchor, secondary angle, buyer named, verbatim where possible.
5. **What the blogs talk about.** Per company, the themes with the last titles and dates, and the page kinds. Then across the set: the themes that recur and the ones that stand alone.
6. **What the founders talk about.** Per founder with a public voice: name, company, the topics of the last posts with dates, the recurring claim. Then across the set.
7. **Search pages and comparison pages.** Who builds `X vs Y` and `what is` pages, against whom, and for which terms.
8. **Manifestos.** Who has one, its thesis in one line, its URL. Who claims a category and who claims a method.
9. **Promises and proof.** The outcomes each company claims, and whether a number or a named customer stands behind the claim on their own site.
10. **What nobody says.** The claims absent from the whole set, stated as observations with the check that produced them.
11. **Worth borrowing, with the source.** Mechanics, page kinds and structures worth borrowing, each with its URL and what it does well. Borrowed as a mechanism, never as words.
12. **The claims we would make about them, tested.** Where the messaging work is likely to name a competitor, the narrower claim that survives their founder reading it.
13. **Method and egress.** The evidence files read and their dates, what was fetched fresh, the counts, the names whose evidence was too thin for a section.

## The rules the report signs

- Every quoted line is verbatim, dated, with its URL, or with the evidence file and the surface it was read on, since the evidence file carries the URL and the date. A paraphrase is written without quotes.
- A word is attributed to every company that uses it.
- No em-dashes, absolute dates, English, and no line that could appear unchanged in any agency post: [[.claude/rules/banned-formulas.md]].
