---
status: emergent
scope: company
description: "The email templates of the signal outbound"
last-reviewed: 2026-11-18
tags: [gtm]
related: []
---

# Email frameworks

**Email frameworks are the email templates of the signal outbound, each with what fires it, who receives it, the research it needs, the wedge it offers and the breaks it uses.**

**Email frameworks and [[02-wiki/02-demand-generation/01-context/03-outbound/dm-frameworks.md]] are interchangeable.** A framework sits on the page of the channel it was written for, as a trace to start from: an email framework can go out as a DM and a DM framework as an email, rewritten to the craft of the channel it is sent on. A DM stays under 300 characters, and the subject line and the P.S. exist only in an email. Each framework sits on one page only.

**Basic frameworks, for the semi-automated signal outbound.** Each one is written once and slotted per account: a fallback for when a list is worked at scale. A Tier 1 account of [[02-wiki/04-revenue-operations/01-context/02-scoring/account-tiering.md]] is worked one to one and its email is written for that account, from the research on it.

**Read [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]] first.** It holds the emails that worked. A use case covered there is not repeated here.

Under each template, **Breaks** names the pattern breakers of [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]] it uses, and `{{proof}}` is a block of [[02-wiki/03-sales-enablement/01-context/05-collaterals/proof-points.md]], or the sentence is cut. `{{wedge_offer}}` is the wedge the signal picks in [[02-wiki/02-demand-generation/01-context/03-outbound/signal-to-outreach.md]], said in plain words.

## Signal frameworks

### Hiring trigger

- **Fires on**: a role posted that strengthens a function.
- **Receives**: the person who owns the function, or the founder when they are the hiring manager.
- **Research**: the exact title, what the function is asked to deliver, one problem teams adding that role run into and what follows from it.
- **Wedge**: the custom wedge that answers the problem the role is hired for.

```
Subject: {{job_title_lowercase}} ramp

Hi {{first_name}},

A new {{job_title_lowercase}} usually means {{function_goal}} is about to get more hands, and {{problem}} tends to show up first (with {{consequence}} close behind).

I can {{wedge_offer}} for {{company}}, before the new {{job_title_lowercase}} starts.

Curious if this is relevant, given the {{job_title_lowercase}} search?

{{sender_first_name}}
```

**Breaks**: the job title decapitalised · a side note in brackets.

### Mismatched facts

- **Fires on**: a gap readable from outside as two facts that do not fit together.
- **Receives**: the person who owns the gap.
- **Research**: the two facts, and the problem they imply.
- **Wedge**: the custom wedge closest to the gap.

```
Subject: {{fact_1}} + {{fact_2}}

Hey {{first_name}},

Seems like {{observation_1}}, while {{observation_2}}. When those two meet, {{problem}} usually shows up, even with everyone following the same process.

Not sure this applies to {{company}}, but it is the first thing we look at in {{where_we_look}}.

Worth a look?

{{sender_first_name}}
```

**Breaks**: two signals named in the subject · a hedge before the diagnosis.

### New money

- **Fires on**: a round closed, a growth mandate, or an intent signal plus new money.
- **Receives**: the founder.
- **Research**: the signal, and the public material the sample is built from.
- **Wedge**: a sample of what we sell, built on their company from what is public.

```
Subject: after the round

Hey {{first_name}},

{{intent_signal}} usually means {{what_the_round_brings}} soon, and {{problem}} with it.

I put together {{sample_built_on_their_company}} from what is public (about {{n}} minutes of work, another 3 for me to check it).

Is this the best place to send the link?

{{sender_first_name}}
```

**Breaks**: oddly specific numbers · the automation acknowledgment, where the product built the sample.

## Wedge and moment frameworks

### Team like yours

- **Fires on**: a tool or a practice common in their segment, named in a job post, or a post saying it stopped working.
- **Receives**: the person who runs the function, or the founder.
- **Research**: the tool or the practice, the segment, how long they have run it.
- **Wedge**: the custom wedge that reads it.

```
Subject: {{pattern_short}}

Hi {{first_name}},

For a {{segment}} team running {{practice}} on {{tool}}, it's common to notice:

- {{pattern_1}}
- {{pattern_2}}
- {{pattern_3}}

{{what_the_wedge_shows}}.

Would that be useful for {{company}}?

{{sender_first_name}}
```

**Breaks**: an industry insight as the opening · a side note in brackets.

### Picture this

- **Fires on**: a signal that points to the moment the problem shows in their week.
- **Receives**: the founder or the person who owns the problem.
- **Research**: the moment the problem shows, read from reviews, posts or the job post.
- **Wedge**: the custom wedge that answers it.

```
Subject: {{topic_lowercase}} and {{company_lowercase}}

{{first_name}}, picture this.

{{the_moment_in_their_week}}.

{{what_happens_in_that_moment_today}}.

That usually comes from {{the_cause_given_to_the_stage_or_the_pattern}}.

I can send {{wedge_offer}}, and how to fix each finding. Worth it?

{{sender_first_name}}
```

