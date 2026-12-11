# 03 — Interface direction

Written by the director before the first build (Gate R, `library/gates/readiness/README.md`) and named in
`03-readiness.json` → `ui_reference.interface_direction`. It sets the look of the interface: ground, type, structure,
components, and how the art sits in the page. Scene or art directions (what the paintings, characters or films show)
are not an interface direction. `verify.py --project` fails when a section below is missing or empty.

## Reference

The approved UI reference this follows, by library id, and what is taken from it. House default for cinematic sites:
`visapanda-hero-preview` (dark stage, glass panels, large light capitals, hairline structure, one accent), unless the
owner approved another (quote it). Cite the approved style file by name, for example `cinematic-house-style.md`
(`library/references/styles/`, exact glass, type and structure values); `verify.py --project` fails without it.
Name the screenshots the build is compared with.

## Ground and colours

The page ground (hex), the text colour on it, and the single accent; total colour count for the interface (aim for
three: ground, light, one accent). Colours that live only inside the art. Every text pair with its contrast ratio.

## Type scale

Display, heading, body and label faces (with licence and language coverage checked in the font files), and the sizes
at 1440 and 390: H1 (for example 160 to 220 px light capitals), H2, body, mono labels; tracking and line height.

## Structure

The visible structure: hairline frame or rails, chapter index numerals, mono micro-labels, nav row, progress line,
grid columns. What tells the eye this is a designed page.

## Art framing

How art enters the page: inside shaped windows, cut-outs placed on the ground, one full-bleed climax at most. Art is
never wallpaper behind text. One grade, grain and light over all art so different sources share one look.

## Components

Component style: glass panels (blur, border, opacity), buttons (fill, radius, magnetic or not), cards, cursor,
preloader, closing screen. Which starter parts stay (shader, canvas, motion system) and what replaces any removed one.

## Banned template tells

What must not appear: white rounded text boxes on art, centred hero with three equal cards, gradient text, more than
two families, art used as wallpaper, clip-art borders, an empty block at the end, and anything from
`library/references/techniques.md` § Template tells to avoid.
