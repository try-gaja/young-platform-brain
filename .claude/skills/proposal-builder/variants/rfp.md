---
status: emergent
scope: company
description: "RFP variant: the buyer's questions set the order"
last-reviewed: 2026-11-22
tags: [skills, sales]
related: []
---

# rfp, the buyer's questions set the order

Skill-private schema for `proposal-builder`. Opened at stop 0 when the buyer sent a tender, an RFP or a vendor questionnaire, and it is the only variant file the run reads.

## The order

The buyer's document, question by question, under their numbering. The answer goes where they asked for it, in the format they asked for: a field length, a yes or no with a comment, a price table.

## Each answer

- **From a page**: the answer, and the page it came from in Provenance.
- **From the calls**: their own words, when the question is about their situation or their goals.
- **Nothing holds it**: `[TO ANSWER]`, with who on the team would know, such as security, legal or the product owner. Never a plausible guess, because an RFP answer is a commitment the buyer can hold us to.
- **A requirement we do not meet**: said plainly, with the alternative when one exists.

## The price

The price table of the RFP, filled from the lines stop 3 cleared. A discount stop 3 did not clear stays out of the table and goes to Approvals pending.

## At the top of the reply

The count of questions, answered, `[TO ANSWER]` and not met, and the submission deadline when the document states one.
