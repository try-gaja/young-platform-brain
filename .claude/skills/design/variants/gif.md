---
status: emergent
scope: company
description: "GIF variant: the animated infographic, built in place"
last-reviewed: 2026-11-22
tags: [skills, post]
related: []
---

# gif, the poster built in place, then a loop

Skill-private schema for `design`. Opened at stop 0 when the variant is `gif`, and it is the only variant file the run reads.

## The format

1080 x 1350 GIF, 15 fps, under 5 MB. It builds in place by about 2.3 s, then loops for about 6 s. No camera: the composition is the 1080 x 1350 poster and nothing zooms.

## The storyboard, stop 5

A table of beats, each with its seconds and what is on screen, in this order:

| Beat | Seconds | Rule |
|---|---|---|
| first frame | 0 | the headline and the footer already on screen, so the feed never shows an empty frame |
| build | 0 to about 2.3 | the parts arrive in reading order, each over 0.4 s with ease-out and no bounce |
| loop | about 6 s after the build | only lines and counters move, gently, never blinking |

The GIF restarts on its first frame, so every play shows the build.

## The build, stop 6

The same composition as `poster`, built first as the static poster, then given the build and the loop of the motion rules of [[02-wiki/02-demand-generation/01-context/04-content/visual-system.md]]. Every motion in the loop repeats within the loop's length, so the restart has no seam. The root's `data-duration` is the end of the loop.

## The gate, stop 7

    bash .claude/skills/design/scripts/render.sh <piece-dir> <poster-second> gif

The script renders the MP4, then encodes the GIF from it with a palette pass, and encodes again with fewer colours while the file weighs over 5 MB.

| Check | Pass |
|---|---|
| the engine's lint | 0 errors |
| the probe on the GIF | 1080 x 1350, 15/1 |
| the file | under 5 MB |
| the first frame | the headline and the footer on screen |
| a filmstrip of the build and the loop | every part in place by about 2.3 s, no label over another, nothing jumps at the restart |
| read at full size and at 390 px wide | the headline, the shape of the body and the footer read at 390 px |
