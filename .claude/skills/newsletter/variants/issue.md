---
status: emergent
scope: company
description: "Issue variant: one newsletter email from the month's posts"
last-reviewed: 2026-11-22
tags: [skills, content]
related: []
---

# issue, the month's posts as one email

Skill-private schema for `newsletter`. Opened at stop 0 when the variant is `issue`, and it is the only variant file the run reads.

## The input, stop 1

The month: the one the operator names, else the month that just ended. Then:

    python3 .claude/skills/newsletter/scripts/month_posts.py <YYYY-MM>

It lists the published posts of the month with their pillar, subtopic and format, and names the drafts it left out. Exit 2 with no topic from the operator is `STOP: no material`. A topic the operator gives instead of posts is the material, and the issue has one section.

## The shape, stop 3

| Part | Rule |
|---|---|
| subject | two options, each written from a pattern of the hook page and labelled with it, at most 50 characters |
| preview | one line, at most 90 characters, saying what the reader gets |
| opening | one paragraph: the thread that runs through the month's posts, in the author's words |
| sections | two to four, one per post, longest-performing or most-asked first: what the post argued, one thing the email adds that the post had no room for, the link to the post |
| the ask | one, the stage's ask on the funnel page: the month's giveaway, a standard wedge, or a reply to the author |
| sign-off | the author's name |

300 to 600 words. A post is never pasted: the section is written for someone reading an email, longer than the post's opening and shorter than the post.

## The gate, stop 5

| Check | Pass |
|---|---|
| material | every section comes from a published post or the operator's topic, never from a draft |
| one ask | exactly one ask in the email |
| numbers | every number is in the post it came from |
| links | every section ends on its post's URL, or `[link to the post]` where the file carries none |
| the banned-formula pass | no finding |
