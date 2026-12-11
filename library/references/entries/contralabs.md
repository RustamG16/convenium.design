# contralabs: Contra Labs

https://contralabs.com/ (hero https://contralabs.com/#hero) · seen 2026-12-11 · named by the owner as the animation
reference for convenium.az · serves: cinematic-site, marketing-site. Captured at 1440x900 and 390 in Chrome with GPU.
Full study with measurements: `convenium-az/.olympus/reference/01-reference-study.md` (owner's computer).

- **One idea everywhere:** painted classical portraits of people doing modern things, with one black-and-white
  halftone dot on every device screen as the single modern accent (T17). Colour fields change per section: paper,
  mint, deep teal, paper, olive.
- **Hero: a video loop, not a scrub.** No canvas. One full-bleed 1920x1080 WebM (8.04 s, 6.0 MB, autoplay, muted,
  loop) with an AVIF poster; hands type, head and drapery move slightly, the dots shimmer. Not pinned and not
  scroll-driven: it scrolls away like any element and keeps playing (T16). The same 6 MB file goes to phones, cropped.
  The hero ignores `prefers-reduced-motion`.
- **Preloader** (about 4.5 s): wordmark, a four-point star, a bracketed frame that flashes three or four portrait
  stills and expands into the hero (T09).
- **Middle of the page:** a pinned stage of about 14 drifting portrait tiles around centred text, and a giant word
  scrub ("feels creative") with portrait thumbnails either side (T18). Four three.js canvases draw the 2x2 card grid
  with a small pointer reaction; full-bleed paintings with floating badges; a footer lineup of painted figures as an
  MP4 that starts when in view; every video below the fold starts only in view.
- **Stack:** Framer with Lenis (lerp 0.1); three.js only inside the card canvases; no GSAP. Source Serif 4 Variable
  display (H1 64 px) with GT Standard for UI. 10 sections, 16,237 px.
- **Weight:** about 19 MB for a full scroll (16 MB video in four files, 35 AVIF images 2.3 MB, fonts 0.6 MB). First
  paint 344 ms, load 2.0 s, largest paint 4.5 s (the hero poster after the preloader).
- **Lesson:** an award-level hero can be one well-made video loop plus a strong, repeatable art idea; a preloader that
  previews the art sets up the hero; lazy-start every video below the fold. With the default starter this is the
  video-loop hero path (`library/starters/cinematic-site/README.md`).
- **Do not copy:** its paintings and subjects, text, logo, code, videos and fonts (GT Standard is commercial); the
  6 MB hero; ignoring reduced motion; sending a landscape video to phones.

Screenshots (local only): `shots/contralabs/1440-01-first-viewport.webp`, `1440-02-tile-field.webp`,
`1440-03-word-scrub.webp`.
