# Gate G: comparative impact

Gate G is the only gate that asks whether the work is good. It runs after the last build phase and the author's QA,
**before** the finish review, before Gate C and before any publication, on every design-work run (`work_type`
new-brand, new-site, new-page or redesign, or `ambition: high`). `verify.py --plan` places it; `verify.py --project`
recomputes it from `.olympus/11-impact-gate.json` (schema `library/schemas/impact-gate.schema.json`).

**Gate M, contrast ratios, unit tests, link checks and overflow are hygiene. They are never evidence of quality.**
On 11 Dec 2026 every one of them passed on a page the owner rated 0 out of 10
(`library/knowledge/00-rules/incident-2026-12-11-visapanda.md`). Never report a hygiene pass as a quality result.

## What the critic does

1. Opens `.olympus/00-owner-words.md` and `.olympus/01-reference-study.md`, then the **reference** at 390 and 1440 px,
   before looking at the build. The reference is the one the owner named; if none was named, the two best-in-class
   references chosen in the reference study.
2. Captures the build at the same widths and routes: `.olympus/11-impact/<slug>--<width>.png` and
   `.olympus/11-impact/ref-<refslug>--<width>.png`. At least one pair at 390 and one at 1440.
3. Runs `library/gates/impact/probe.js` in each built route after scrolling it once, and records the result under
   `presence`.
4. Checks every row of the build plan's `## Asset libraries` table against the build: `libraries[]` names the library,
   `present: true`, and `evidence` is a project file (package.json, a vendored file, an import) that contains the
   row's `Detect` string. The owner's instruction to use open-source libraries for images, SVG, video, 3D and UI
   elements was ignored once; this is the check.
5. Scores six axes 0 to 10 for the build **and** the reference: `first_viewport_impact`, `colour_contrast_depth`,
   `motion`, `ui_richness`, `signature_element` (3D, mascot, illustration system), `craft`.

## Floors (all hard)

| Rule | Floor |
|---|---|
| every build axis | >= 6 |
| parity | every build axis >= reference axis − 2 |
| mean of the six build axes | >= 7 |
| `presence.animations_running` per route | >= 1 |
| `presence.component_types` per route | >= 6 distinct types |
| `presence.text_card_only` | `false` on every route |
| `presence.canvas_or_webgl` | `true` on at least one route when the plan sets `three_d_planned: true` |
| planned asset libraries | each present, with evidence containing its `Detect` string |

`verdict` is `pass` only when every floor holds; `verify.py` fails a recorded `pass` that the numbers contradict.

## After the gate

- FAIL: the build goes back to the author; the loop bounds in `AGENTS.md` apply. Nothing is published.
- A score is reported to the owner **only together with this comparison** (pairs, both columns of scores). The
  director never calls a rubric score "good"; 73/100 with no comparison was reported as good once.
- In an unattended run an advance approval to publish covers only a build that passed Gate E and Gate G; otherwise the
  run stops at a local preview and reports.

## What it cannot prove

The scores are a judgement; the floors make a weak judgement visible but cannot make it honest. `probe.js` counts
component kinds by selector and can be fooled by class names. The owner's eye at Gate C remains the final gate.
