# Architecture essentials

Derived from `ARCHITECTURE.md` and `library/README.md` — do not add detail here;
add it there and re-summarise.

## What Convenium.Design is

One persistent Design Director takes a business from its Brand DNA to a verified, built
design — today a website or a brand identity — through explicit gates, activating a skill or
specialist only when its routing condition is true. It is not "run every
capability at once" — that failure mode is described at the end of `ARCHITECTURE.md`.

## Read order

`CLAUDE.md` is the only file read up front; it carries the run in short. This file is a reference, opened by
section only when a task needs it. When a step in the run
below starts, open only the heading it names. `ARCHITECTURE.md` (full routing table), a
`library/doctrines/<name>/design.md` and a `library/agents/<name>.md` are opened only when the
current decision needs them.

## Rules that apply at all times

- **Gates are the user's.** Gate A before concepts, Gate B before implementation, Gate C before
  anything is called final. Gate M (phone evidence, `mobile_gate.py` exits 0) on every trail,
  before the finish review and again before Gate C. Gate S before paid or metered generation. On design work, Gate E
  (rendered direction approved) before any build and Gate G (side by side with the reference, hard floors) before the
  finish review, Gate C and publication; Gate M, contrast and tests are hygiene, never quality.
- **The owner's words are the brief.** `.olympus/00-owner-words.md`, verbatim, re-read at each phase and after any
  context summary; how-to-run instructions never lower the product's ambition. `AGENTS.md` § The owner's words.
- **Classify the request first.** One row of `library/registry/WORK-TYPES.md` gives the trail, roles and skills.
  Its default stack and default skills apply without the owner naming them; the owner names them only to override.
  `AGENTS.md` § Classify the request first.
- **Reference first.** A named reference (or any new brand/site/page/redesign) gets a reference study, starting from
  `library/references/`, before any stack or design decision. `AGENTS.md` § Reference first.
- **Selection and use are separate.** `verify.py --routes <project>` lists the plan. Cinematic work needs a checked visitor story before concepts. Require `verify.py --before-build <project>` before code and a rendered comprehension check before finish. See `START-HERE.md` steps 1.5 and Gate R.
- **Skills and roles are evidenced.** Each phase starts its agent from the role file and loads its skill through the
  host mechanism or pasted in; `.olympus/skills-applied.json` records it. `AGENTS.md` § Activation protocol.
- **One direction, decided at intake.** Alternatives only on request.
  `AGENTS.md` § The direction rule.
- **The brief is read as written.** Creative freedom cancels intake; a refusal is a rejection
  to encode; "current" opens a research lane. `AGENTS.md` § Reading the brief.
- **Numbers before layout.** `DESIGN.md` carries real values, never "TBD", before any layout
  code. `AGENTS.md` § The design-system rule.
- **Plan first, agents on demand, one skill body per phase.** `00-run-plan.md` is checked
  with `verify.py --plan` before the first spawn; nothing runs that it does not name; a
  specialist never delegates. `AGENTS.md` § Activation protocol — plan first, agents on demand,
  one skill each. Route from `library/registry/ROUTING-DIGEST.md`; `AGENTS.md` § Token control —
  two-stage skill loading.
- **Default loadout, six files first.** Unless the plan says otherwise: `ui-ux`, `taste-skill`,
  `emil-design-eng`, `impeccable`, `mobile-web-app`, GSAP + Lenis motion, `visual-qa`; social reel via `video`; 3D assets and
  all media are produced in `../convenium-mediastudio` (Gate S). At most three subagents per run. Every
  new project gets its six context files before design work (`verify.py --project`).
  `AGENTS.md` § Default loadout.
- **Build from the plan in a fresh session.** `06-build-plan.md` is the design document.
  `AGENTS.md` § The build plan is the design.
- **Verify twice.** The author's pass, then an independent scored finish review. Loop limits
  (QA cycles, intake, audit cache, anti-loop): `AGENTS.md` § Loop bounds.
- **Never invent** analytics, research, asset rights or browser verification; no secrets in
  this repo; respect reduced motion. `AGENTS.md` § Safety and quality.
- **This repo is read-only during project work.** Project evidence goes in
  `<website-project>/.olympus/`. Do not hand-edit generated trees: `.claude/`, `extended/`, `.agents/skills/`,
  `.codex/agents/`, `.claude-plugin/`, `ship/data/`. Edit `library/`, then
  `python library/tools/project.py all` and `python library/tools/verify.py`.
- **Keep the console true.** A change to agents, skills, routing, doctrines or workflows also
  updates `library/registry/crew.json` / `workflows.json` in the same change.
  `AGENTS.md` § Required behavior.
- **Model tiers**: planner `opus` (brief, Brand DNA, routing, run plan, gates, scored critique),
  builder `sonnet` (implementation, assets, evidence), reader `haiku` (mechanical collection).
  A plan is never written by a reader; a build never starts in the session that wrote the plan;
  a critic is at least the tier that built. `AGENTS.md` § The model rule — which model for which goal.

## The run, step by step

