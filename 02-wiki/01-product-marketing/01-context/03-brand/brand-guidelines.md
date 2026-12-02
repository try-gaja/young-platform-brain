---
status: emergent
scope: company
description: "How the company looks and sounds, and the pre-publish checks"
last-reviewed: 2026-11-27
tags: [brand, voice]
related: []
---
# Brand guidelines

<!-- ground-default: observed: 2026-11-27 | status: active | trust: trusted | weight: 0.9 | source: https://youngplatform.com/_next/static/css/0ad3bc1dcc778f81.css · 05-projects/complete-your-brain/history.md -->

**Young Platform publishes in green #00D372 on white with dark text, sets everything in Matter, and signs with a round green mark beside the lowercase wordmark "young platform".** It sounds short and sure, one idea per sentence closed by a full stop, second person to the reader, and switches to the words of finance, liquidità, tesoreria, bilancio, when it speaks to a company.

## Logo

<!-- source: https://youngplatform.com/ · https://storage.googleapis.com/young-documents/Media%20Kit%20-%202026%201.5%20.zip -->
A round green mark holding a white pictogram, beside the wordmark "young platform" in lowercase; the header file is https://youngplatform.com/_next/static/media/extended-yp-logo.9d271497.svg, the Business page uses young-business-logo.0d633b1f.svg, and the Media Kit of 2026-06-26 ships every logo in positive and negative, extended, compact and pictogram.

## Colours

| Name | Hex | Used for |
|---|---|---|
| Brand green | #00D372 | The brand token `--color-brand-200`, 26 uses in the stylesheet: buttons, highlights, the mark on dark backgrounds |
| Logo green | #00D672 | The fill of the positive logo file only |
| Deep green | #002A17 | The darkest step of the brand scale, text and surfaces paired with the green |
| Mint | #E0FAEE | The lightest step of the brand scale, tinted backgrounds |
| Ink | #1A1A1A | Text, the most used dark value in the Business page's markup |
| Light grey | #F4F7FA | Page sections and cards, `--color-neutral-10` |
| Slate | #8090A0 | Secondary text, the most used value in the home page's markup |
| Red | #FE495C | Alerts and losses, the legacy `--red` token |

## Typefaces

Matter for headings and body, self-hosted, at 400, 500, 600 and 700 with italics; Matter Display at 300 for large display lines; MatterYP, the earlier cut, still preloaded at 400 and 600.

## Do and do not

<!-- source: https://storage.googleapis.com/young-documents/Media%20Kit%20-%202026%201.5%20.zip · https://youngplatform.com/_next/static/css/0ad3bc1dcc778f81.css -->
| Do | Do not |
|---|---|
| Set the green mark on white, or the negative logo on a dark surface | Recolour the mark, or set it on the brand green |
| Use #00D372 for layouts and #00D672 only inside the logo file | Mix the two greens in one layout |
| Keep Pro's grey #313132, Step's pink #FF3E84 and Academy's violet #8C59FF for those products | Use a product colour on the Business account's material |
| Use Matter at 600 or 700 for headlines | Add another family; Oswald appears once and is not a brand face |

## Voice principles

<!-- weight: 0.75 | source: https://youngplatform.com/ · https://youngplatform.com/business/ -->
1. **Short and closed.** One idea per sentence and a full stop, "La disciplina batte il timing.": a reader can quote any line.
2. **The reader's goal first.** Second person, and the sentence starts from what the reader wants to build, "Investi per ciò che vuoi costruire.", before the product.
3. **The law's words where the law speaks.** "Cripto-attività" on the regulated pages and the disclaimers, "crypto" and "Bitcoin" in the product copy; every claim on yield carries its footnote.
4. **Proof by authorisation and count.** "Autorizzata MiCAR", "+2 milioni di persone", "+300 aziende e professionisti": the proof is checkable, never an adjective.
5. **Finance words for a company.** To a business the voice turns formal: liquidità, tesoreria, bilancio, rendimento, and the Account Manager as the person who answers.

## Checklist before publishing

1. **Conversation.** Would the author say this to a customer in a working session? If it reads too polished, rewrite it.
2. **Specificity.** Could this line appear unchanged in a competitor's post? If yes, it is not ours.
3. **Experience.** Does it require having built, sold or failed at something? If it could be written from reading alone, the voice is missing.
4. **Value.** Does it teach something new, raise trust, or make the reader want to send it to a peer?
5. **Numbers.** Are all the numbers real, and does the piece say where each one comes from?
6. **Cold read.** Read it as a stranger would: ask a third party, or an LLM told to read it cold, then read it aloud.
7. **AI patterns.** Does it sound like AI? Readers spot the patterns, such as "X isn't just Y, it's Z" or "The hard truth".
8. **Terminology.** Are the terms the ones of the messaging and the positioning, or has the piece drifted into generic language?

**This page is read from the public site.** Put the brand book, the press kit or the logo files in `09-sources/raw/` and ask the brain to process them: `ingest` rewrites this page from them.

## Related documents

- [[01-foundations/04-narrative/messaging.md]], what the company says; this page decides how it looks and sounds
- [[01-foundations/04-narrative/positioning.md]], the position every piece holds
- [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]], what each author writes about in their own name
- [[.claude/rules/banned-formulas.md]], the phrases no page and no post uses
