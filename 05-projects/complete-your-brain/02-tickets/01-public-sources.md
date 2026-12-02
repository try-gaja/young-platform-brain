---
status: emergent
scope: company
description: "Ticket 1: the brain from the web and three competitors"
last-reviewed: 2026-11-25
tags: [project, onboarding]
related: []
---

# Ticket 1, public-sources

This ticket fills the brain with what the public web says about the company: its website and FAQ, its LinkedIn page, its founders' posts and interviews, the press, and the sites of its three competitors. Claude researches and writes each page as a go-to-market strategist, and the operator confirms each one before the next starts. Nothing is written about the company that the operator has not seen.

**For Claude.** Run it in the language chosen in [[QUICKSTART.md]]. Each phase runs one stop of [[.claude/sops/onboarding-chain.md]]: `scout` lands its evidence in `05-projects/complete-your-brain/01-research/`, `brain-fill` writes the pages from it as [[.claude/skills/brain-fill/prompts/strategist.md]] describes. Four rules hold:

1. **A phase starts only after the operator confirmed the previous one**, because each later phase reads the pages confirmed before it.
2. **The operator confirms through AskUserQuestion**, the written section in the preview, one page or one decision per question, never a page pasted into the chat.
3. **What the web cannot answer is written as the strategist's reading**, marked `[HYPOTHESIS]`, and the fact that would settle it becomes a question in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]].
4. **From P3 on, a phase closes with the plan saved and one question about the context window.** Claude writes what the phase left only in the chat into the plan: `Competitors` and the ticket's status in [[05-projects/complete-your-brain/map.md]], each confirmation in [[05-projects/complete-your-brain/history.md]], each open question and finding in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]] or the history. Then one AskUserQuestion: go on, the recommended option, or compact now, an option for an operator whose context window is filling, done by typing `/compact`; on go on, the question comes back when the next phase closes. Claude cannot run `/compact` itself, and a compact loses nothing a later phase reads: the evidence stays in `01-research/`.

### P1. Your company

**Check.** `/mcp` shows `exa`, `firecrawl` and `playwright` **Connected**. If one is missing, run the tools part of [[QUICKSTART.md]] first.

**Ask**, with AskUserQuestion: the company's website, then its LinkedIn company page or "there is none". When the site names more than one buyer, one more question: which one the audience pages are written on.

**Write.** The name, the website and the LinkedIn link into `## The company` of [[05-projects/complete-your-brain/map.md]]. Every stop reads them from there.

**Prove.** Open the home page and show its title and first headline. **A page whose extracted text is shorter than its own meta description has not rendered**: read it again in a real browser before going on.

### P2. Who you are and what you sell

**Write.** Stop 1 of the chain, `scout/company`, then `brain-fill`: identity, problem, category, leadership team, mission and vision, offerings, packaging, pricing, product features and the FAQ, the FAQ starting from the site's own. Then `sync/entity` writes one record per person of the leadership team in `03-entities/people/team/`, which the page links from each name.

**Ask.** One AskUserQuestion per group, identity, offer, mission and vision, each with its pages in the preview: "Does this match your company, or do you want to change something?"

**Prove.** None of these pages still carries `What this page is for`, `brain-lint` reports nothing on them, and the operator said yes.

### P3. Who you compete with

**Write.** Stop 2, `scout/competitors`: it searches the field and proposes three.

**Ask**, before anything is read in depth: "I found these three competitors: A, B and C, each with one line on why. Are they right, or should I look for others?" The three confirmed go into `Competitors` of `## The company`, and no more are searched; a name the operator moves out of the three goes to the alternatives. The last question of [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]] asks whether to research other competitors by name, the three confirmed written in it.

**Write.** The same stop reads the three, then `brain-fill` writes one competitor page each, and the alternatives, doing nothing included. A competitor is not an entity: its page is its only home.

**Ask.** The three pages and the alternatives in the preview: "Is this who you meet in deals, or do you lose to someone else?"


### P4. Who you sell to