Trail is `full` or `abridged`; abridged is only for a scoped change or repair to an approved design, never for a new
brand, site, page, redesign or high-ambition work (`verify.py --plan`). It never skips `06-build-plan.md`, `DESIGN.md`,
the finish review or Gate C. A scoped repair on a built site is abridged. Greenfield (no
existing page) starts at the questionnaire. Details: step 0.

| Step | What happens | Open |
|---|---|---|
| Brand DNA, intake | `brand-strategist` writes `.olympus/brand-dna.json` + `BRAND.md`; ask only what is still open | `START-HERE.md` § First response |
| 0 Run plan | `.olympus/` created, trail chosen, `00-run-plan.md` checked | `START-HERE.md` § 0. Initialize |
| 0.5 Reference study | `01-reference-study.md`, screenshots, stack decision | `START-HERE.md` § 0.5 Reference study — before any stack or design decision |
| 1 Audit | `01-audit.md`, observed vs inferred | `START-HERE.md` § 1. Diagnose |
| Gate A | approve the brief and the frozen direction block | `START-HERE.md` § Gate A — approve the brief |
| 2 Direction | `02-concepts.md`, one direction | `START-HERE.md` § 2. Create the direction |
| 2 Critique | `03-critique.md`, read-only score | `START-HERE.md` § Critique the direction |
| Gate E | rendered direction approved, `04-visual-direction.json` | `START-HERE.md` § Gate E — visual direction, rendered, before build |
| Gate B | user selects, `04-decision.md` | `START-HERE.md` § Gate B — select one concept |
| 3 Asset manifest, build plan | `05-asset-manifest.md`, `06-build-plan.md` | `START-HERE.md` § 3. Plan assets and experience |
| 3.5 Design system | `PRODUCT.md` + `DESIGN.md` as numbers | `START-HERE.md` § 3.5 Commit the design system — before any layout code |
| Gate S | approve asset spend, then asset production | `START-HERE.md` § Gate S — asset spend |
| 4 Implement | fresh session, from the plan | `START-HERE.md` § 4. Implement — from the plan, in a fresh session |
| 5 QA (author) | author's pass, `07-qa.md` | `START-HERE.md` § Pass one — the author's own |
| 5 Finish review | independent, scored, `10-finish-review.md`, `08-metrics.md` | `START-HERE.md` § Pass two — independent finish review |
| 5 Gate M | phone evidence at 320, 375, 390, 430 px | `START-HERE.md` § Gate M — phone evidence |
| 5 Gate G | build vs reference side by side, `11-impact-gate.json` | `START-HERE.md` § Gate G — comparative impact |
| Gate C | client review | `START-HERE.md` § Gate C — client review |
| 5 Handoff | `09-handoff.md` | `START-HERE.md` § Handoff |

(Gate M runs between the author's pass and the finish review, and again before Gate C; Gate G follows Gate M and
precedes the finish review.)

## Where things live

| Thing | Path |
|---|---|
| Source of truth (authored here only) | `library/` |
| Skills | `library/skills/<category>/<id>/SKILL.md` — one canonical kebab-case id per folder |
| Agents (host-neutral, 8) | `library/agents/` — `design-director` + `brand-strategist` + 6 specialists; each states its own activation conditions |
| Registry | `library/registry/skills.registry.json` · `ROUTING-DIGEST.md` (route from this) |
| Brand DNA (per client project) | `<project>/.olympus/brand-dna.json` · schema `library/schemas/brand-dna.schema.json` |
| Doctrines | `library/doctrines/` — direction input to the questionnaire |
| Classify the request (work type → trail, roles, skills) | `library/registry/WORK-TYPES.md` (from `work-types.json`) |
| Reference library (studied sites, techniques, gaps) | `library/references/` — `references.json`, `entries/`, `shots/` (local only), `techniques.md` |
| Default stack starter (cinematic and marketing sites) | `library/starters/cinematic-site/` |
| Catalogues (assets, UI, 3D) · gates · knowledge inbox | `library/catalog/` · `library/gates/` · `knowledge/inbox/README.md` |
| **Generated, disposable** | `.claude/` · `extended/` · `.agents/skills/` · `.codex/agents/` · `.claude-plugin/` · `ship/data/` |
| The ship console (crew = agents, ships = workflows) | `ship/index.html` — open in a browser, no build; see `ship/README.md` |
| Many sites at once | `templates/prompts/mobile-fleet-pass.md` (`ss-mobile-fleet`) |
| Rebuild the generated trees | `python library/tools/project.py all` |
| Check the repo / this machine | `python library/tools/verify.py` · `python library/tools/apollo.py doctor` |
| Connect a project | Claude plugin (`.claude-plugin/`) or `python library/tools/apollo.py attach <project>` |
| Project artifacts (never in this repo) | `<website-project>/.olympus/` |

## Hosts

`AGENTS.md` is the single doctrine for both hosts. `CLAUDE.md` and `PROMPT.md` carry only the
host-specific mechanics. `USAGE.md` is the human runbook.
