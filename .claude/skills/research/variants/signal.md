---
status: emergent
scope: company
description: "Signal variant: is this trigger worth anything"
last-reviewed: 2026-11-22
tags: [skills, signals]
related: []
---

# signal, a trigger fired and it has to be weighed

Variant of [[.claude/skills/research/SKILL.md]], opened at stop 0 when a trigger fired on an account nobody works yet. It is the only variant file the run reads.

## What fired it

A trigger on an account nobody works yet: a hire, a round, a launch, a departure, a post, a stack change. The question in front of this run is whether it is worth a single further minute.

## This variant is allowed to answer no

Every other variant assumes the account is worth a reading and asks what the reading says. This one asks whether there is a reading to build, which is why its most frequent outcome is a STOP.

**The combination gate is the whole variant**, the Signal combinations section of [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]]: a signal anybody can buy is a commodity, and a VP hire alone is what every competitor running the same query also sees. What carries weight is two or more data points living in different systems that no single tool surfaces together.

So the run has one cheap job before anything else: **look for the second data point, in a different system from the first.** One router call, aimed at what the first signal implies under its pattern, one of the four of the Signal patterns section of the same page, and read where [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]] says that kind of signal is observed.

**Freshness is a gate here.** A signal older than the last touch on the account is not a reason to write, and a signal older than its own window is history. The run states the signal's date beside its verdict.

## What the reading must carry, stop 4

**A verdict, in one line, one of three.**

| Verdict | What it means | What happens |
|---|---|---|
| `combination` | a second data point exists in a different system | the run continues as `pre-outreach`, with both signals and their sources |
| `single` | the signal is real and alone | recorded on the entity and nothing else. It waits for a second one |
| `noise` | the signal does not survive verification, or says nothing about the role that buys | recorded as judged, so it does not resurface |

**Every signal is recorded with its pattern, its source, its date and the tool that found it**, whatever the verdict. A signal judged and forgotten arrives again next month.

## The home and the legs, stop 5

The entity page is the home, and no desk file is written on `single` or `noise`: a POV is not opened for a signal that earned nothing.

1. `history.md` through `sync` variant `entity`: the signal as a dated `[signal]` row with its pattern and its source, and the verdict.
2. On `combination` only, the run continues as `pre-outreach`, which owns the rest.
3. § State is touched only on `combination`.
4. `sync` variant `crm` off. A signal moves no field: `pre-outreach` recomputes the score on verified data.

## STOP records of this variant

- `STOP: single signal`: no second data point was found. The signal is recorded and the account is not opened. This is the expected outcome most of the time, and it is a result.
- `STOP: noise`: the signal does not survive verification.
- `STOP: stale signal`: the trigger predates the last touch on the account.

## References

- The signal patterns and the signal combinations: [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]]
- The signals by family, and how each is observed: [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]]
- The variant that runs when the combination holds: [[.claude/skills/research/variants/pre-outreach.md]]
