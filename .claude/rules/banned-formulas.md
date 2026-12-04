---
status: canonical
scope: company
description: "Anti-slop lint list: banned formulas and phrases"
last-reviewed: 2026-09-14
tags: [rules, voice, lint]
related: []   # maintained by lint
paths: ["01-foundations/**", "02-wiki/**", "03-entities/**", "05-projects/**", "06-learning/**", "07-memory/**", "12-workspace/**"]
---

# banned-formulas.md, the anti-slop check

ATTACHMENT of [[.claude/rules/knowledge-format.md]], not a foundation: the payload `brain-lint` runs on generated copy and the list a writing skill loads before drafting. A line that could appear unchanged in any GTM agency post, sales consultant content or AI output does not belong: be specific, grounded, show consequence.

## 1. How the check runs

| Rule | Scope | Enforced by |
|---|---|---|
| Pass A regex and pass B phrase match (case-insensitive, whole word) run in `brain-lint`. Pass C, judgment, runs in the writing skill before handoff | generated copy | `banned-formulas` (check 18), writing skills |
| `fail` does not ship. `flag` = review in context, one instance can be fine | hits | check 18 |
| Accumulation flattens copy, a single element does not: over 2 flagged sentences in a piece = revise to 1 or 0. One pattern 3 times across the last 3 pieces = a habit | pieces | check 18 |
| Scope = `paths:`. R13, the em-dash, is repo-wide and restated here | copy | check 18, `em-dash` |
| Only OUR copy: blockquote lines and inline quotes of four or more words are masked. Our prose on the same line and short scare quotes stay checked | quotations | check 18 masking |

## 2. Pass A, regex checks

    id   name                   regex                                                                severity
    R1   not-x-but-y            \bnot (just |only )?[^,.]{2,40}, but\b                               fail
    R2   not-about-x            \bit'?s not about\b[^.]{0,60}\bit'?s about\b                         fail
    R3   most-opener            \b(most|almost every|nobody|everyone|few) (people|companies|          fail
                                founders|teams|reps|leaders|orgs|businesses|marketers|sellers)\b
    R4   its-actually           \bit'?s actually\b                                                   fail
    R5   not-only-but           \bnot only\b[^.]{0,80}\bbut\b                                        fail
    R6   staccato-verbs         (?m)^([A-Z][a-z]+)\. ([A-Z][a-z]+)\. ([A-Z][a-z]+)\.                 flag
    R7   triple-beat            (?m)^(The [A-Za-z]+\. ){2}The [A-Za-z]+\.                            flag
    R8   narrating-participle   ,\s+(highlighting|underscoring|reflecting|emphasizing|                fail
                                showcasing|symbolizing|illustrating|demonstrating|signaling)\b
    R9   participle-pileup      ,\s+\w+ing\b[^.]*,\s+\w+ing\b[^.]*,\s+\w+ing\b                       flag
    R10  false-range            \bfrom \w+ to \w+\b                                                  flag
    R11  conjunction-opener     (?m)^(And|But)\b                                                     flag, max 1
    R12  standalone-because     (?m)^Because\b[^.]*\.                                                flag
    R13  em-dash                [—–]                                                                 fail
    R14  ai-vocab-core          \b(delve|delves|delving|tapestry|interplay|intricacies|nuanced?|      fail
                                multifaceted|paradigm|synergy|pivotal|crucial|vibrant|intricate|
                                profound|compelling|poignant|evocative|palpable|robust|holistic|
                                cutting-edge|game-changing|transformative|seamlessly|effortlessly|
                                foster|fostering|garner|garnered|underscore|spearhead)\b
    R15  filler-transition      \b(here'?s the thing|the truth is|spoiler alert|plot twist|           fail
                                let that sink in|read that again|hot take|unpopular opinion)\b
    R16  engagement-bait        \b(agree or disagree|am I wrong|tag someone|drop a|                   fail
                                share if this resonated|I said what I said)\b

| id | Fix |
|---|---|
| R1 | A hedge: name the thing. Ex: *"Not a pipeline problem, but a systems problem."* |
| R2 | The second clause inflates the first: state the point |
| R3 | HIGHEST PRIORITY. A *"Most"* opener hides the negation reframe (*"we are the few who don't"*), banned anywhere in a hook or setup: describe what happens. Ex: *"Most companies treat AI as a productivity tool."* |
| R4 | The R1 pivot dressed as revelation: commit to Y. Ex: *"AI looks like a democratizer. It's actually an amplifier."* |
| R5 | State directly or cut |
| R6 | Artificial pacing: write real sentences. Ex: *"Build. Test. Scale."* |
| R7 | Seriousness by structure instead of content, the commonest AI tell in short-form B2B. Ex: *"The data. The workflows. The results."* |
| R8 | The narrator explains the action: delete it. Ex: *"We rebuilt their CRM from scratch, highlighting the importance of clean data."* |
| R9 | Max 2 in a row. Ex: *"We audited their CRM, identifying 40 broken fields."* |
| R10 | The endpoints must share one measurable scale: name a middle ground or cut. Ex: *"From strategy to execution to compound growth."* |
| R11 | 1 per piece max |
| R12 | Fake intimacy: fold into the previous sentence or show the reason. Ex: *"Because automation without foundation is just faster failure."* |
| R13 | Comma or period. Repo-wide |
| R14 | HIGHEST PRIORITY. Training-data defaults that sound important. Ex: *"We leveraged signal intelligence"* becomes *"We used buying signals to prioritize accounts."* |
| R15 | Deliver the surprise, never announce it |
| R16 | Earn the engagement, never ask for it |

