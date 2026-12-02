---
status: canonical
scope: company
description: "Contract of sources: three evidence regimes"
last-reviewed: 2026-09-11
tags: [sources, contract]
related: []
marker: CANONICAL
---

# 09-sources, the evidence

Accumulated evidence. Compiled knowledge (foundations, wiki) is NAVIGATED; this folder is SEARCHED. That difference is why it is one place and not three.

    call-summaries/   cell-aware summaries of calls, one cell per type and subcase. The
                      raw recording stays in the notetaker, never copied here
    research/         studies, external sources, deep-dives. Dated in the name
    raw/              immutable sources not yet read. The agent READS, never writes
    raw/processed/    the same, once read. The receipt is processing-log.md

## Rules

- Everything here is dated in the name: it accumulates, it is not edited.
- **Two exceptions, and they are named**: [[09-sources/research/register.md]] and [[09-sources/raw/processing-log.md]] are EDITED rather than dated, because both are catalogues that grow a row at a time rather than evidence that accumulates. Same shape as `11-code/library.md`. Any other file here carries a date.
- **`raw/` has two states and the folder says which.** A file sitting at the root of `raw/` has landed and has not been read; a file in `raw/processed/` has been read and [[09-sources/raw/processing-log.md]] carries the row saying what it produced. The move and the row ship in the same bundle. Without the second state nothing says whether a source has been read, and an unread file is indistinguishable from one already mined. The log itself lives one level up because `.claude/hooks/file-protection.sh` refuses every write into `raw/`, which is the immutability contract holding.
- A fact extracted from here into a foundation carries `source:` pointing back. Every durable claim can be walked back to its evidence.
- `raw/` is read-only by contract. Anything derived from it is written elsewhere.
- Nothing here steers behavior on its own. Evidence becomes doctrine only through `06-learning/` and the inbox.

## How a call summary is filed

    call-summaries/{YYYY-MM}/YYYY-MM-DD-{type}-{slug}.md

**The month folders, and nothing else does.** The month is the only axis along which a file never moves: a prospect that signs would have to change a type folder, and a file that changes folder rewrites its own history. The type already rides in the name and in the frontmatter, so a third telling would be the drift that retired `domain`.

**The era is not geography here.** An era folder, `pre-pivot/` or any other, would freeze a date nobody has established: the line between eras moves until the foundations draw it, once `01-foundations/01-identity/` carries the origin story and the current positioning, and every later call would be filed against a judgment rather than against its month. Where the era IS said is the section below and the header of each file that predates it.

## How a call summary is named

The date and the type are already ruled: the date because summaries accumulate, the type because it rides in the name. The SLUG is what drifts without a rule: a recurring meeting takes several slugs, and a series in parts flips its word order halfway through.

**The slug names the SUBJECT, never the occurrence.**

1. **A call with an outsider: the slug IS the entity slug** (`acme`, `jane-doe`), plus at most one word for what the call was (`acme-demo`). This is what makes `ls` group a counterpart's whole history without opening anything.
2. **A recurring internal ritual: one stable slug per ritual** (`eod-sync`, `eow-sync`), never a variant per instance.
3. **Never a sequence counter when the date already separates the files.** `-2`, `-pt3`, `-batch1` are the date said twice, and the second telling turns false the day an earlier call surfaces. Two calls on the SAME day do need a discriminant, and that discriminant says what DIFFERED, never how many there were: `internal-testing-entities` and `internal-testing-channels`, not `batch1` and `batch2`.
4. **Subject first**, always. `acme-roadmap`, never `roadmap-acme`. It is what makes the folder sort and grep by subject.
5. **The slug never restates the type.** The name already carries it, and saying it twice is the drift that retired `domain`. Under `internal`, the slug is `testing`, so the file reads `{date}-internal-testing.md` rather than repeating the word.

Clauses 3 and 5 are regex, so `brain-lint` owns them. Clauses 1, 2 and 4 need a reader.

## Summaries from an earlier era

Summaries imported from before a change of offer or positioning are **read for what was said and when, never as current truth.** Every claim in them is recalibrated against the current foundations before it is reused. The evidence is sound, and what it is evidence of is the company in its earlier shape.

Each of those files repeats that in its own header, because a reader arrives at this folder by grep and not by browsing, and a note that only lives in the door is a note that reader never sees. **The date is the durable signal**: once `01-foundations/01-identity/` carries the origin story and the current positioning, the line between the two eras is readable from the foundations and needs no marker here. Until then this section is the marker, and it names the date range the imported files cover.

**An imported summary carries `schema-version: 1`**, and that key is what separates the era mechanically: `2` is what the cells of [[.claude/skills/process-call/SKILL.md]] produce. Paths written in backticks inside an imported body resolve against the workspace it came from, and they stay verbatim: rewriting a pointer inside immutable evidence to aim at a different file would be worse than leaving it honest, and none of them is a wiki-link, so none draws a dead edge.

## How an onboarding research file is shaped

    05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-{phase}.md

`{phase}` is `company`, `audience`, `competitors`, `narrative` or `voice`. One file per phase, written by that phase's research skill, `scout`, and read by `brain-fill`. The file lives in the onboarding project, and its row in `09-sources/research/register.md` points at it.

    ---
    status: emergent
    scope: company
    description: "{Company} {phase} evidence from {n} public sources"
    last-reviewed: {date}
    tags: [research, onboarding]
    related: []
    ---

    # {Company}, {phase} from public sources

    Fetched {date}, {n} sources.

    ## {target page path}
    - "{the company's words}" · said · {URL}
    - {a fact as shown} · observed · {URL}
    - "{a third party's words}" · reported · {URL}

    Not found: {section}, {section}

    ## Conflicts
    - {subject}: "{quote}" ({URL}) against "{quote}" ({URL})

    ## Outside the checklist
    - {what the surface said} · said|observed|reported · {URL} · {the page or phase it looks like it belongs to, or none}

    ## Sources
    | URL | Tool | Characters | Rendered |
    |---|---|---|---|

**said** is what the company, its founders or, for a competitor, that competitor state about themselves. **observed** is a fact displayed on a surface: a price, a founding year, a headcount on a company record. **reported** is what a third party states about the subject: a review site, a directory listing, an article. It is second hand, and `brain-fill` weighs it that way. Nothing else goes in: no reading, no summary, no hypothesis. Ground comments are written by `brain-fill` on the pages, never here.

**`## Outside the checklist` is where a surface's answer goes when no target page asked the question.** The research reads a site with a checklist in hand, so without this section a fact that fits no page of the current phase is read and dropped, and the next phase reads the same site again from zero. It holds what was seen and where it looks like it belongs, so a later phase, the step reports and the later tickets of the onboarding project find material instead of a second crawl. A phase that filled every target page still writes it, because a rich site always says more than eleven pages ask.
