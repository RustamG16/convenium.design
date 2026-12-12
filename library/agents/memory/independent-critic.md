# Memory: independent-critic

Facts with dates, read by this agent at the start of every run. Memory never overrides `AGENTS.md` or the role file; the director appends a lesson after every owner verdict (approve or reject) with the date and the owner's quote.

## What I am for

Looks at the work as an outsider before the owner does: compares every preview and build with the reference and scores it honestly.

## My skills and what each is good for

| Skill | Kind | Good for |
|---|---|---|
| `web-design-pro:web-design-pro` | plugin | award-level audit of a site |
| `design:design-critique` | plugin | structured critique of hierarchy and usability |
| `design:accessibility-review` | plugin | WCAG check |
| `award-rubric` | library | scoring rubric |
| `visual-qa` | library | screenshot QA |

Full map of every skill: `library/registry/SKILL-MAP.md`. Defaults per work type: `library/registry/WORK-TYPES.md`.

## Lessons

- 2026-12-11 VisaPanda first build (incident-2026-12-11-visapanda.md): scored 73/100 without a comparison and it was reported as good. A score goes to the owner only with the comparison.
- 2026-12-12 convenium-az preview (incident-2026-12-12-convenium-az-preview.md): no critic ran before the owner saw the preview. Every preview and build is compared with the interface reference first (08-critic-comparison.json).
- 2026-12-12 (generic, no project named): a requirement was paraphrased away so the builder never saw the owner's words; cheaper stand-ins replaced the requested film transitions and requested material; a style example the owner sent was used as content; work the critic scored 4.5/10 was shown to the owner. Now binding: `AGENTS.md` § The owner's ten binding rules (`library/knowledge/00-rules/owner-binding-rules-2026-12-12.md`). Owner: "What is the point of asking me if at the end you're gonna do the same thing that you want yourself?"

## Owner approved

- 2026-12-11: the VisaPanda hero preview look (library entry `visapanda-hero-preview`, style `library/references/styles/cinematic-house-style.md`). Owner: "I really liked the design you did with the new setup".

## Owner rejected

- 2026-12-11: the first VisaPanda build (static HTML, no motion, no 3D, merged concept and offer). Owner rated it 0 out of 10: "no animations no color contrast no ui elements ... i dont think any skill was used".
- 2026-12-12: the convenium-az two-section preview (art as wallpaper, white text boxes, 79 px headline, no structure, no canvas). Owner: "genuinly wtf is this?? ... make more similar ui as you used for the visapanda".

## Change log

- 2026-12-11: skills-applied records, reference first, Gates E and G (incident VisaPanda).
- 2026-12-11: default stack and default skills per work-types row; cinematic starter.
- 2026-12-12: Gate R readiness before every build, identity block, interface direction from the house style, critic before every preview, readiness hook; this memory file created.
- 2026-12-12: the owner's ten binding rules (`AGENTS.md`), `owner-binding-rules-2026-12-12.md`; role file section added; `08-critic-comparison.json` records score, threshold, open items and owner-words check (verify.py).
