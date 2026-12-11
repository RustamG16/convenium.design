# 01 — Reference study

Written before any stack or design decision whenever the brief or the owner names a reference (a site, a page, an
earlier project) and on every new brand, site, page or redesign. If no reference was named, this study chooses two
best-in-class references and says why. `verify.py --project` checks the headings, the screenshots and the stack
decision. Agent: `visual-analyst` (captures with a script; the director saves files when the agent is read-only).

## From the reference library

Start here, before the web. List the entries of `library/references/references.json` whose `serves` matches this
request's reference types (`library/registry/WORK-TYPES.md`), what each one is used for, and which fresh references
this study adds. Every fresh reference is written back into the library (entry, page, one to three 1440 px shots).
If the work type is listed under `gaps`, say so here: this study must add references for it.

| Library entry or new | Id | Used for | Written back |
|---|---|---|---|
| library | | | n/a |
| new | | | yes: `library/references/entries/<id>.md` |

## References

| Slug | Name | URL | Local path | Owner's own project |
|---|---|---|---|---|
| | | | | yes / no |

## Screenshots

`.olympus/reference/<slug>--390.png` and `.olympus/reference/<slug>--1440.png` for every reference, first viewport
plus one full-page capture each. List each file and what it shows.

## Stack and dependencies

From `package.json`, the build config and the page itself: framework, build tool, language, animation libraries,
smooth scroll, 3D, data/maps, fonts, icon and asset libraries. Versions where visible.

## Components

Every distinct UI component type in the reference (navigation, cards, tabs, sliders, calculators, maps, charts,
tickers, forms, dialogs…), with where it appears.

## Motion

Per section: trigger (load, scroll, hover), what moves, duration and easing, scroll-scrub or timeline, smooth scroll,
reduced-motion handling.

## 3D and signature elements

3D models (GLB/GLTF), canvas/WebGL scenes, mascots, illustration systems, video. What makes the reference memorable.

## Data displays

Numbers shown as UI: counters, charts, maps, calculators, comparison tables, timelines.

## Stack decision

Reference stack: <framework, build, animation, 3D>
Chosen stack: <framework, build, animation, 3D>
Reuses the reference setup: yes / no  (when the reference is the owner's own project, the default is yes)
Keeps the default stack: yes / no  (the `default_stack` of the work-types row; starter `library/starters/cinematic-site`)

The comparison, one line per layer (framework, styling, motion, smooth scroll, 3D, data, assets): same / different and
why.

### Justification against the reference

Required when the chosen stack is static HTML / vanilla JS / no framework, when the default stack of the work-types
row is not kept, or when the owner's own setup is not reused: at least 300 characters on what the reference's stack does that the chosen one cannot, and why that loss is
acceptable for this brief. "For simplicity" is not a justification: simplicity is a rule for running the work, not
for the product.
