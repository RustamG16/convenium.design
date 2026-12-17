---
name: cinematic-copy-handoff
description: Design the visitor story before cinematic concepts, then carry it into the render and build. Use for bilingual marketing sites with scroll-scrubbed video, WebGL or parallax.
---

# Cinematic copy handoff

## Before concept selection or asset production

The director and writer own the message. Start from the buyer's problem. Name the offer, why its parts belong together, what the visitor can now do and the next decision. Show the plain-language story without animation first. A visual reference supplies technique, never business claims.

Write `.olympus/02-story.json` using `library/gates/olympus/story-fixture.json` for field names only. Declare the scope in the plan with `locales` and `service_ids`. Give each beat a visitor question, visible evidence, new learning, cue, fallback, localized words and the next question. Say why that next question follows. Each service needs a buyer problem, a concrete deliverable, an action and an observable result in a named beat. Show an artefact, comparison, excerpt, walkthrough or interaction. A character, camera move or change of scenery alone explains nothing. Test the order by swapping two beats. If neither depends on the other, combine or rewrite them. End with the declared action.

Run `verify.py --story <project>` and resolve gaps before art direction. The check covers structure. A person still judges clarity and idiom. Keep the story open when assets, copy or claims are unresolved.

## At build planning

Read the approved offer, the short reference comparison, the actual asset inventory and the locale copy. Convenium.Marketing owns query research and copy. Its `azerbaijan-web-copy` skill supplies the page intent and copy draft for Azerbaijani launches.

1. Write one row per beat in `06-build-plan.md` with the shot or scene ID, visible subject, intended meaning, AZ/EN line, rendered frame or normalized state for the cue, transition into the next scene, and static fallback. Verify continuity at entry and exit. Give each line a clear reason to appear in the specific shot. Carry a central story through the page, from the offer to specific work and a credible next step.
2. Show the promise and service text in accessible HTML outside the media. Use the reviewed AZ/EN wording for headings, links and controls. Resolve the 390 px and laptop compositions with real locale lengths, type specimens and the visual direction before coding. Review AZ wording and letterforms with a native speaker.
3. Use a single motion clock for each linked composition. For video, tie on-screen copy to a presented frame or a measured decoded-frame fallback. For WebGL or DOM parallax, use the same normalized state for the camera and text. Keep a readable poster and content path for reduced motion and unavailable 3D.
4. Put the original composition alongside the proposed one. Explain which camera, type or timing technique the reference contributes and trace how it helps the visitor. Record the source, available assets and any quoted work separately. Use the existing Convenium.Design readiness and review gates.

## Before finish

A fresh reviewer sees only the rendered URL and describes the offer, connection, each observed outcome and the next step unaided. The director records the genuine response in `.olympus/08-story-review.json` after the blind test. Keep failures open even when the visual score passes. Run `verify.py --story <project> --finish`.

The handoff is ready for visual review when each cue can be replayed at its stated position, the primary offer remains accessible and a different reviewer can verify the exact same frame going forward and backward. Use `scroll-scrubbed-visual-sequence` at implementation and `visual-qa` for verification. Check quick scroll, layout shift, keyboard, reduced motion and phone/laptop loading before calling the design ready.
