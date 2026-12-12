# Techniques that separate award-level sites from templates

Nineteen checkable techniques, observed on 2026-12-11 in real Chrome (GPU on, wheel-scrolled) on the entries in
`references.json`. Each line names where it was seen. Entries cite these ids in their `techniques` list;
`verify.py` checks every cited id exists here. A technique is something to learn and re-express; the entries are never
copied.

## T01 Pinned, scrubbed hero

The hero is pinned for 250 to 400 vh while a GSAP timeline scrubs with scroll (`pin: true`, `scrub` 0.5 to 1,
`anticipatePin`). Seen: white-desert (pin spacers of 900 and 9450 px), huxley-saga, monet-100 (camera scrub),
visapanda-hero-preview (3.8 viewports, scrub 0.8).

## T02 One continuous 3D scene driven by scroll

A single scene whose camera moves with scroll progress, rather than separate 3D blocks per section. Seen: monet-100,
continuance, visapanda-hero-preview (one R3F scene through four chapters).

## T03 Split-character headline reveal

Headline split into characters or lines, each masked (`overflow: hidden`) and revealed from y 110% to 0 with a stagger
of 0.02 to 0.04 s. Seen: monument (154 split nodes), huxley-saga (188), continuance (104), white-desert (20),
visapanda-hero-preview (SplitText chars with mask).

## T04 Oversized display type

Display headline at 180 to 320 px on desktop (12 to 22 vw), one family, line height 0.85 to 1.0, tight tracking, often
bleeding past the viewport edge. Seen: white-desert (256 to 320 px), monument (180 to 193 px), continuance (188 px).

## T05 Classical serif or capitals at size, quiet sans for UI

A light high-contrast serif or classical capitals used huge, with a restrained sans at 12 to 16 px for interface text;
two families only. Seen: monet-100 (Quelia with Manrope), white-desert (Cardinal Classic with Oswald and Inter Tight),
visapanda-hero-preview (Gambetta with Manrope).

## T06 Wide-tracked micro labels

Small caps or mono labels at +0.1 to +0.25 em for eyebrows, coordinates and indices. Seen: huxley-saga, continuance
(HUD mono), visapanda-hero-preview (chapter index, JetBrains Mono).

## T07 Lenis smooth scroll synced to GSAP

Lenis (lerp about 0.1) driven from the GSAP ticker, native scroll under reduced motion. Seen: white-desert,
huxley-saga, monument, rayda-home, visapanda-hero-preview.

## T08 Desktop-only custom cursor

Only under `(hover: hover) and (pointer: fine)`: a dot, or a context label (PAUSE, ENTER, VIEW) that morphs over media
and links. Seen: monet-100 (`cursor: none`), monument (PAUSE disc), white-desert (orange dot), continuance,
visapanda-hero-preview.

## T09 Preloader that is the intro

Under 1.5 s to the first meaningful frame, then a deliberate reveal or Enter; never a bare spinner; skipped on a repeat
visit. Seen: continuance (834 ms), huxley-saga (1.5 s), monet-100 (ENTER circle), rayda-home (repeat skip),
visapanda-hero-preview (seal disc into headline reveal).

## T10 Shape- or clip-path-led transitions

Section changes by a wedge, an inset mask opening or media scaling to full screen, not by fades. Seen: monument
(skewed wedge), huxley-saga (inset media scaling), rayda-home (`clip-path: inset()` film reveal),
visapanda-hero-preview (rounded inset window onto the mascot video).

## T11 Exposed structure as decoration

Hairline grid columns, a vertical rail with logo and "scroll for more", frame borders, index numerals. Seen:
white-desert, monument, huxley-saga, visapanda-hero-preview (rails and hairline).

## T12 Two to three colours, one accent for state

A strict palette; the accent marks only cursor, active state, button and one big shape; full-bleed colour or video
grounds; no gradient text. Seen: all external entries.

## T13 Heavy media with care

Draco-compressed GLB, video poster and `preload`, lazy canvases, device pixel ratio capped at 1.5 to 2, one WebGL
context, a still or video fallback on phones and under reduced motion. Seen: continuance (a full 3D world in 3.4 MB),
white-desert (video instead of 3D, 7.8 MB), monet-100 (14.5 MB, the cautionary case), monument (31 MB, too heavy).

## T14 Data as designed objects

Oversized numerals, bars with true ratios, step diagrams, a sticky summary card with live totals. Seen: rayda-offer
(stat tiles, expected-versus-actual bar, sticky selection card, 7-step diagram), continuance (HUD readouts),
visapanda-hero-preview (counting stat tiles).

## T15 Phone is a re-composition

Pinned sections become stacked or shorter scrubs, lockups re-stack, 44 px targets, the hero keeps one moment. Seen:
monet-100 (lockup to three lines), white-desert, rayda-offer (rows with `data-label`, floating totals bar).

## T16 Looping video hero instead of a pinned scrub

The hero is one full-bleed video loop (`autoplay muted loop playsinline`, a poster image first) that scrolls away
like any element and keeps playing; no canvas and no pin in the hero. Lighter to build than T01 and carried by the
art in the film. Do better than the reference: a separate portrait crop for phones, a small file (2.5 MB or less at
1920x1080), and the poster only under reduced motion. Seen: contralabs (8 s WebM, 6 MB, AVIF poster), white-desert.

## T17 One art idea everywhere, one modern accent

A single repeatable art direction carries every section (hero film, cards, tiles, footer), with one recurring accent
that marks the idea. Seen: contralabs (painted classical portraits doing modern things, a black-and-white halftone
dot on every screen).

## T18 Drifting tile field and word scrub

A pinned stage of small image tiles that drift at different scroll speeds around centred text, and a giant word that
scrubs with thumbnails either side. DOM images with `will-change: transform`, no canvas needed. Seen: contralabs
(about 14 portrait tiles, "feels creative" word scrub).

## T19 Scroll film: a fixed video scrubbed by scroll

The page is a film the reader plays by scrolling. One full-bleed video sits fixed behind the content and its
`currentTime` is scrubbed from scroll progress through an anchor table (scroll position of each section mapped to a
timestamp, interpolated between anchors), so the film moves only when the reader does. Encode every clip all-intra
(keyframe on every frame) so seeking in either direction is instant and exact. Chain the clips: the last frame of one
clip is the first frame of the next, byte-identical, so the hand-over shows no seam. Set the page background equal
to the frame colour at each hand-over so the content sections meet the film without an edge. When the owner wants no
autoplay, the hero is a still at rest with a small parallax on scroll or pointer, never a looping video. Verify the
anchor table at full size in both scroll directions, and give phones a portrait crop and a smaller encode. Describe
and re-express the technique only; copy no code, text or images from any site that uses it. Rule 8 of
`AGENTS.md` § The owner's ten binding rules: write a side-by-side table of the reference's transitions and ours
before building.

## Template tells to avoid

Centred hero with a gradient blob and three equal feature cards; every section fading up with the same easing;
stock isometric "3D"; rounded cards with shadows everywhere; gradient or purple-to-blue text; glass on photos; more
than two families; a canvas that only rotates on mouse move with no scroll link; scroll capture that traps keyboard
users on a business page; bare spinners and bouncing arrows; cookie banners over the headline; invented numbers.
