# CLAUDE.md

Convenium.Design: the design system that takes a business from its brand to a verified, built website.
Read only this file up front; open any other by section when a step needs it.

## State

A website project keeps its state in `<project>/.olympus/`: `00-run-plan.md` (the plan), `00-owner-words.md` (the
brief, verbatim). Never in this repository.

## Always

- The owner's words are the brief: quote them verbatim, re-read them at every step. `AGENTS.md` § The owner's words.
- Every gate is the owner's. Classify the request first: one row of `library/registry/WORK-TYPES.md`.
- Planner `opus`, builder `sonnet`, reader `haiku`. A build never starts in the session that wrote the plan; the
  critic is at least the tier that built.
- Never invent analytics, research, asset rights or browser checks. No secrets in this repository.
- Other standing rules: `ARCHITECTURE-ESSENTIALS.md` § Rules that apply at all times, opened when a decision
  touches one.

## The run

Trail `full`, or `abridged` only for a scoped change or repair to an approved design (`verify.py --plan`). Abridged
never skips `06-build-plan.md`, `DESIGN.md`, the finish review or Gate C.
When a step starts, open the `START-HERE.md` section named after its colon; nothing earlier.

1. Brand DNA and intake: First response
2. Run plan, checked: 0. Initialize
3. Reference study, before any stack or design decision: 0.5 Reference study
4. Audit: 1. Diagnose
5. Gate A, brief and frozen direction: Gate A
6. Cinematic work, visitor story checked: 1.5 Cinematic story
7. One direction, then a read-only critique: 2. Create the direction, then Critique the direction
8. Gate E, rendered direction: Gate E
9. Gate B, `04-decision.md`: Gate B
10. Asset manifest and build plan: 3. Plan assets and experience
11. Design system as numbers, before any layout code: 3.5 Commit the design system
12. Gate S, before paid or metered generation: Gate S
13. Gate R, `verify.py --before-build`: Gate R
14. Build in a fresh session, from the plan: 4. Implement
15. Author's QA: Pass one
16. Gate M, phone evidence at 320, 375, 390, 430 px: Gate M
17. Gate G, beside the reference: Gate G
18. Independent scored finish review: Pass two
19. Gate M again, then Gate C: Gate C
20. Handoff: Handoff

## Plugins

- Core (`.claude-plugin/`, installed by default): planner `design-director`, builder `design-engineer`, reviewer
  `site-critic`, skills in `.claude/skills/`.
- Extended (`extended/`): every other skill and agent. Install only when a run needs one.
- GSAP, Impeccable, Emil and Superpowers skills come from their own installed plugins.

## Editing this repository

Edit `library/` only, then `python library/tools/project.py all` and `python library/tools/verify.py`.
`.claude/`, `extended/`, `.agents/skills/`, `.codex/agents/` and `ship/data/` are generated.
Humans: `USAGE.md`.
