---
status: emergent
scope: company
description: "The chain from a seed to a measured post"
last-reviewed: 2026-09-11
tags: [sops, post]
related: []
---

# content-chain, from a seed to a measured post

> The conductor, not the orchestra. It orders the SKILLS and carries zero logic. The pillars, the formats, the hook templates, the funnel and the voice each live in one page and are opened by the stop that needs them, never restated here.

**This chain is composed from its four skills rather than ported from a predecessor**, so every stop below names a skill and the knowledge it opens, and nothing in it restates an older conductor.

**The flow was walked before this file existed**, which is what [[.claude/rules/sop-format.md]] section 2 asks of every SOP, and the evidence of a walk is the published posts under `12-workspace/01-workstreams/content/02-artifacts/posts/`, one file per post, month by month.

## 1. Entry contract

**Anything that could become a post.** A seed extracted from a conversation and sitting in `12-workspace/05-inbox/{YYYY-MM}-seeds.md`, a raw idea, an underrepresented pillar the performance register surfaces, a reactive impulse on something that happened today.

The seed is the entry the other chains feed. [[.claude/sops/deal-chain.md]] produces them at its stop 2, and [[.claude/sops/productivity-chain.md]] produces them at its stop 1, out of the `content-seeds` note on the phone.

**`update/seed` is the stop that receives both**, and it belongs to THIS chain rather than to the one that feeds it: a task becomes a skill when a second caller exists, and the seed write has two.

## 2. The stops

| # | Skill | Produces, and where it lands | Skip condition |
|---|---|---|---|
| 1 | `content-plan` | the plan: topic, pillar, subtopic, format, persona, angle, hook direction | a reactive post written straight to the hook. The skip is a recorded decision, and a week of them is a signal about the plan rather than about the posts |
| 2 | `write/hook` | three to five hooks, three lines each, labelled by pattern, with a recommendation | the hook is already written and holds. It is also invokable alone, outside this chain, which does not make it a flow |
| 3 | `write/post` | ONE file at `12-workspace/01-workstreams/content/02-artifacts/posts/{YYYY-MM}/`, `status: draft` then `scheduled` | none. A post that skips this stop is not a post this chain produced |
| 3b | `design` | the visual of the post, poster, gif or motion, at `12-workspace/01-workstreams/content/02-artifacts/visuals/{slug}/` | the post ships as text alone |
| 4 | the operator publishes | the post, live on the channel | outside the chain by construction. No skill publishes |
| 5 | `post-performance-track` | `status: published`, the reasoning and the back-and-forth split out to `03-learning/content-deltas/`, the metric rows to `12-workspace/03-learning/content-performance/`, and any recurring edit NAMED for `distil/voice` rather than promoted here | the post is not published yet. It runs on a recurring review, never once per post |

**The queue is a grep and not a file.** `status: scheduled` answers what is programmed, and it cannot drift because it is not a second copy of the truth. A queue file is a roster that sits empty while the drafts pile up beside it, which is why the `post` family of [[.claude/rules/knowledge-format.md]] section 3 has none.

**A post is ONE file from the first draft to publication.** The lifecycle is a FIELD and not a folder, declared in `12-workspace/01-workstreams/content/README.md`, and this chain does not move the file between stops 3 and 5.

**Two axes decide what is a stop, and conflating them is what makes `distil/voice` look like stop 6.** Whether stop 5 takes a handoff from stop 3 is the right question and has a two-part answer.

| | Does the ARTIFACT flow from the stop before it? | Does it run once per artifact, or on a cadence? |
|---|---|---|
| `write/post` to `post-performance-track` | **yes.** The post file stop 3 wrote is `inputs.required` on stop 5, which opens it and flips its `status` | **cadence.** The recurring review over a batch, never once per post, which the skip condition already said |
| `distil/voice` | **no.** Its input is the accumulated `content-deltas/`, and no stop hands those over. It reads what many posts left behind | cadence |

**The handoff axis decides membership, the timing axis does not.** A stop is a stop because the artifact reaches it, whatever the clock. So `post-performance-track` is stop 5 and batched, and `distil/voice` is outside the numbered stops because nothing hands it anything.

**The vocabulary lives in the rule**, [[.claude/rules/sop-format.md]] section 3 item 2, and the table above is its worked case rather than a second definition.

### Beside the stops

- `post-ideas`, upstream: the ideas the operator picks land as seeds in `12-workspace/05-inbox/{YYYY-MM}-seeds.md`, the entry of stop 1.
- `newsletter`, on a cadence after stop 5: an issue or a nurture sequence from the posts already published.

## 3. This is the only one of the three chains that CLOSES

Stop 5 writes back into three of the four inputs of stop 1: the seeds it consumed, the performance register that says which pillar is underweight, and the hooks that landed, named in its report for the operator to add as template rows to the hooks page that governs stop 2. The fourth, the voice file that governs stops 2 and 3, is written by [[.claude/skills/distil/SKILL.md]] on the cadence in `12-workspace/RHYTHM.md`, and stop 5 hands it the edits that recurred. Stop 1 opens all four on its first step. The loop is real and it turns on every review.

**`distil/voice` closes the loop and it is NOT a stop of this chain, which is a distinction worth keeping sharp.** A stop takes a handoff for THIS artifact from the stop before it. `distil/voice` takes no handoff: it reads the accumulated `content-deltas/` across many posts and asks what recurs, which is a question no single post can answer. It is named here because section 3 claims this chain closes, and that claim depends on a skill outside the numbered stops. A reader who could not see that would read the closure as complete and be wrong about which file gets written by what.

**Why it closes and the other two do not.** The feedback arrives per artifact and within days, and there are enough artifacts for a pattern to be a pattern. A deal produces one data point every few months, which is why [[.claude/sops/deal-chain.md]] carries a terminal stop that deliberately refuses to close on n=1.

## 4. Stop rules

The three rules are in [[.claude/rules/sop-format.md]] section 4 and are not restated. What is specific to this chain:

- **The cheap check first is stop 1**, and its kill is a reframe rather than a stop: a topic that does not survive the persona, pillar and format triple is rewritten or shelved before anybody drafts 400 words of it.
- **Persist immediately is the `status` field.** The file exists from the first draft and its state is written on it, so a chain interrupted anywhere leaves a file somebody can find with a grep.
- **The publish is a human act and stop 5 verifies it happened**, rather than assuming it from the scheduled date. The published text is the source of truth, and the difference between it and the scheduled draft is voice signal.

## 5. Exits

| Exit | What happens |
|---|---|
| **Published and measured** | stop 5 runs at the next review, the loop turns, the post is immutable from that moment |
| **Shelved at stop 1** | the topic is recorded as reframed or dropped, so the same idea does not arrive twice looking new |
| **Written and never published** | the file keeps `status: draft` or `scheduled`. Nothing cleans it up, because a draft that ages is itself a signal |

## 6. Audit trail

Per run: which stops fired, which were skipped and why, which documents were opened, the pillar and format the plan chose and whether the draft kept them, and at stop 5 the two-phase voice delta with both baselines named. The baseline is the FIRST complete proposal, never the last draft before publishing, and the reason is on the desk contract.

## References

- The contract this file obeys: [[.claude/rules/sop-format.md]]
- The department that governs the craft: [[02-wiki/02-demand-generation/README.md]]
- The bench that holds the posts and the voice: `12-workspace/01-workstreams/content/README.md`
- Where the numbers land: [[10-data/CLAUDE.md]]
