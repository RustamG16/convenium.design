# Cinematic house style (house default interface)

Approved by the owner: 2026-12-11 (VisaPanda hero preview; reconfirmed 2026-12-12 as the expected look).

The interface the owner approved on 2026-12-11 in the VisaPanda hero preview (library entry
`visapanda-hero-preview`; source `C:/Users/marij/Projects/scopg/preview`, `src/styles.css` and `src/Hero.tsx`).
"I really liked the design you did with the new setup" and, on 2026-12-12, "something similar to Panda design, like
with this glass morph UI and like this modern design stylistics". This file gives the exact values. It is the
default for cinematic and marketing sites unless the owner approves another style. A readiness record's interface
direction cites this file or another owner-approved style (Gate R). Keep the system; swap the palette and type
for each brand.

## Ground and colour (one dark stage, one accent)

| Token | VisaPanda value | Role |
|---|---|---|
| `--abyss` | `#0E2931` | page ground, the stage; also every scrim and text shadow (`rgba(14,41,49,a)`) |
| `--deep` | `#12484C` | second ground tone, used inside the 3D object and on one card |
| `--sea` | `#2B7574` | light and glow only (door spotlight, progress line start) |
| `--lacquer` | `#861211` | **the single accent**: primary button, preloader disc, stamp and seal; hover `#9c1514` |
| `--mist` | `#E2E2E0` | all text, hairlines (at 0.14 to 0.5 alpha), cursor |

Three working colours (ground, light, accent), plus two tones of the ground. Art and 3D sit on the stage, never as
wallpaper behind text. A shader field (fbm strata) moves on the ground; a radial veil darkens it for chapter text:
`radial-gradient(120% 90% at 66% 50%, rgba(14,41,49,.8), rgba(14,41,49,.98))`.

## Glass panels (stat tiles)

```css
border-radius: 22px;
padding: 22px 28px;
background: linear-gradient(135deg, rgba(226,226,224,.14), rgba(226,226,224,.04));   /* fill alpha .14 -> .04 */
border: 1px solid rgba(226,226,224,.22);
backdrop-filter: blur(18px) saturate(1.2);
box-shadow: 0 24px 60px -24px rgba(0,0,0,.6), inset 0 1px 0 rgba(226,226,224,.25);
```

Stacked with a 34 px step indent (2nd tile +34 px, 3rd +68 px), numeral column 96 px. Outline button glass:
`border: 1px solid rgba(226,226,224,.5); background: rgba(14,41,49,.25); backdrop-filter: blur(6px)`.

## Type scale

| Use | Face | Size and setting |
|---|---|---|
| H1 | display serif, weight 300 (Gambetta; Cormorant SC fallback) | `clamp(64px, 13.4vw, 300px)`, line height .92, uppercase, tracking .055em, one line, text shadow `0 2px 60px rgba(14,41,49,.6)`; split by character behind a mask |
| Stat numerals | display 300 | 68 px, tabular lining figures |
| H2 (hand-over) | display 300 | `clamp(36px, 4.2vw, 64px)`, uppercase, tracking .1em |
| Card title | display 300 | 30 px, uppercase, tracking .06em |
| Lead | Manrope 400 | 18 px / 1.55, max 560 px |
| Nav | Manrope 500 | 13 px, tracking .02em, underline grows on hover |
| Buttons | Manrope 700 | 14 px, height 52 px, padding 0 30 px, pill radius 999 px; small 40 px |
| Labels | JetBrains Mono 500 | 11 px uppercase, tracking .14 to .2em, opacity .75; step rows 13 px tracking .2em |

Two families plus one mono. Light capitals at size are the first image of the page.

## Structure (what makes it read as designed)

- **Hairline frame and rails:** vertical rails 1 px `rgba(226,226,224,.16)` at 56 px from each edge; a horizontal
  hairline 1 px `rgba(226,226,224,.14)` at 92 px from the top.
- **Nav row:** padding 30 px 56 px, gradient scrim below it, language switch in mono.
- **Index numerals:** bottom centre, mono 11 px tracking .2em, "01 / 03" plus the chapter name, changed with scroll.
- **Mono micro-labels:** proof line bottom left, scroll hint bottom right with an animated 44 px line.
- **Step rows:** mono rows separated by 1 px hairlines at .22 alpha.
- **Progress line:** 2 px at the top, `linear-gradient(90deg, var(--sea), var(--mist))`, scaleX with scroll.

## Interaction details

- **Cursor:** 34 px ring, 1 px `rgba(226,226,224,.85)`, `mix-blend-mode: difference`, follows with `gsap.quickTo`
  (0.35 s power3.out); grows to 72 px on links; becomes a 78 px **labelled** disc ("SCROLL", "OPEN") in mono 9 px.
  Fine pointers only.
- **Magnetic primary button:** `quickTo` x/y at 0.28 and 0.34 of the pointer offset, `elastic.out(1,0.5)` 0.5 s;
  accent fill with `0 12px 40px -10px rgba(134,18,17,.7)` glow; press scale .97.
- **Tilt cards:** rotateX/Y up to 12 to 14 degrees, spotlight `radial-gradient` follows the pointer, arched top
  radius 200 px.
- **Preloader:** accent disc with the mark, then the stage fades in; scroll starts after the intro.

## Motion: one pinned, scrubbed story with object transformation

- Hero pinned for 3.8 viewports, `scrub: 0.8`, `anticipatePin: 1`, timeline positions in percent of scroll.
- Chapter 1 load: masked character rise (`power4.out`, stagger 0.035), then lead, nav, buttons, labels.
- Chapter 2 (0 to 35 %): the strata part, camera pushes, headline tracks wider (.13em) and lifts away, the object
  (passport) rises.
- Chapter 3 (35 to 64 %): the object opens, slides aside, the stamp presses (squash), the seal and ink bloom appear,
  step rows enter.
- Chapter 4 (63 to 100 %): **hand-over by transformation**: the page zooms to fill the screen and becomes an organic
  window (animated `clip-path: inset(... round ...)`) onto the film; glass stat tiles count up.
- Easing tokens: `--out: cubic-bezier(.23,1,.32,1)`, `--inout: cubic-bezier(.77,0,.175,1)`.
- Reduced motion: one composed frame (title left, tiles hidden), no scrub, no smooth scroll.

## Banned in this style

White rounded text boxes on art; art as full-screen wallpaper behind text; more than one accent; centred hero with
three equal cards; gradient text; heavy drop shadows on every card; clip-art borders; an empty block at the end.
