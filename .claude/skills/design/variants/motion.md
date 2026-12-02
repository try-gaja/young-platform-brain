---
status: emergent
scope: company
description: "Motion variant: a vertical video that opens on its poster"
last-reviewed: 2026-11-22
tags: [skills, post]
related: []
---

# motion, the poster built in front of the reader

Skill-private schema for `design`. Opened at stop 0 when the variant is `motion`, and it is the only variant file the run reads.

## The format

1080 x 1350, 30 fps, 20 to 25 seconds, H.264, no audio. The composition is designed at 1080 x 1350 CSS pixels and the camera does the rest.

## The storyboard, stop 5

A table of beats, each with its seconds and what is on screen, in this order:

| Beat | Seconds | Rule |
|---|---|---|
| cover | 0 to 0.7 | the finished poster, held: the feed shows the first frame before the video plays |
| landing | 0.7 to 1.6 | the camera lands on the headline, the rest of the cover dissolves over 0.45 s |
| title card | about 1 s | the headline alone, the ground extended above the poster so it sits mid-frame |
| build | the bulk | each zone at 1.5 to 1.8 times, in reading order, counters running from zero |
| pull out | about 1.5 s | back to the full poster, the footer last |
| hold | 2 to 4 s | the full poster, flow on the lines, nothing new arriving |

The last frame and the first are the same poster, so the loop closes.

## The build, stop 6

Each rule below fixed a defect seen on a render:

- **One `view(x, y, w)` function places the camera**: scale `1080 / w`, the frame kept inside the poster, a lower bound above it only for the title card. The camera is the only thing that zooms.
- **`gsap.config({ force3D: false })`**, or text zoomed by the camera is rasterised small and blurs.
- **The ground runs 700 px above the poster**, so the title card has sky above it and a 4:5 frame zoomed on a wide headline is never two thirds empty.
- **A card zoomed before the cards under it exist shows one card over blank ground**: every card arrives first as a frame with its name, and fills in at its beat.
- **Every geometry is measured once, before the first tween**, wires included, and each wire's points are sampled into an array. Callbacks read the arrays and never the DOM.
- **One clock drives every dot**: a single tween over the whole duration, each dot placed from its wire's points and its own offset. Deterministic at any seek, so a re-render after a counted change is safe.
- **Counters and typing are proxy tweens** whose update writes text, starting from zero.
- **The opening is added last**: every beat is written from 0, then `tl.shiftChildren(T0)` moves them all, then the cover hold, the landing and the dissolve go in front.
- Fonts by `@font-face` from `assets/`, no `<br>` in text, the root `data-duration` equal to the end of the last beat, an `img` of `assets/cover.png` over the first beats.

## The gate, stop 7

    bash .claude/skills/design/scripts/render.sh <piece-dir> <poster-second> motion

The script copies the poster over `assets/cover.png` before the render, so the video opens on the current version and never on the last one.

| Check | Pass |
|---|---|
| the engine's lint | 0 errors |
| a snapshot per beat | read by eye: no text cut by the frame, no overlap, no empty half |
| the probe | 1080 x 1350, 30/1, the frame count of the duration |
| frames pulled from the MP4 | the same as the snapshots at the same seconds |
| first frame against last | the same poster, PSNR above 30 dB |