**Breaks**: "Picture this" · a curiosity-driven statement.

### Their week

- **Fires on**: a situation of theirs readable on LinkedIn, such as a founder still closing most of the deals.
- **Receives**: that person.
- **Research**: their situation, and three small moments of their week where the problem shows.
- **Wedge**: the custom wedge that answers the three moments.

```
Subject: {{situation_short}}

{{first_name_lowercase}}, as {{their_situation}} (if LinkedIn is right), I'm guessing your week has moments like these.

- {{moment_1}}
- {{moment_2}}
- {{moment_3}}

Then {{what_it_costs_them}}.

Mind if I show you how?

{{sender_first_name}}
```

**Breaks**: the first name decapitalised · the hedge on inaccurate data.

### The name drop

- **Fires on**: three people of their team, visible on LinkedIn, each tied to a problem we solve.
- **Receives**: the founder or the head of the function.
- **Research**: the three colleagues, their roles and when they joined, and the problem each one runs into.
- **Wedge**: the custom wedge closest to the three problems.

```
Subject: {{colleague_1_lowercase}} and {{colleague_2_lowercase}}

Hi {{first_name}},

I've been speaking with a handful of {{role}}s at {{stage}} companies selling to {{segment}} recently.

Seems a lot of them are juggling similar headaches, wondering if any of these ring a bell for you:

- {{colleague_1}} and {{colleague_2}} {{headache_naming_them}}.
- {{colleague_3}} {{headache_2}}.
- {{headache_3}}.

Any of these concerns atm?

{{sender_first_name}}
```

**Breaks**: a specific colleague named, three of them · human words ("atm").

### Last touch

- **Fires on**: the last touch of a thread with no reply.
- **Receives**: the same person.
- **Research**: what they are busy with now, and the most valuable thing we can still offer.
- **Wedge**: the most valuable one for them.

```
Subject: last one

{{first_name}}, seems like you've got this under control.

If {{company}} ever wants {{highest_value_offer}}, I'll be glad to send it. {{proof}}

Either way, I won't keep showing up uninvited (good luck with {{current_priority}}).

{{sender_first_name}}
```

**Breaks**: proactive disqualification · a side note in brackets · no CTA. It replaces the breakup that follows up and asks for a chat: "following my previous email, I'd love the chance to explore how we can help".

## Humour frameworks

Used only as a test, and who reads it decides whether it fits.

### Their launch

- **Fires on**: a product launch or a public update of theirs.
- **Receives**: the founder or the person who owns the launch.
- **Research**: the launch, who they sell it to, the words they use for it.
- **Wedge**: the value-first move.

```
Subject: {{launch_short}} idea

Hi {{first_name}},

Saw {{their_latest_launch}}. Bold move. If this email flops, I'll blame {{company}} for raising my standards.

I put together {{n}} short notes on {{what_the_launch_changes_for_their_buyer}}, in {{company}}'s own words.

Happy to send them over, or vanish quietly.

{{sender_first_name}}
```

**Breaks**: their brand · the reverse CTA.

### The ladder

- **Fires on**: any signal, as a second touch after a plain first one.
- **Receives**: the founder.
- **Research**: their site and their job posts.
- **Wedge**: the custom wedge, as a one-page read.

```
Subject: tried being funny

Hi {{first_name}},

I know the odds of a cold email working are slim. So I brought a ladder.

Short version: I can send a one-page read of {{what_the_wedge_reads}}, built from your site and your job posts.

Worth a peek, or shall I retire from comedy today?

{{sender_first_name}}
```

**Breaks**: self-deprecation · the reverse CTA.

### Nine-minute experiment

- **Fires on**: a role opened that our product helps.
- **Receives**: the founder.
- **Research**: their site and the job post.
- **Wedge**: the custom wedge, as three questions and their answers.

```
Subject: 9 minute experiment

Hi {{first_name}},

Give me 9 minutes and I'll send you the three questions a new {{job_title_lowercase}} at {{company}} would ask in week one, with the answers your site gives today.

If they're bad, I owe you a coffee next time I'm in {{city}}.

Deal, or no deal?

{{sender_first_name}}
```

**Breaks**: oddly specific numbers · a bet that is no threat.

## Related documents

- [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]], the emails that worked, the page to read first
- [[02-wiki/02-demand-generation/01-context/03-outbound/email-craft.md]], the rules a filled template is checked against
- [[02-wiki/02-demand-generation/01-context/03-outbound/signal-to-outreach.md]], the angle and the wedge each signal brings
- [[02-wiki/02-demand-generation/01-context/03-outbound/dm-frameworks.md]], the same work for a LinkedIn DM

<!-- CTA -->
---

## Want these emails written for your buyers?

Each template above leaves `{{proof}}` and `{{wedge_offer}}` open. The emails that get replies fill them with your proof points and the wedge your won deals started from.

gaja writes the set from your deals, your signals and your proof points, then reads the replies and keeps the frameworks that got answered. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
