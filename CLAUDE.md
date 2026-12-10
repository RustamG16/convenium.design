# CLAUDE.md

Entry point for Claude Code when this folder is attached for a website redesign. This file
carries **only** the read order and the host-specific mechanics. All doctrine is in
`AGENTS.md` — it is not duplicated here.

## Read order

Always read two files: this one and `ARCHITECTURE-ESSENTIALS.md` (the run, step by step, with
one pointer per step). Nothing else is read up front.

When a step starts, open only the section of `AGENTS.md` or `START-HERE.md` that the
essentials name for it. Open `ARCHITECTURE.md` for the full routing table, a
`library/doctrines/<name>/design.md` for a chosen doctrine, or a specific
`library/agents/<name>.md` before delegating, only when the current decision needs it.

Route skills from `library/registry/ROUTING-DIGEST.md`. Load a `SKILL.md` body only after the
routing decision, one per phase.

## Host mechanics — Claude Code

- **Skills** load from `.claude/skills/<id>/`. Invoke a skill with the **Skill tool**, not a
  `$name` token. Where `AGENTS.md` or an agent file writes `$reference-deconstruction`, that
  means "use the `reference-deconstruction` skill".
- **Agents** are in `.claude/agents/<name>.md` (8: `design-director`, `brand-strategist` + 6 specialists). A
  read-only specialist has no Write/Edit in its `tools:` list — respect that boundary.
- **Every skill the pipeline needs is bundled.** Use the `.claude/skills/` copy (or
  `convenium-design:<id>` when Convenium.Design is installed as a plugin), never a same-named
  personal or plugin skill: those differ between machines.
- **Tooling is stdlib Python and cross-platform.** `python library/tools/verify.py` is the one
  health check (`--project <path>` checks a project's six context files);
  `python library/tools/apollo.py attach <project>` connects a project, `doctor` checks this
  machine. The `scripts/*.ps1` files are thin wrappers kept for habit.
- **Rebuild the generated trees** after any `library/` change:
  `python library/tools/project.py all` then `python library/tools/verify.py`.
- **More host detail** (impeccable, agent frontmatter, ship console, mobile prompts):
  `AGENTS.md` § Claude Code host mechanics (detail).

## Do not

- Edit anything under `.claude/`, `.agents/skills/`, `.codex/agents/`, `ship/data/` — they are generated from `library/` and overwritten.
- Write project evidence into this repo. It goes in `<website-project>/.olympus/`.
- Touch `evidence/`, `handoffs/`, `public/media/`, or any `.olympus/`.

## For humans

See `USAGE.md` for the runbook — what the system does, the gates, the kickoff prompt, and how
to rebuild the projections.