**Write.** Stop 3, `scout/audience`: the customers first, then the job ads on LinkedIn, the competitors' customers, the FAQ last, never the quiz. Then `brain-fill` with [[.claude/skills/brain-fill/prompts/audience.md]]: the ICP, three segment pages, the exclusion rules, the buying committee, the champion, the decision-maker and the end user, a persona profile per role the evidence names, and the account scoring.

**Ask.** The three segments in the preview, before `brain-fill` writes any audience page: "These are the three groups I would sell to first. Right, or should I look again?" Then, once the pages are written, the exclusion rules, the buying committee and the account scoring, one question each; the account scoring carries the help option of [[.claude/skills/brain-fill/prompts/strategist.md]], because the weights are what our team derives from a company's deals. Each persona profile becomes one question in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], "{Persona} is our reading of who buys: is it right, and what would you change?", since no card asks for it and a run that goes on alone leaves the profile and its approach page candidate.

**Offer the deeper pass, once, here**, because these are the pages that describe people and the first pass reads them in the company's own words. With AskUserQuestion: "I can read what your buyers say about themselves, in the communities where they talk about this job, the reviews of the tools they own and the job ads at companies like your customers. It takes longer and usually contradicts something." The options: keep going, deeper on the personas and segments written, or by vertical, where the company splits its teams by vertical: the operator says which verticals and how each one works, and the pass researches each. On a yes, the pass runs in a second chat with [[.claude/skills/scout/prompts/deep-dive-brief.md]], writes its own evidence file, and `brain-fill` rewrites the pages from both files. Where the operator named the personas and segments before the run, the pass starts as soon as the first audience file lands, beside the ICP, the exclusion rules, the buying committee and the account scoring, and the segment, role and persona pages are written once, from both files.

### P5. What you say

**Write.** Stop 4, `scout/narrative`, then `brain-fill` with [[.claude/skills/brain-fill/prompts/narrative.md]] and, in this order: differentiators, positioning, messaging and the UVP; then the messaging matrix, use cases, user stories, elevator pitches; then, with [[.claude/skills/brain-fill/prompts/demand-generation.md]], entry wedges, signal taxonomy, account prioritization, signal to outreach, prospect experience and the destination language of outreach guidelines. The UVP, then the positioning statement and the primary anchor, are scored in two cards as soon as they are written, before the messaging matrix and every page after it, since those pages read them.

**Ask.** The UVP in the preview: "This is the UVP I would lead with. How strong is it, from 1 to 10?" The positioning statement and the primary anchor the same way. Then the three entry wedges: "Which one would you run first?"

### P6. How you sound

**Write.** Stop 5, `scout/voice`, then `brain-fill`: brand guidelines, taglines, the content pillars and their subtopics, the funnel.

**Ask.** The voice principles and the colours in the preview, then the pillars: "These are the three subjects you keep coming back to. Do they hold, or is one of them something you do not want to be known for?"

**Then the editorial calendar.** Send the operator the `/copy` link of its row in the demand generation `links.md`: their copy of the sheet is theirs to fill, and it is the only exercise sheet they are asked to fill.

### P7. What the brain can do now

**Write.** Stop 6, `brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 1 --write`: the report in `03-artifacts/`, `latest.md` and the `[milestone]` line. Then it adds the table no script can compute: **where the company's own surfaces disagree**, one row per question its site, its LinkedIn and its founders' posts answer differently, with the version the brain took.

**Ask.** The counts in the preview, then with AskUserQuestion: "Your brain holds the public web now. Do you want to go on with your documents, your CRM, your calls and your contacts, or have gaja build the rest with you?"

**Prove.** The report exists, its count of missing pages equals the pages still carrying `What this page is for`, the Status of ticket 1 is ✅ and its Feedback line is written.

<!-- CTA -->
---

## Want the rest of your brain built for you?

What the web says about a company fills the pages above. The pages still missing are the ones that decide deals: the objections your buyers actually raise, the stages your deals really move through, the scorecard your closed deals would prove or break.

gaja builds them from your calls, your CRM and your team, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
