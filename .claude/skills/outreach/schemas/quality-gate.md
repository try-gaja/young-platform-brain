---
status: emergent
scope: company
description: "The ten-point gate every touch passes before it is shown"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# The ten-point gate

Run at stop 6 of `outreach` on every draft before it reaches the operator. **All ten pass or the draft goes back to the step that owns the failure.** Nine are judgment and one is a script, and the file says which is which so nobody eyeballs the one that has a checker.

| # | Point | Passes when | Owner if it fails |
|---|---|---|---|
| 1 | **Signal present** | the message opens from a specific observation about them, not from a category | the angle, or the enrichment behind it |
| 2 | **Persona matched** | the register fits who this human is, not only the role they hold in the purchase | the persona classification in `enrich-persona` |
| 3 | **Destination language** | it says what they BECOME, never what we built. The mechanism is not the message | Destination language in [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]] |
| 4 | **Ego-safe** | no line implies they are wrong, behind or failing. The problem is named at the level of the situation or the stage, never personal | Ego protection in [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]] |
| 5 | **Pattern breaker** | two or three, fitted to the diagnosis. Never more | Pattern breakers in [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]] |
| 6 | **No banned formula** | **RUN THE CHECK, do not read for it.** `python3 .claude/skills/brain-lint/scripts/lint.py` carries the regex pass, and R14 alone holds thirty words a model reaches for by default | [[.claude/rules/banned-formulas.md]] |
| 7 | **One CTA, and it is soft** | a single ask, and it is small enough to say yes to without a meeting being the only option | CTA rules in [[02-wiki/02-demand-generation/01-context/03-outbound/email-craft.md]], The ask in [[02-wiki/02-demand-generation/01-context/03-outbound/dm-craft.md]] |
| 8 | **Subject looks internal** | written LAST, and it reads like something a colleague sent | [[02-wiki/02-demand-generation/01-context/03-outbound/subject-lines.md]] |
| 9 | **Length compliant** | the word count for this touch and this channel. A DM under 300 characters, no pitch in the first one | Word count by touch in [[02-wiki/02-demand-generation/01-context/03-outbound/email-craft.md]], Message architecture in [[02-wiki/02-demand-generation/01-context/03-outbound/dm-craft.md]] |
| 10 | **A real personal anchor** | the message opens from something about the PERSON that nobody else writing to them would reference. Company-level context alone is a company signal, and a message built on it could have gone to anybody there | the buckets in `enrich-persona`, and The personal reference rule in [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-playbook.md]] |

**Point 6 is the only one with teeth**: what can be a regex is a regex, and the other nine are judgment because nothing can check them yet. Reading for banned formulas by eye is how a model passes its own output: the words in R14 are the ones it reaches for precisely because they are statistically common.

**Point 10 has a floor and it is worth stating plainly.** When no personal anchor exists, the honest move is a core-static touch declared as such, not an invented anchor. `enrich-persona` returns that verdict and this skill does not overrule it.
