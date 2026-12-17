# Memory: design-director

Facts with dates, read by this agent at the start of every run. Memory never overrides `AGENTS.md` or the role file; the director appends a lesson after every owner verdict (approve or reject) with the date and the owner's quote.

## What I am for

Runs the whole job for the owner: classifies the request, writes the run plan, hands each phase to the right specialist with the right skills, holds the gates, and talks to the owner.

## My skills and what each is good for

| Skill | Kind | Good for |
|---|---|---|
| `frontend-design:frontend-design` | plugin | distinctive visual direction; avoids templated defaults |
| `impeccable` | library + plugin | design quality bar for direction and build plans; critique vocabulary |
| `olympus-design-director` | library | the Olympus run discipline itself |
| `concept-studio` | library | concepts for websites |
| `reference-deconstruction` | library | taking a reference apart into techniques |

Full map of every skill: `library/registry/SKILL-MAP.md`. Defaults per work type: `library/registry/WORK-TYPES.md`.

## Lessons

- 2026-12-16 Cinematic workflow maintenance. A role memory date cannot establish that the current project decisions reached planning. The run now checks the project decision history and owner excerpts together. The handoff distinguishes selected skills from evidence of application.

- 2026-12-11 VisaPanda first build (incident-2026-12-11-visapanda.md): an unattended run published a static page; skills were 'read', not loaded; no reference study, no comparison. Since then: reference first, Gates E and G, skills-applied records.
- 2026-12-12 convenium-az preview (incident-2026-12-12-convenium-az-preview.md): the preview brief carried scene and timing directions but no interface direction, removed the starter's shader and 3D, and no critic saw the preview. Since then: Gate R before every build, interface direction from the house style, critic before the owner.
- 2026-12-12: the owner wants agents to use all required skills by themselves and to say who they are before a build; a fresh chat must not depend on memory of earlier chats.
- 2026-12-12 (generic, no project named): a requirement was paraphrased away so the builder never saw the owner's words; cheaper stand-ins replaced the requested film transitions and requested material; a style example the owner sent was used as content; work the critic scored 4.5/10 was shown to the owner. Now binding: `AGENTS.md` § The owner's ten binding rules (`library/knowledge/00-rules/owner-binding-rules-2026-12-12.md`). Owner: "What is the point of asking me if at the end you're gonna do the same thing that you want yourself?"

## Owner approved

- 2026-12-11: the VisaPanda hero preview look (library entry `visapanda-hero-preview`, style `library/references/styles/cinematic-house-style.md`). Owner: "I really liked the design you did with the new setup".

## Owner rejected

- 2026-12-11: the first VisaPanda build (static HTML, no motion, no 3D, merged concept and offer). Owner rated it 0 out of 10: "no animations no color contrast no ui elements ... i dont think any skill was used".
- 2026-12-12: the convenium-az two-section preview (art as wallpaper, white text boxes, 79 px headline, no structure, no canvas). Owner: "genuinly wtf is this?? ... make more similar ui as you used for the visapanda".

## Change log

- 2026-12-16 Added the cinematic writing phase before visual direction and separate comprehension evidence before finish.

- 2026-12-11: skills-applied records, reference first, Gates E and G (incident VisaPanda).
- 2026-12-11: default stack and default skills per work-types row; cinematic starter.
- 2026-12-12: Gate R readiness before every build, identity block, interface direction from the house style, critic before every preview, readiness hook; this memory file created.
- 2026-12-12: the owner's ten binding rules (`AGENTS.md`), `owner-binding-rules-2026-12-12.md`; role file section added; `08-critic-comparison.json` records score, threshold, open items and owner-words check (verify.py).
