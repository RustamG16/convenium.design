---
id: rule-003
title: Incident 2026-12-12 — the convenium.az two-section preview
source: owner's reaction to the preview and the coordinator's review, project C:\Users\marij\Projects\Convenium.World\convenium-az (.olympus/07-preview-fix-brief.md, .olympus/skills-applied.json)
status: ACTIVE — enforced by verify.py --plan / --project (Gate R) and library/gates/readiness/README.md
captured: '2026-12-12'
promoted: '2026-12-12'
---

# Incident 2026-12-12: the convenium.az preview

## What happened

A collaborative run for convenium.az built an owner-ordered two-section preview (hero and the Dədə Qorqud chapter)
from the cinematic starter on 12 Dec 2026. The owner's reaction: "genuinly wtf is this?? ... make more similar ui as
you used for the visapanda. it again looks like a broken workflow where skills didnt run properly", and then: "I was
expecting something similar to Panda design, like with this glass morph UI and like this modern design stylistics.
I think it didn't use any style or UI reference, and that's why it generated again like this AI slop boxes for the
text". He asked that agents state their skill set and how it is connected, and confirm before the build that all
skills and tools work.

Measured at 1440x900 (`07-preview-fix-brief.md`): generated art used as wallpaper behind every screen; three art
styles in one view; a 79 px headline where the approved VisaPanda hero had about 190 px light capitals; section
headings in white rounded boxes; no hairlines, rails, index numerals or mono labels; eight colours; no canvas and no
video; halos on cut-outs; a clip-art carpet band; an empty block at the end.

## Why it happened

1. The build phase recorded one skill (`cinematic-gsap-lenis-motion-system`), mechanism `prompt-included`, four
   rules. None of the cinematic-site row's default skills (frontend-design, emil-design-eng, impeccable, the five
   gsap skills, three-guide; web-design-pro, design-critique and accessibility-review for the critic) was loaded. No
   skill was loaded with the Skill tool in the whole run, although they are installed as plugins.
2. The preview brief gave scene, layer and timing directions but no interface direction: no ground, type scale,
   structure, art framing or component style. The owner's art directions were treated as the design.
3. The brief removed the starter's field shader and 3D scene and put nothing in their place.
4. No independent critic compared the preview with the reference before the owner saw it.
5. Gate E for the full direction was still pending when the build ran.

## The hole in the check

`verify.py` checked only that each completed phase had a record for **its one phase skill**. The row's default skills
were a rule in prose (2026-12-11) with no check. `prompt-included` was accepted for any skill, installed plugin or
not. Nothing required an interface reference, a tool check, a replacement for a removed starter part, or a critic
before the owner's preview. A Gate E record approved for the preview's boards satisfied the Gate E check.

## The changes (Gate R)

| Cause | Change |
|---|---|
| 1 | `.olympus/03-readiness.json` before every build: per agent its role file and skill set (row defaults plus phase skills), mechanism and load proof; plugin skills by the Skill tool only. `verify.py --project` fails a build without a readiness check dated before it, and fails any default skill of the row per role (design-director, design-engineer, independent-critic) without a skills-applied record with an accepted mechanism and >= 3 rules. `AGENTS.md` § Token control now allows the row defaults per phase. |
| 2 | `ui_reference` in the readiness record: a library entry marked `interface_reference` (house default for cinematic sites `visapanda-hero-preview`: dark stage, glass panels, large light capitals, hairline structure, one accent) and a written `03-interface-direction.md` with seven sections (`templates/`). Scene or art directions are not an interface direction. |
| 3 | `starter_changes` in the readiness record: each removed starter part names its replacement, or the check fails. |
| 4 | `.olympus/08-critic-comparison.json` for every completed build or preview (or Gate G). `verify.py --plan` requires an independent-critic phase after every build before the next owner checkpoint or publish. |
| 5 | `run.json` `gate_e: pending` with a build done fails; a preview before Gate E needs `"preview": true` and the owner's order quoted in `preview_before_gate_e`. |
| all | Tools checked before the build (node, npm, browser, every default-stack package, the generation connector when paid batches are planned); the director prints the readiness table to the owner, who acknowledges it in a collaborative run. Selftest cases in `library/gates/olympus/selftest.py`. |

## What a check cannot see

Whether a loaded skill truly shaped the work, whether the critic's comparison is honest, whether the interface
direction is good, and whether the owner read the readiness table before acknowledging it.
