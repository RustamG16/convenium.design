# Logo prompt patterns

Researched 2026-12-11. Sources in `sources.md`.

## Model choice

| Need | Model type | Notes |
|---|---|---|
| 20+ logo marks, editable output | Vector-native (Recraft V4 / V4.1 vector, standard or pro tier) | Returns SVG directly. Recraft's own guide says vector output responds to structural definition (shape logic, palette, line discipline, layout, constraints), not material or texture words. Utility Vector variant is advertised for icons and app marks (third-party listing). |
| Reusing one look across assets | Vector model with a saved style (style reference) | Recraft documents reusable styles; style-locked text-to-vector is listed by third-party hosts. Verify parameters in the vendor docs before building on them. |
| Rough exploration, mascot art, mockups | Raster models (GPT Image, Flux, Seedream, Ideogram, Nano Banana) | Raster output must be traced (phase 5) and rebuilt (phase 6). Better for illustrative mascots and mockups, worse for clean geometry. |
| Existing raster to SVG | Recraft vectorize endpoint (POST /v1/images/vectorize, PNG/JPG/WEBP up to 10 MB) or open-source `vtracer` / `potrace` | See `vector-pipeline.md`. |

Cost control: one contact-sheet prompt gives several marks per call; refine only shortlisted marks; use the cheaper standard tier for exploration and the pro tier only for the final mark.

## Prompt skeleton (the six slots from Recraft's guide)

```
[graphic type] logo mark, [concept], [shape logic], [palette], [line discipline], [layout], [constraints]
```

Example for a travel-and-study brand with a panda (concept axis: negative space):

```
Logo mark for a China travel and study company: a panda face built from two black ear
shapes, two eye patches and a nose, the white face formed by negative space, round
geometric shapes only, flat solid black on white, no outline, no gradients, no shadows,
no texture, no text, centered, generous margins, simple, 3 to 5 shapes
```

## Patterns that work

- Say what it is: "logo mark", "app icon", "monoline emblem", "stamp seal".
- Name the geometry: circles, arcs, rounded squares, 45-degree cuts, a 12-column grid.
- Constrain colour: "flat solid black on white" for exploration; add brand colour only after the shape wins.
- Use negative-space language: "formed by negative space", "white shape cut out of black", "figure and ground".
- Cap complexity: "3 to 5 shapes", "one continuous line", "fits in a circle".
- Exclusions in the same prompt: no text, no gradients, no shadow, no texture, no 3D, no mockup, no background scene.
- Vary one axis per sheet: silhouette, negative space, geometric construction, monoline, seal, abstract, lettermark-free symbol.
- Put any required wording in quotation marks only if you accept re-setting it later; for marks, leave text out.

## What fails

| Symptom | Cause | Fix |
|---|---|---|
| Garbled or misspelt letters | Text in the image | Remove text from prompt; set the name in an OFL font in phase 6. |
| Gradients, glow, fake depth | Style adjectives such as "modern", "premium", "3D" | Add "flat solid colours, no gradients"; use geometric words. |
| Dozens of tiny shapes | Over-described prompt | Cut adjectives; "3 to 5 shapes". |
| Looks like every stock template | Generic prompt | Change the concept axis; add a specific idea from the moodboard. |
| Famous-mark look-alike (for example a WWF-style panda) | Model reproduces common symbols | Avoid the posed silhouette; use negative-space or a unique construction; run clearance (phase 8). |
| Asymmetric faces and uneven strokes | Raster generation | Rebuild on a grid in phase 6; mirror one half. |

## Mascot and character consistency

1. Generate a character sheet from one approved front-facing image: front, three-quarter, side, back, constant framing, lighting and background (Luma, Kapwing guidance, 2026).
2. Generate about four sheets, pick one, lock it, and use it as the reference image for every later call (invideo guidance).
3. Add an expression sheet and close-ups for small details; a full-body turnaround cannot hold them (Kapwing).
4. Do not rely on seeds alone (Gearbrain).
5. Keep the logo mark and the illustrated mascot as two assets: the mark is simplified from the mascot, the mascot is not scaled down into a mark.
6. Likeness hygiene: no existing character names in prompts, no famous studio styles, check the result against Kung Fu Panda, WWF, and any competitor marks.

## Refinement prompt pattern

```
Reference: [image]. Keep the overall construction. Change only: [1) thicker ear shapes 2) remove the nose highlight 3) round the chin]. Flat solid black on white, no text.
```
