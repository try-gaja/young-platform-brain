---
status: emergent
scope: company
description: "The ten-point gate a post passes before it is shown"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# The ten-point gate

Run on every draft before it reaches the operator. **All ten pass or the draft goes back to the stop that owns the failure.** Eight are judgment and two run in one script pass, and the file says which so nobody reads for the ones with a checker.

| # | Point | Passes when | Owner if it fails |
|---|---|---|---|
| 1 | **Hook above the fold** | it stops the scroll and earns the see-more click | `write`, variant `hook` |
| 2 | **The body delivers the hook's promise** | the reader gets what the hook implied. A hook that oversells is a hook the body cannot pay for | the body stop |
| 3 | **One sentence per line** | no walls, no fragments. It is how the platform is read | the body stop |
| 4 | **No banned construction** | **run the check.** `python3 .claude/skills/brain-lint/scripts/lint.py --path <the post file>` carries the regex pass | [[.claude/rules/banned-formulas.md]] |
| 5 | **The voice is the operator's** | could this operator have written it. Read against the voice file and the recent deltas | the voice stop |
| 6 | **No invented number** | every figure is real and checkable. A fabricated one is never recovered from | the body stop |
| 7 | **Destination language** | every line says what the reader becomes, never what the company built | see below |
| 8 | **The call to action matches the stage** | one ask, the one the post's stage names in `Funnel stages` of [[02-wiki/02-demand-generation/01-context/04-content/funnel.md]] | the body stop |
| 9 | **No em-dash** | in the same script pass as point 4 | the regex |
| 10 | **The specificity test** | could only this company have written it. A post anybody in the field could publish earns an audience anybody could reach | the topic, and therefore `content-plan` |

**Points 4 and 9 are the only ones with teeth**, the constitutional-9 shape: what can be a regex is one, and the other eight are judgment because nothing checks them yet. Reading for banned formulas by eye is how a model passes its own output.

## Destination language, point 7 in full

**Every line describes what the reader becomes, never what the company builds.** The rule and the company's own table of what it builds against what the buyer becomes are `Destination language` on [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]], and the rule holds in a post as it does in an email.

| Never | Instead |
|---|---|
| we build, we create, our system | you go from [this] to [that] |
| our product helps you, our tool enables | your team now, your pipeline now |
| this framework, this platform | you own, you can, you decide |

**The rewrite test.** Read every sentence and ask whether it describes the reader's transformation or the offering. If it describes the offering, it is rewritten.

Worked:

    Before   Our audit framework helps you find broken data architecture before
             automation fails.
    After    After the audit you know exactly which data problems will amplify
             the moment automation hits, before they break your sequences.

The mechanism is never the message. It is the reason the message is true, and the reader meets it later or not at all.
