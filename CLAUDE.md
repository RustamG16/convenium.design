# CLAUDE.md

Convenium.Design: the design system that takes a business from its brand to a verified, built website.
Pointers only. Nothing else is read up front.

## State

A website project keeps its state in `<project>/.olympus/`: `00-run-plan.md` (the plan), `00-owner-words.md` (the
brief, verbatim). Never in this repository.

## Lane

Follow `ARCHITECTURE-ESSENTIALS.md` § The run, step by step. Open one row's pointer when that step starts.
`AGENTS.md` and `START-HERE.md` are opened by section, never whole.

## Plugins

- Core (`.claude-plugin/`): planner `design-director`, builder `design-engineer`, reviewer `site-critic`,
  and the skills in `.claude/skills/`. Installed by default.
- Extended (`extended/`): every other skill and agent. Install only when a run needs one.
- GSAP, Impeccable, Emil and Superpowers skills come from their own installed plugins.

## Editing this repository

Edit `library/` only, then `python library/tools/project.py all` and `python library/tools/verify.py`.
`.claude/`, `extended/`, `.agents/skills/`, `.codex/agents/` and `ship/data/` are generated.
Humans: `USAGE.md`.
