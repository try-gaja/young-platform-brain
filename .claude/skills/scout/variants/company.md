---
status: emergent
scope: company
description: "scout company: who the company is and what it sells"
last-reviewed: 2026-11-25
tags: [skills, contract]
related: []
---

# company, who they are and what they sell

Variant of [[.claude/skills/scout/SKILL.md]], opened at stop 0. P2 of [[05-projects/complete-your-brain/02-tickets/01-public-sources.md]], the first evidence any brain gets.

## Suffix

`05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-company.md`

## Target pages, the checklist comes from these

- [[01-foundations/01-identity/identity.md]], [[01-foundations/01-identity/problem.md]], [[01-foundations/01-identity/category.md]], [[01-foundations/01-identity/leadership-team.md]]
- [[01-foundations/03-offer/offerings.md]], [[01-foundations/03-offer/packaging.md]], [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]], [[02-wiki/01-product-marketing/01-context/05-product/product-features.md]]
- [[01-foundations/01-identity/mission-and-vision.md]], [[02-wiki/01-product-marketing/01-context/01-messaging/faq.md]], from the site's own FAQ

**The UVP is read here and written by `narrative`**, which holds the proof it rests on: what this variant finds on the promise goes into its evidence for that variant to use.

## Surfaces, and the order

1. **The navigation first, in a real browser.** Open the main navigation, every menu included, and list every domain and subdomain it links to before anything else is read. A microsite on another domain can carry the whole pitch to the buyer, and the main domain's link map never reaches it. **List every language version too, from the language switcher, and read the pages for the buyer in each**: a server can answer the scraper with one language only, and another version can carry a newer or different offer, as Talent Garden's Italian corporate pages named five areas, two tools and its AI agents where the English pages named four needs. Where two versions differ, the version in the language of the company's home market goes to the page's section and the other to `## Conflicts`. Read each one that speaks to that buyer, by the rules below. **The pages where the company describes itself are read first, before any product page, each in the real browser**: the About page, the about-us of the careers site, a brand site, a brand narrative or brand book, a manifesto, a values page, a press kit. They state the mission, the vision, the values, the positioning and the tone in the company's own words, which the home page rarely carries, and their counters and tabs render only in the browser. What they say on positioning, messaging and tone goes to `## Outside the checklist` for the narrative and voice variants.
2. **Then the site, and the WHOLE link map.** When the home page holds less than a paragraph of text, the company's own channels are read first: its YouTube About page, its Instagram, the founder's posts. **Every product's pricing page** is one surface with a budget of its own, at most 5 fetches, when the company sells several products. Open every page the map names, and skip only these: legal, privacy, terms, login, checkout, and the individual blog posts where the index answers. The list of what to open is not enumerated on purpose: a closed list of page types misses whatever this company invented, its use cases, its solutions by role or by industry, its integrations, its security page, its docs, its academy, its comparison pages, and those are often the densest pages on a rich site. What answers the checklist goes to that page's section, and what does not goes to `## Outside the checklist`.
3. **Then outside the site**, with the search provider: the LinkedIn company page, the founders' public posts about why the company exists and what it sells, press, podcasts and the founders' interviews; **a founder's podcast episode is read as its transcript** where one is published, since an episode can hold the sales cycle, the first customers and the share of clients by word of mouth that no page carries. **The LinkedIn company slug is read from the site's footer**, never guessed: a guessed slug can open another company's page. A dated fact, a funding round, a hire, a launch, carries the date it happened beside the date of the article, and one with no event date is left out.
4. **At most 15 scraper calls and 8 search calls**, plus at most 30 raw HTML fetches with `curl` and the 5 of the product pricing pages, counted apart.

## What this variant writes back

At stop 4, beside the evidence file: the founders it identified, with their names, roles and profile URLs, into the `## The company` section of [[05-projects/complete-your-brain/map.md]]. Every later variant reads them from there rather than finding them again. A person listed under a founders heading who the record shows in another role is written with both, never reconciled silently.

## What fires it

The operator gave the website at P1 of the ticket, or the identity and offer pages no longer match the live site.
