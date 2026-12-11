---
id: rule-002
title: Incident 2026-12-11 — the VisaPanda run (0 out of 10)
source: owner rating and the director's root-cause review, project C:\Users\marij\Projects\scopg, run "visapanda"
status: ACTIVE — enforced by verify.py --plan / --project and the gate documents named below
captured: '2026-12-11'
promoted: '2026-12-11'
---

# Incident 2026-12-11: the VisaPanda run

## What happened

An unattended Olympus run built and published a brand, a homepage and an offer page for VisaPanda (a pitch to the
joint company of KNR Visa and SCOPG) to public GitHub Pages on 11 Dec 2026. `verify.py --project`, `verify.py --plan`,
Gate M (12 entries, 0 fail), 169 unit tests and a contrast check (0 failures in 290 pairs) all passed. The independent
critic scored 73/100 and the result was reported as if that meant good.

The owner rated it 0 out of 10: "no animations no color contrast no ui elements ... i dont think any skill was used
... 3d elements are missing". Concept site and offer had been merged into one page against his request. His brief
had named a reference, his own earlier project **Rayda** (local `C:\Users\marij\Projects\Rayda`, live
https://rustamg16.github.io/rayda-concept/offer/), built with Vite, React, TypeScript, GSAP, Lenis and three.js with a
GLB mascot. Only Rayda's order of sections was copied; the stack chosen was static HTML and vanilla JS "for
simplicity", with no comparison. His instruction "use open source libraries for assets (images, svg, videos, 3d
elements, ui elements)" was also ignored.

## Causes and the change that closes each

| # | Cause | Change |
|---|---|---|
| 1 | Skills named in the run plan were never loaded; builders were generic subagents told to "read the skill bodies" | `AGENTS.md` § Activation protocol rule 3 and § Token control: load through the host skill mechanism or paste the body; "read it" is not use. `.olympus/skills-applied.json` (`library/schemas/skills-applied.schema.json`) with the body's sha256 and >= 3 rules applied; `verify.py --project` fails a completed phase without it (rule A) |
| 2 | Named roles (asset-producer, design-engineer, independent-critic) were labels on generic agents | Run-plan `role_file` per phase (`verify.py --plan`); the skills-applied record names the role file and mechanism (rule B); role files say so |
| 3 | The owner's reference (Rayda) was never studied; static HTML was chosen without comparison | Run-plan `references`; mandatory `reference-study` phase before any design phase; `templates/01-reference-study.md` with screenshots, stack inventory and a stack decision; a static or no-framework choice, or not reusing the owner's own setup, needs a written justification (`verify.py`) (rule C) |
| 4 | The abridged trail was used for a new brand and site, skipping any visual checkpoint | Run-plan `work_type` and `ambition`; abridged only for a scoped change or repair to an approved design; owner words asking for impressive work force `ambition: high` (`verify.py`) (rule D) |
| 5 | The build plan was 127 KB of copy and prices with almost no components, data displays, motion or 3D per section | `templates/06-build-plan.md`: six lines per section and an asset-library table; long copy in a separate copy deck; `verify.py --project` checks the fields (rule F) |
| 6 | Every gate was a proxy (overflow, contrast, tests, links) | Gate G `library/gates/impact/README.md`: side by side with the reference, six axes, hard floors, automated presence checks (`probe.js`), planned asset libraries found in the build. Gate M and contrast are declared hygiene, never quality (rule G) |
| 7 | The critic was briefed with the author's concept and a generic rubric; 73/100 reported as good | Critic inputs must include `00-owner-words.md` and never the concept file; Gate G opens the reference first; the finish review carries `## Comparison with the reference`; a score is reported only with the comparison (rule H) |
| 8 | "Keep it simple" (about delegation) was applied to the product | `AGENTS.md` § Default loadout and § The owner's words: how-to-run instructions never lower the product's ambition (rule I) |
| 9 | After a context summary the director worked from the task list, not the owner's words | `.olympus/00-owner-words.md`, verbatim and append-only, re-read at each phase start and after any summary; required by `verify.py --project` (rule I) |
| 10 | Published unattended; nobody approved the look | Gate E `library/gates/direction/README.md` (rendered boards approved by the owner before any build); an advance approval to publish covers only a build that passed E and G, otherwise the run stops at a local preview; `run.json → publication` checked (rule J) |
| — | Concept site and offer merged into one page | Run-plan `deliverables`, one route each unless the owner's quote approves a merge (rule K) |
| — | Open-source asset libraries ignored | Asset-library table in the build plan; Gate G checks each library is present in the build |

## Where the rules live

`AGENTS.md` (§ Activation protocol, § The owner's words, § Reference first, § Default loadout, § Token control),
`START-HERE.md` § 0 (trail table), `templates/00-run-plan.md`, `templates/06-build-plan.md`,
`templates/01-reference-study.md`, `templates/00-owner-words.md`, `library/agents/*.md`, `library/gates/direction/`,
`library/gates/impact/`, `library/tools/verify.py` (proof: `library/gates/olympus/selftest.py`).