## 3. Pass B, phrase clusters (verbatim payload)

Matched literally, case-insensitive, whole word. 3.1 is `fail`, the rest `flag` under the accumulation threshold.

### 3.1 AI vocabulary cluster (HIGHEST PRIORITY)

- **Abstract nouns**: tapestry, landscape (figurative), interplay, intricacies, nuance/nuanced, multifaceted, dynamics, paradigm, synergy, ecosystem (filler)
- **Verbs**: delve/delves/delving, foster/fostering, garner/garnered, underscore, showcase, highlight (narrator), emphasize, navigate (emotions/challenges), unpack (ideas), leverage, harness, spearhead, streamline (unless specific technical action)
- **Adjectives**: pivotal, crucial, vital, vibrant, intricate, multifaceted, profound, compelling, poignant, evocative, palpable, robust, holistic, cutting-edge, game-changing, transformative
- **Adverbs**: seemingly, arguably, notably, importantly, ultimately, fundamentally, inherently, undeniably, understandably, seamlessly, effortlessly

### 3.2 Promotional and brochure language

nestled (unless literal), in the heart of, boasts, stunning, breathtaking, rich tapestry of, vibrant culture/community, bustling, state-of-the-art, best-in-class, world-class, next-level, unlock [potential/growth], empower [teams/founders], supercharge, turbocharge, skyrocket

Corrective: *"supercharged their pipeline"* becomes *"Reply rates went from 2% to 11% in 60 days."*

### 3.3 Legacy and importance puffery

stands as a testament to, serves as a reminder of, a testament to, enduring legacy, indelible mark, deeply rooted, steadfast dedication, plays a vital role, of paramount importance, cannot be overstated, at the end of the day, when all is said and done, make no mistake, the bottom line is

Corrective: importance through consequence, not declaration.

### 3.4 Vague intensity markers

raw (emotion descriptor), visceral, primal, bone-deep, game-changing, groundbreaking, revolutionary, disruptive (unless market disruption with evidence), mind-blowing, eye-opening, jaw-dropping

Rule: name the specific change.

### 3.5 Hollow process language

deep dive (verb), circle back, move the needle, low-hanging fruit, table stakes, double down on, at the end of the day, the reality is, here's the thing, let me be honest, hot take, unpopular opinion (when followed by a popular opinion), stop me if you've heard this one

Rule: state the claim. A contrarian one is recognized without the label.

### 3.6 Filler transitions

here's the thing, here's what most people miss, here's what nobody talks about, the truth is, spoiler alert, plot twist, let that sink in, read that again, I'll wait, think about that for a second, but here's where it gets interesting

### 3.7 Engagement bait closers

Agree or disagree?, What do you think? (generic), Am I wrong?, Drop a [emoji] if you agree, Tag someone, Share if this resonated, This might ruffle some feathers, I said what I said, Comment [generic word] below

### 3.8 LinkedIn cliche cluster

I'm excited to announce, thrilled to share, humbled and grateful, beyond grateful, it's been a journey, the grind never stops, build in public (as label without actual transparency), 10x [anything], level up, crushing it, killing it, let's go, lessons learned (header), fail fast, move fast and break things, growth mindset (as label)

Rule: AI content watermarks.

### 3.9 Competence performance

surgical precision, with practiced ease, seamless/seamlessly, effortless/effortlessly, flawless execution, well-oiled machine, like clockwork, fine-tuned, battle-tested (unless actual test with documented results)

Rule: show the action, not the competence label.

### 3.10 Metaphor defaults

pipeline (figurative outside sales), north star (unless the OKR artifact in [[10-data/objectives.md]]), flywheel (unless documented compounding mechanism), playbook (unless actual document), stack (vague), muscle, fuel, engine (allowed only for specific product architecture), silver bullet, secret sauce, the missing piece

Rule: write the operational instruction, not the metaphor.

## 4. Pass C, judgment checks (not machine-checkable)

| Check | Test |
|---|---|
| Superficial analysis as narration | A clause that only explains the previous one: delete it |
| Misapplied epic tone | Heightened language on a minor point: scale down. Ex: *"And in that moment, everything about their pipeline changed."* |
| Faux-intellectual aphorism | Could a founder disagree from experience? Yes = a claim, no = decoration. Ex: *"Growth is not a destination. It is a discipline."* |
| Echo-line poetics | Does the second parallel sentence change the reader's mind or only amplify? Ex: *"They didn't need more leads. They needed better systems."* |
| False range, scale check | Confirm the R10 endpoints share one measurable scale before clearing it |

## 5. Voice weighting

| Voice | Register | Most dangerous |
|---|---|---|
| The operator | operator energy, precision over eloquence, controlled, stoic | AI vocab clusters (erase technical specificity), faux-intellectual aphorisms (undermine systems thinking), promotional inflation (contradicts *"show the work"*) |
| The seller | practitioner energy, commercial, narrative, sharp | LinkedIn cliche clusters (erase directness), engagement bait (contradicts *"earn it"*), hollow process language (undermines deal-level specificity) |

## 6. Final tests

| Test | Question |
|---|---|
| Specificity | Could a line appear unchanged in another founder's post? Then it is not specific enough |
| Interchangeability | Could any GTM agency, sales consultant or AI assistant have written it? Then it is wrong |
| Density | Read aloud: more than 2 banned patterns in one piece = revise to 1 or 0 |
| Voice | Would the operator or the seller say it in a discovery call without it feeling performed? |
