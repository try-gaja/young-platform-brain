---
status: emergent
scope: company
description: "scout voice: how they write and how they look"
last-reviewed: 2026-11-22
tags: [skills, contract]
related: []
---

# voice, verbatim and by surface

Variant of [[.claude/skills/scout/SKILL.md]], opened at stop 0.

**Whole sentences, never fragments.** A voice is a rhythm, and a clipped phrase loses the thing being measured.

## Suffix

`05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-voice.md`

## Target pages, the checklist comes from these

- [[02-wiki/01-product-marketing/01-context/03-brand/brand-guidelines.md]]
- [[02-wiki/01-product-marketing/01-context/01-messaging/taglines.md]]
- [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]], its Founder viewpoints included, and [[02-wiki/02-demand-generation/01-context/04-content/subtopics.md]]
- [[02-wiki/02-demand-generation/01-context/04-content/funnel.md]], for what each post asks of the reader and what the company gives away

These are the voice pages [[.claude/skills/brain-fill/schemas/page-sources.md]] gives to `public-sources`. The other pages of `02-wiki/02-demand-generation/01-context/04-content/`, the formats, the hooks and the visual system, ship finished and are no target: the visual system takes its colours from the brand guidelines.

## Surfaces, and the order

1. **The site copy**: the hero, the section headers, the calls to action, the FAQ tone, and wherever the company writes about ITSELF. That is an about page where one exists and a SECTION of another page where it does not, a `Meet the founders`, a `Who we are`, a `Why we built this`. A site with no `/about` route has not necessarily stopped talking about itself, and reporting the missing route as the answer misses the section that was there. Beside the site's headlines, the ad copy `scout narrative` read in the Meta and LinkedIn ad libraries, taken from its evidence file in `01-research/` at no extra call: the hooks and taglines the company pays to test.
2. **The visual identity, READ from the files and not inferred.** Section `Reading a site with the scraper` of [[.claude/tools/connections.md]], rule 5, is the method. Fetch the page's compiled stylesheet and count the hex values by frequency: the brand colour is the one that repeats, its darker states are the neighbours that appear once or twice. Fetch whatever loads the typefaces, usually a font query in the JS bundle, and take the families with their exact weights from the query itself. Then run the scraper's branding format on the home page and one inner page as a CROSS-CHECK, and keep its output as returned. Note the logo file URLs. Where the two disagree the files win, and the disagreement is recorded: a derived read can return colours that appear nowhere in the stylesheet.

   **Download the press kit's own files.** Where the company publishes a brand site or a press kit whose palette, typefaces and logos ship as images, zips or PDFs, download them with `curl` into an empty folder of the scratchpad, never into the brain: read the images, list what each archive holds, and run nothing inside it. A hex value, a colour name or a Pantone reference printed on the company's own file is SAID by the company and names the palette; the stylesheet's count then says which of those colours the site actually uses.

   **Name the design system if the site uses one.** A token block that matches a public UI kit's defaults means the company adopted the kit and never themed it, which is a finding about the brand and not about the code: the brand colour then lives in hardcoded utilities rather than in a token, and there is nothing to hand a designer.
3. **The LinkedIn company page and the founders' posts**, with the Search provider: the company's own posts, and for each founder post whether it speaks for the company. Record whether the company page writes or only reshares.
4. **What repeats and what differs**: a block of copy appearing word for word on two surfaces, and a name or label appearing in two wordings.
5. **What they publish about, who publishes it, and what they ask for at the end.** Four readings, all from surfaces 1 and 3 and costing no extra call:

   - **The subjects that recur across the posts and the articles.** Group them and count: three groups that hold most of what was published are the PILLARS, in the order of [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]], the problem, the offer, the people, and the recurring angles inside each group are its SUBTOPICS, three per pillar. A pillar is what they want to be the most credible about; a subtopic is one argument inside it.
   - **Who publishes, and as what.** Per named person: do they speak for the company or as themselves, and what subject is theirs alone. That is the observable half of the Founder viewpoints. The half that is not observable, what each person SHOULD publish, is a proposal: an engineer writes about how something is being built and what broke, a seller about the conversations they are having, a founder about the decision and the reason. One line per function the company has, from the roles its own record names.
   - **What they ask the reader to do, at the end of each thing.** The call to action per surface and per format, whether the same action is asked twice under two verbs, and what the company gives away in exchange: the stages and the giveaways of the funnel.
   - **The rhythm.** Dates and cadence across the posts and the articles, and whether anything looks like a series.

6. **At most 8 scraper calls and 8 search calls**, plus at most 6 downloads of a press kit's files and 30 raw HTML fetches with `curl`, counted apart.

## What fires it

P6 of [[05-projects/complete-your-brain/02-tickets/01-public-sources.md]], and it reads what the earlier variants already quoted rather than fetching it again.
