---
status: canonical
scope: company
description: "Where company memory rests when it leaves the cap"
last-reviewed: 2026-09-11
tags: [memory, navigation]
related: []
marker: ARCHIVED
---

# archive, company memory that left the cap

[[07-memory/MEMORY.md]] is capped by contract so it stays readable at every session start. When a section passes its cap the OLDEST rows move here, cross-linked, and nothing is ever deleted.

| Section | Cap | Lands in |
|---|---|---|
| Open strategic questions | 12 | `questions-archive.md` |
| Decisions log | 20 | [[07-memory/archive/decisions-archive.md]] |
| Recent learnings | 30 | [[07-memory/archive/learnings-archive.md]] |

## The rules

1. **Move, never delete.** A row that left the cap is still true, and a question that was answered is still the record of how it was answered.
2. **The cross-link ships in the same bundle.** The live section keeps one line pointing here, so nobody has to know this folder exists to find what left it.
3. **A file here is append-only.** Rows arrive at the bottom carrying the date they left the live page.
4. **This is not where superseded pages go.** A page that a newer version replaced is marked `status: superseded` and stays beside its replacement. This folder holds ROWS that aged out of a capped list, which is a different thing.

**This folder starts empty.** The first file is created by the first section that reaches its cap.
