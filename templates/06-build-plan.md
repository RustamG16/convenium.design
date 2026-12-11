# [Project] — [direction name]

**This document is the design, not a task list.** It is written before implementation and it
is the thing the build is made from. If someone read only this file they should be able to
picture the finished page.

Write it in plan mode where the host has one, then implement from it in a fresh session. A
build that starts from a complete design document beats one that discovers the design while
typing, and the whole conversation that produced the plan is dead weight during the build.

## Outcome

One paragraph: what is being built, for whom, and what the visitor should feel. Then the
primary action, and the secondary action if there is one.

State the direction policy explicitly. If the brief granted full creative freedom or refused
alternatives, say so here — it becomes an acceptance criterion at the bottom of this file.

## Creative system

The part most build plans skip, and the part that decides whether the result is any good.

- **Art direction:** the world in one line. Name what it is *not*, too.
- **Palette:** every colour with its hex and its role. Which one is ambient, which are events.
- **Type:** display face and why, text face and why, and anything confined to metadata. The
  hero size **as a number**, checked against the chosen doctrine's `--display-max`.
- **Material:** texture, light, edges, depth. What the surfaces are made of.
- **Composition:** the grid, where type sits relative to media, what bleeds and what is
  contained, and the one rule that keeps it coherent.

## First viewport at 390 px

Compose this before any desktop layout; every section below derives from it. State it as numbers at 390 x 844:
what is visible without scrolling, the headline size in px, the body size in px (16 or more), the side margin in
px, the smallest tap target (44 px floor), the input font size (16 px floor), and how safe areas are handled
(`viewport-fit=cover` plus `env(safe-area-inset-*)`). Then two lines that Gate M reads back from the built page:

Navigation pattern: one of bottom-tab-bar, hamburger-drawer, top-bar-links, segmented-tabs, none-single-screen
Primary action: its label and where it sits (lower 60% of the screen or a fixed bottom bar), or `none` with the reason

The build sets the first as `data-nav-pattern` on `<html>` and marks the second with `data-primary-action`.
Close with what changes at 320 px and at 430 px.

## Asset libraries

Open-source libraries come first for images, SVG, icons, video, 3D and UI elements; generation only fills gaps (Gate
S). One row per library the build will use. `Detect` is the string Gate G looks for in the build's evidence file
(`package.json`, a vendored file, an import), so a planned library that never reached the page fails the gate.

| Library | Use | Licence | Detect |
|---|---|---|---|
| three.js | hero 3D object (GLB) | MIT, checked <date> | three |
| Lucide | interface icons | ISC, checked <date> | lucide |

## Page sequence and media map

The design of every section, not its copy. One `###` heading per page, one `#### <n>. <section>` entry per section.
**Every `####` entry carries all six lines below**; `verify.py --project` fails a section that lacks one. Long copy,
prices and legal text live in a separate copy deck (`06-copy.md`) that this file references; a build plan that is
mostly copy specifies nothing the build can be judged by.

### Page: [name] (`[route]`)

#### 1. [Section name] — [height at 390 / at 1440]

- Components: the UI components on screen (e.g. sticky nav, segmented tabs, price slider, stat counters, card rail)
- Data as UI: which numbers or facts are shown as a chart, counter, map, table or calculator, and with what component
- Motion: trigger (load / scroll position / hover); what moves; duration and easing in ms; reduced-motion state
- Imagery/3D/video: exact files or library assets (`exact-filename.webp`, GLB from the asset-library table), placement
- Colour field: the ground and accent of this section from the palette; light or dark; how it differs from neighbours
- Copy: what the words have to do, and the copy-deck anchor; note anything that must not be invented

Repeat per section. Then:

- **Unused assets:** name them and say why. An asset dropped for a stated reason is a
  decision; an asset silently unused is an oversight.

## Motion and interaction choreography

- Which library, and the specific job each one earns its place with.
- Every scroll-linked or timed sequence, named, with what moves and what it hands off to.
- Hover, focus and cursor behaviour, with their bounds.
- What is disabled for touch, keyboard and reduced motion — and what the static end state is.

## Implementation notes

Stack (as decided in `01-reference-study.md` § Stack decision, with the comparison), dependencies, asset pipeline,
token strategy, loading strategy. Short. The creative
system above is the part that needs the words.

## Responsive behavior

Per breakpoint, what changes — not "it stacks". If the client fixed a single target viewport,
say so and state what degradation is still required.

## Performance guardrails

LCP, INP, frame budget, payload ceiling. Mark each as a target or a measurement; do not let a
guardrail read as a result.

## Build order

Numbered. Static hierarchy verified in a browser before any motion. Motion after the layout
is stable. Verification last, bounded.

## Acceptance criteria

What must be true for this to be done. Include the direction policy from Outcome, the media
map's completeness, the primary action's reachability, and the accessibility and motion
guarantees. Write them so someone else could check them.

## Research basis

Live URLs for anything claimed as current practice, a platform behaviour, or a trend. If the
brief asked for what is current, this section is not optional — and it is the only place the
plan is allowed to cite something it did not measure itself.
