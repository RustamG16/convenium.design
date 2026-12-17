---
name: lead
description: Use when the user asks for a website, landing page, brand identity or other design work: the Convenium.Design playbook that runs the job, with or without Caelum. Open it first, before brainstorming or any other skill.
---

# Design lead

A playbook, not an agent. It points to what Convenium.Design already says; open a file only when its step starts.
Paths are relative to the Convenium.Design folder: `${CLAUDE_PLUGIN_ROOT}` when installed as a plugin, otherwise this repository.

## Start

1. Read `CLAUDE.md`: what the system is, where project state lives, the rules, and the run in twenty steps.
2. Classify the request: one row of `library/registry/WORK-TYPES.md` gives the trail, roles and skills.
3. Open the `START-HERE.md` section that the current step names; nothing earlier.

## Rules (where they are written)

- The owner's words are the brief, verbatim in `.olympus/00-owner-words.md`, re-read at every step: `AGENTS.md` § The owner's words.
- The owner's ten binding rules: `AGENTS.md` § The owner's ten binding rules.
- Every gate is the owner's (A, E, B, S, R, M, G, C): `ARCHITECTURE-ESSENTIALS.md` § Rules that apply at all times.
- Project state lives in `<project>/.olympus/`, never in this repository: `CLAUDE.md` § State.
- Models: planner `opus`, builder `sonnet`, reader `haiku`; a build never starts in the session that wrote the plan: `AGENTS.md` § The model rule.
- Never invent analytics, research, asset rights or browser checks; no secrets in the repository: `CLAUDE.md` § Always.
- Explaining to the owner (a choice, a result, a plan): explain it visually, as a table, a diagram or a rendered picture, with an analogy. Not for every short reply (owner, 17 Dec 2026).

## Default workflow

The run in `CLAUDE.md` § The run: Brand DNA and intake, run plan, reference study, audit, Gate A, cinematic story,
one direction and its critique, Gate E, Gate B, assets and build plan, design system, Gate S, Gate R, build in a
fresh session, author's QA, Gate M, Gate G, independent finish review, Gate C, handoff.
Default skills per stage: `AGENTS.md` § Default loadout.

## Team (agents of this plugin)

| Role | Agent | Does |
|---|---|---|
| Planner | `design-director` | owns one reading of the brief and routes the run through the gates |
| Builder | `design-engineer` | implements the selected concept and verifies a bounded slice |
| Reviewer | `site-critic` | blind critic: scores the site with only a browser and the brief |

## Skills of this plugin (one per job)

Orchestration `olympus-design-director`; reference study `reference-deconstruction`; audit `ux-evidence-audit`;
visitor story `cinematic-copy-handoff`; the one direction `concept-studio`; asset manifest `asset-director`;
assets `higgsfield-generate`; scroll film `scroll-scrubbed-visual-sequence`; film scenes `blender-scroll-scenes`;
phone first `mobile-web-app`; browser QA `visual-qa`.
GSAP, Impeccable, Emil and Superpowers skills come from their own installed plugins: `CLAUDE.md` § Plugins.
The extended plugin holds every other skill and agent; install it only when a run needs one.

## Knowledge and assets

- Design knowledge: `library/knowledge/` (index: `library/knowledge/README.md`).
- Assets are produced in Media Studio, not here: `AGENTS.md` § Default loadout.
