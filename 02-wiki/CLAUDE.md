---
status: emergent
scope: company
description: "02-wiki, the departments and how they compose"
last-reviewed: 2026-11-17
tags: [navigation, contract]
related: []
marker: CANONICAL
---

# 02-wiki, the departments

`01-foundations/` DEFINES. This layer COMPOSES from it and never redefines. A department page that restates a foundation instead of linking to it goes stale the first time that foundation is edited.

**Five departments exist as folders**, the five areas a go-to-market team works in. Their doors and contents are written one department at a time.

## The shape of a department, and every one is born with it

    {NN}-{department}/
      README.md        the door: what this department owns and what it does not
      01-context/      what this department works FROM: its situation, and the
                       truths it composes out of 01-foundations/
      02-docs/         what this department PRODUCES and how it RUNS: analyses,
                       playbooks, processes, runbooks, checklists, templates
      03-archive/      retired material. Born empty, always takes the last number

**The test between the first two is the question each answers.** `01-context/` answers *what is true around this department and what does it work from*, and a reader outside it comes here to find out. `02-docs/` answers *what has this department made and how does it run*, and a reader outside it rarely needs it.

**`01-context/` is divided into numbered folders, one per group of pages**, each named after what its pages are: `01-messaging/`, `02-signals/`, `01-data-model/`. A folder holds the few pages its group needs, or only a README that says what goes in it and how it fills.

**The archive is born with the folder, empty.** Its number expresses last rather than a slot, so it renumbers when a sibling is born beside it. Nothing that is true points into an archive: a live page linking one picks up a reference to retired thinking, wearing the authority of the page that linked it.

## The departments

| | Owns |
|---|---|
| [[02-wiki/01-product-marketing/README.md\|01-product-marketing/]] | the message, the personas, the brand, the competition and the product as a buyer reads it |
| [[02-wiki/02-demand-generation/README.md\|02-demand-generation/]] | the motion, the signals, the outbound and the content: how attention becomes a conversation |
| [[02-wiki/03-sales-enablement/README.md\|03-sales-enablement/]] | the deal and what a seller is given: the sales process, the scripts, the templates, the commercial terms, the collaterals, the battlecards |
| [[02-wiki/04-revenue-operations/README.md\|04-revenue-operations/]] | the data model and the scores an account carries |
| [[02-wiki/05-customer-success/README.md\|05-customer-success/]] | after the signature: onboarding, health, renewal |

A new department is born with zero changes at the root: make the folder with its three sub-folders, write its door, and nothing else moves.

## What a write in here owes

Every page names the foundation it composes from, by link. Where a claim rests on something outside this repo, say what and when.
