# Gate E: visual direction before build

No page is built until a rendered visual direction is approved. On 11 Dec 2026 the first time anyone saw the
VisaPanda design was after it was published (`library/knowledge/00-rules/incident-2026-12-11-visapanda.md`).

Applies to design work (`work_type` new-brand, new-site, new-page or redesign, or `ambition: high`). The run plan has a
phase that outputs `.olympus/04-visual-direction.json` after the reference study and before the first
`design-engineer` phase, and `"E"` in `gates` (`verify.py --plan`). Once a build phase has run, `verify.py --project`
requires the record (schema `library/schemas/visual-direction.schema.json`).

## What counts as a direction

- **Rendered boards or comps**: generated boards (image model, Gate S for spend), comps from a design tool, or a
  photographic moodboard. At least two images in `.olympus/direction/`.
- Together they show: the first viewport at 390 and 1440 px, palette and type in use, the signature element (3D object,
  mascot, illustration system), the UI kit (components and data displays from the build plan) and the motion idea.
- **Not a direction**: prose, a wireframe, a hand-coded HTML or SVG sketch, a mood word list.

## Who approves

- **The owner** (default): show the boards, wait, and record the approval quote verbatim in both
  `00-owner-words.md` and `approval.quote`. `verify.py` checks the quote appears in the owner's words.
- **Unattended run only** (`unattended: true` in the run plan): the boards are scored against the reference with the
  same axes and floors as Gate G (`library/gates/impact/README.md`); `approval.by` is `impact-check` and
  `approval.comparison` names the passing comparison JSON. A failed comparison stops the run before any build.
