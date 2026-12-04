---
status: emergent
scope: company
description: "Poster variant: the static image of a piece, at 2x"
last-reviewed: 2026-11-22
tags: [skills, post]
related: []
---

# poster, the piece as one image

Skill-private schema for `design`. Opened at stop 0 when the variant is `poster`, and it is the only variant file the run reads.

## The format

2160 x 2700 PNG: the 1080 x 1350 composition captured at device scale 2, so text set at 11 px stays sharp when the reader zooms.

## The storyboard, stop 5

The zones of the frame, top to bottom, in the order of the poster layout of [[02-wiki/02-demand-generation/01-context/04-content/visual-system.md]], each with what it carries. No seconds.

## The build, stop 6

The composition holds only its final state: no camera, no counters, no cover. Where a `motion` or `gif` piece already exists for the same claim, the poster is its frame at the moment the last element has landed and the camera is at full view, and that second is the one passed to the render script.

## The gate, stop 7

    bash .claude/skills/design/scripts/render.sh <piece-dir> <poster-second> poster

| Check | Pass |
|---|---|
| the engine's lint | 0 errors |
| the PNG | 2160 x 2700 |
| read at full size | no overlap, no clipped label, every count at its measured value |
| read at 390 px wide | the headline, the shape of the body and the footer read |
