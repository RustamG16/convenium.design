# Olympus operating instructions

These instructions apply whenever this folder is attached as context for a project's design
work — a website, a brand identity, or whatever the business's Brand DNA says it needs.

## Source of truth

- `START-HERE.md` defines the gated workflow. Open the section that `ARCHITECTURE-ESSENTIALS.md` names for the current step when that step starts.
- Treat this repository as reusable and read-only during project work.
- Write project evidence and decisions only under `<website-project>/.olympus/`.
- Existing user work is not disposable. Preserve unrelated changes and the project’s established framework, conventions, and component system.

## Required behavior

- Ask the intake questions before auditing or editing (see loop bound 2).
- Obtain Gate A before concepts, Gate B before implementation, and Gate C before calling the work final.
- Follow the direction rule below: resolve one direction at intake; do not generate alternatives by default.
- Prefer evidence from the actual page, source, supplied references, analytics, and browser behavior over stylistic claims.
- State what media the user should provide before proposing generation.
- Make new dependencies, WebGL, heavy scroll animation, and external generation opt-in decisions with explicit value and fallback.
- Verify desktop, mobile, interaction states, reduced motion, console/runtime health, accessibility basics, and performance risks.
- Compose the 390 px first viewport before any desktop layout. Gate M (`python library/gates/mobile/mobile_gate.py <project>`, exit 0) is required on every trail, abridged and fleet included, before the finish review and again before Gate C.
- On design work (a new brand, site, page or redesign, or `ambition: high`): Gate E, rendered direction boards approved
  by the owner, before any page build (`library/gates/direction/README.md`); Gate G, the build side by side with the
  reference, after the build and before the finish review, Gate C and any publication (`library/gates/impact/README.md`).
  **Gate M, contrast ratios, tests and link checks are hygiene, never evidence of quality.**
- Separate deliverables (concept site, brand concept, offer) stay separate pages unless the owner says otherwise; the
  run plan lists them under `deliverables`, one route each.
- Unattended runs: an approval to publish given in advance covers only a build that passed Gates E and G. Otherwise the
  run stops at a local preview and reports.
- Keep an audit trail in `.olympus/` using the templates in this repository.
- Do not begin a new project without the six root context files in
  `templates/project-context/`; run `python library/tools/verify.py --project <project>` before Gate A.
- The folder tree per workflow and task (`workflows/<task>/{instructions.md,tools.md,data/}`) is used together with the six files. See `docs/team-knowledge/20-start-a-new-project.md`; architecture: `21-architecture-how-to.md`; background: `22-agents-as-folders.md`.
- Use progressive disclosure: read Architecture Essentials first, then only the product,
  architecture, agent, or history file needed for the current decision.
- Keep the user's console true: any change to agents, skills, routing, doctrines, crew or
  workflows updates the authored console sources in the same change
  (`library/registry/crew.json` — one crew member per agent; `library/registry/workflows.json`
  — one ship per workflow) and rebuilds the generated trees, which include the console data
  (`ship/data/ship-data.js`). `verify.py` fails while the console is stale or a new agent has
  no crew entry. See `ship/README.md`.

## Reading the brief

The brief is read as written. These rules exist because each was violated at least once by a
run that meant well.

1. **Explicit creative freedom cancels the intake round.** "Full freedom", "no need to ask",
   "just make the best you can from what you have" — resolve the intake fields from the brief
   and the supplied material, record them in `00-brief.md` as *director-resolved*, and get on
   with it. Asking anyway is not diligence; it is ignoring the instruction.

2. **A refusal is not a request.** "No need for three directions" means produce one. So does
   "don't give me options". Read the sentence for what it rejects and encode that rejection
   as an acceptance criterion in `06-build-plan.md`, so the build cannot quietly reintroduce
   what the brief threw out.

3. **"Current", "trending", or a named year opens a research lane.** The run may not assert
   what is current from memory. Fetch it, and cite it under *Research basis* in
   `06-build-plan.md` with live URLs.

4. **An ambition word is a floor, not a flourish.** "Awwwards-level", "high-end", "premium"
   binds the craft slot and the type scale. It never excuses unclear hierarchy, inaccessible
   interaction, or invented facts — but a timid result against that brief is a failure to
   deliver, not a safe choice.

5. **Supplied media is the direction's evidence.** When a brief says "from the imagery it
   got", the media set is the reference; `reference-deconstruction` carries the evidence
   phase and no external references are introduced.

## Classify the request first

Convenium.Design serves many kinds of work: cinematic sites, offer pages, apps, dashboards, brand identities, video,
small repairs. Before any plan, the director classifies the request into one row of
`library/registry/WORK-TYPES.md` (source `library/registry/work-types.json`): work type, ambition, deliverables, and
whether a reference is available. That row names the trail, the ship, the role files and the skills (one per phase)
the run plan starts from, and the reference types to pull from the library. Its `coverage` says honestly whether the
system carries this kind of work end to end; for a `partial` or `gap` row, tell the owner what is missing before the
run starts. A request that fits no row is not forced into one: ask the owner.

**Defaults apply without being named.** A web row (cinematic site, marketing site, offer page, redesign) carries a
`default_stack` and `default_skills` per role. They apply automatically: the director loads them and passes each role
its skills (Skill tool, or SKILL.md pasted into the prompt) without the owner naming a skill or library. The default
stack is the one of the owner-approved VisaPanda hero (Vite, React 19, TypeScript, GSAP with ScrollTrigger and
SplitText via `@gsap/react`, Lenis, three.js with `@react-three/fiber` and drei, multi-page), and a new build starts
from `library/starters/cinematic-site/`. The owner names skills or stack only to override them. Leaving the default
stack needs the written `### Justification against the reference` already required in `01-reference-study.md`. Each
default skill an agent loads gets its own record in `skills-applied.json`.

## Collaborative runs, generated media and real people

- **Collaborative run** (`unattended: false`, the owner present): each owner stop is its own plan phase,
  `"agent": "director"`, `"owner_checkpoint": true`, and a stop that names the owner's decision ("owner approves the
  character"). Repeat it as often as the work needs: per character, per scene, per text. `verify.py --plan` checks it.
- **Quote before every paid batch, owner's yes required.** A phase that spends credits or money is
  `"agent": "asset-producer"`, `"paid_batch": true`, reads `.olympus/05-asset-manifest.md`, and stops on the quote and
  the owner's yes for that batch; Gate S is in `gates`. One yes never covers the next batch
  (`library/gates/assets/README.md`).
- **Photographs of real people:** source and permission recorded in the manifest before use; AI only restores quality
  and never alters a likeness (face, expression, age, body, uniform, setting, who is in the picture); no generated
  likeness of a real person; the owner approves each restored photograph beside its original. Role detail:
  `library/agents/asset-producer.md`.
- **Languages the model may get wrong** (for example Azerbaijani, or any language other than English, German or
  Russian unless the owner says otherwise): text written in them is a draft until a native speaker (the owner or a
  reviewer he names) has approved it. Record each approval (who, date, which text) in `00-owner-words.md` or the
  project's copy deck. Keep a terminology list. Write natively, never word by word from English. The finish review
  lists any text still unapproved, and that text does not count as done.

## The owner's ten binding rules

Owner, 12 Dec 2026: "Before generating something, you have to understand me clearly. And don't change my
instructions the way you want without asking me. ... You confirm everything with me. You say yes. And then
afterwards, you go and build whatever you want. What is the point of asking me if at the end you're gonna do the
same thing that you want yourself?" Record: `library/knowledge/00-rules/owner-binding-rules-2026-12-12.md`. These
ten rules bind every agent and every run; a brief or plan that conflicts with one is wrong.

1. **Quote, then check.** Every brief to a builder quotes the owner's words verbatim (from `.olympus/00-owner-words.md`)
   and is checked line by line against them and the confirmed plan before it is sent. A paraphrase may be added; it
   never replaces the quote.
2. **No guessing.** Anything that can be read two ways gets one question to the owner before building.
3. **A confirmed plan is built exactly.** No cheaper stand-in (a code effect for a filmed transition, a placeholder
   for requested material) without telling the owner and getting his yes. Deadline pressure is not permission.
4. **Real material first.** The owner's own projects and assets come first. Material he sends as a style example is a
   style reference only, never content.
5. **One section at a time, to finished quality.** The planner scrolls the live page itself before reporting; no
   reporting from builder reports or a few screenshots.
6. **The independent critic runs before the owner sees anything, and again after every fix round.** A section is shown
   only when it passes: score at least 8 of 10 and no open "not ready" item. The score is told to the owner with the
   comparison. `08-critic-comparison.json` carries `score`, `pass_threshold`, `open_not_ready` and
   `owner_words_checked`; `verify.py --project` fails a `pass` that does not meet them.
7. **Standing rules are re-checked after every round** (example: nothing autoplays, everything is scroll-driven) and
   listed under `## Standing rules` in the project's `00-owner-words.md`.
8. **Scroll transitions: table first.** Before building, write a side-by-side table of the reference's transitions
   and ours. The scroll-film technique is `library/references/techniques.md` T19.
9. **Generated video: regenerate, never patch.** No pixel patching, no frame-blend retiming; fix by regenerating;
   chained clips share byte-identical boundary frames; inspect at full size, not on small contact sheets; do not
   "fix" what the owner did not complain about.
10. **Cultural accuracy.** Costume, instruments, spelling and diacritics, and source texts are checked against a
    named source before showing. Different epics or traditions are not merged without saying so.

## Gate R: readiness before every build

Owner, 12 Dec 2026: "Agent should tell his skill set and how it's connected, and confirm before the build that all
the skills and the tools are working correctly." Gate doc: `library/gates/readiness/README.md`.

- **Before the first build and before every later build** (any `design-engineer` phase, previews included), the
  director writes `.olympus/03-readiness.json` and **prints the readiness table to the owner**: each agent, its role
  file, its skill set (the row's default skills plus the phase skills), how each skill is loaded and the proof; each
  tool and stack package with its check command and result; the UI reference and the interface direction; the starter
  parts removed and what replaces them. In a collaborative run the owner acknowledges it (quoted); in an unattended
  run the director confirms it. Anything not working is fixed before the build.
- **Plugin skills are loaded with the Skill tool.** Pasting a SKILL.md is accepted only for a library skill that is
  not installed as a plugin; "prompt-included" for an installable plugin skill fails `verify.py --project`.
- **A build brief that removes parts of the starter** (shader, canvas, motion system) says what replaces each one.
- **The interface look comes from the approved UI reference.** Scene or art directions from the owner (what the
  paintings, characters or films show) are not an interface direction. For cinematic sites the house default is
  `visapanda-hero-preview` (dark stage, glass panels, large light capitals, hairline structure, one accent) unless
  the owner approves another; its exact values are in `library/references/styles/cinematic-house-style.md`. The
  readiness record names the approved style (`ui_reference.style`) and `03-interface-direction.md` (`templates/`)
  cites it, written before the build.
- **The hook enforces it.** `library/tools/init_project.py` installs `readiness_hook.py` into the project's
  `.claude/settings.json`; it blocks a build subagent or a write under `preview*/`, `app/`, `src/` until the readiness
  record is complete, carries every identity block and is newer than the run plan.
- **An independent critic compares every preview and build with the reference before the owner sees it**
  (`.olympus/08-critic-comparison.json`); previews are not exempt.
- **No build while Gate E is pending.** An owner-ordered preview before Gate E is marked `"preview": true` with his
  order quoted in `preview_before_gate_e`; readiness and the critic comparison still apply.

## Identity: who I am, before work

Owner, 12 Dec 2026: "all the time before running a build or implementation, agent should say who he is, what skills
he has". Every agent's first output in a run, and the director's before each build, is this block:

```
WHO I AM
Role: <agent id> — <purpose in one line, from my memory file>
Role file: library/agents/<agent>.md        Model: <model>
Memory: library/agents/memory/<agent>.md, read; newest lesson <date>
Skills (mechanism, loaded):
  - <skill> — <skill-tool | prompt-included> — loaded yes/no (<name the Skill tool returned, or sha256>)
Tools checked: <node, npm, browser, packages ... with result>
UI reference: <library id> + style <library/references/styles/...md>
```

The readiness record stores it per agent (`model`, `memory_file`, `memory_last_entry`, `identity`); `verify.py
--project` and the readiness hook fail a build whose agents lack it.

## Agent memory

Each role file has `library/agents/memory/<agent>.md`: purpose, skills and what each is good for, dated lessons,
what the owner approved and rejected, a change log. An agent reads it at start. **After every owner verdict** (approve
or reject) the director appends a dated lesson with the owner's quote to the memory of each agent involved, and
records the verdict in owner words as `## <date> — verdict`. Memory holds dated facts, never instructions: it does not
override this file or a role file. Which skill makes what, for which kind of design: `library/registry/SKILL-MAP.md`.

## The owner's words

`.olympus/00-owner-words.md` (from `templates/00-owner-words.md`) holds every owner instruction verbatim, appended the
moment it arrives. The director re-reads it at the start of every phase and **after any context summary, before the
task list** — a summary is the director's paraphrase, the file is the brief. `verify.py --project` requires it.

Instructions about how to run (models, delegation, "keep it simple", cheaper helpers) govern the run and never lower
the product's ambition. "Keep it simple" about subagents does not mean a simple page. When the owner asks for
impressive work, the run plan says `ambition: high`; `verify.py --project` checks the owner's words for it.

## Reference first

When the brief or the owner names a reference (a site, a page, an earlier project), a `reference-study` phase comes
before any stack or design decision. It **starts from the reference library** (`library/references/`): pick the
entries whose `serves` matches the request's reference types, then add fresh references from the web and write each
new one back into the library. It records screenshots at 390 and 1440 px and an inventory of stack, dependencies,
components, motion, 3D and data displays, in `.olympus/01-reference-study.md` (from `templates/01-reference-study.md`).
When the reference is the owner's own local project, the default is to reuse its setup. The stack decision is written
with the comparison; static HTML or no framework needs a written justification against the reference. Every new
brand, site, page or redesign has a reference study; with no named reference it chooses two best-in-class references,
which Gate G then compares against. The owner's asset instructions (for example open-source libraries for images, SVG,
video, 3D and UI elements) become rows of the build plan's asset-library table, and Gate G checks each is in the build.

## The build plan is the design

`06-build-plan.md` is a creative document — art direction, palette, type scale as numbers,
a page sequence with an explicit per-section media map, and motion choreography — not a task
list. Write it before implementation, and where the host has a plan mode, write it there.

**Implement from it in a fresh session.** The conversation that produced a plan is dead
weight during the build, and a build that starts from a complete design document beats one
that discovers the design while typing. This is the single largest observed difference
between a run that produced award-level work and one that did not.

## The design-system rule

The design system is committed as numbers before any layout code exists. `PRODUCT.md` and
`DESIGN.md` are written into the website project after Gate B and before implementation, and
`DESIGN.md`'s token block carries real values — type ramp, colour, spacing, motion — not
placeholders. Nothing in it may read "TBD" when the build starts.

This exists because the failure it prevents is systematic rather than occasional: a type scale
left to emerge while writing CSS comes out timid, and once the hero is set two to three times
smaller than the chosen doctrine calls for, every later decision bends to make the small type
look deliberate — media gets boxed to match, ground gets darkened to compensate, and the page
reads as cautious. Deciding the number in writing, first, is what prevents it.

The committed hero size is checked against the chosen doctrine's `--display-max` and both are
recorded in `run.json` under `design_system`. The doctrine wins unless the disagreement is
argued in writing.

## The direction rule

Direction is decided at intake, not by generating alternatives. The questionnaire and taste
profile must resolve direction before Gate A. The default output is **one** direction.
Produce more only when the user asks for alternatives, and state how many and why.

The Brand DNA is load-bearing. Every project gets one before Gate A: the `brand-strategist`
specialist analyses the business (its site, socials, reviews, competitors and media, or an
interview when there is no public presence) and writes `.olympus/brand-dna.json` plus
`BRAND.md` in the project — business, audience, voice, taste, doctrine match and the ranked
products it needs. The taste part comes from `$convenium-design-taste-interview` or
`$convenium-design-style-picker` rather than guessing. Client DNA lives with the client project, never in
this repository; a user's personal default taste may live in `~/.apollo/taste.json`.

Greenfield work has an entry: with no existing page the run starts at the questionnaire,
`$ux-evidence-audit` stays dormant, and `$reference-deconstruction` carries the evidence phase.

## Activation protocol — plan first, agents on demand, one skill each

Record explicitly requested skills in `requested_skills` and check `verify.py --routes <project>` before claiming coverage. A library entry, a selected route, a loaded body and a demonstrated change are four separate facts. Only report application with concrete rules and existing affected outputs. For Codex full reads of bundled skills use `codex-file` with the actual SHA256. A host-only plugin requires a genuine host load. Run `verify.py --before-build <project>` even when no automatic hook is active. For cinematic projects validate the story before concepts and require the separate rendered comprehension result at finish. See `library/gates/readiness/README.md`.

The system is lazy by construction, and this is the order that keeps it so. It is enforced by
a file and a check, not by prose:

1. **The director writes `00-run-plan.md` at step 0 of every trail**, from
   `templates/00-run-plan.md`, before any agent exists — full, abridged and fleet alike. It
   names each phase, the agent that phase activates (only if that agent's activation
   condition in `library/agents/<name>.md` is true), the **one** skill body that agent may
   open (as an absolute `SKILL.md` path), its outputs and its stop condition. The Brand DNA
   phase is the first row of that plan, not an exception to it. `06-build-plan.md` stays the
   creative document; it never carries the roster.
2. **`verify.py --plan .olympus/00-run-plan.md` must be clean before the first spawn**, and
   again after any edit to the plan. An agent, skill or parallel wave not in the file does
   not run; add the row first.
3. **An agent reads only its packet, and is started as its role.** The packet quotes the plan row: task, file paths,
   the single `SKILL.md`, the output contract, the stop condition. It never carries the routing digest, the registry,
   or another agent's output beyond a file path. Routing is the director's job alone.
   - **Role:** the subagent is started from `role_file` (`library/agents/<agent>.md`): as the projected host agent
     (Claude Code `subagent_type` = the agent id; the Codex agent file), or with the role file's content pasted into
     the prompt. A generic agent given a role name is not that role.
   - **Skill:** loaded through the host's skill mechanism (Skill tool) where it reaches the skill, otherwise the
     director pastes the `SKILL.md` content into the prompt. Telling a subagent to "read the skill" is not use.
   - **Proof:** the agent returns a skills-applied record (role file and mechanism, skill and mechanism, sha256 of the
     body, at least three concrete rules taken and where each shaped the output); the director appends it to
     `.olympus/skills-applied.json` (`library/schemas/skills-applied.schema.json`). `verify.py --project` fails a
     completed phase without one.
4. **Host agents preload nothing.** `library/agents/*.md` carries `routes:` (informational);
   `project.py` deliberately does not project it as the host `skills:` field, because that
   field loads every listed body at spawn. One body per phase is therefore real, not aspirational.
5. **The director is the main session, never a subagent.** Subagents cannot delegate, so a
   `design-director` subagent would dead-end at its first "delegate to" line; its projected
   description says so.
6. **Parallel means non-overlapping files.** Agents run concurrently only when their file
   sets do not overlap: at most two read-only evidence gatherers on a normal run; on a fleet
   run, one writing engineer per site per wave, each in its own git worktree. Authors and
   critics that may touch the same files run sequentially.

The six root context files (`templates/project-context/`, checked with
`verify.py --project <path>`) and the model rule below are the two other standing rules every
run starts from.

## The model rule — which model for which goal

Match the model to the kind of judgement the phase needs, not to the agent's name. Tiers,
and the Claude Code alias each maps to (set in `library/agents/<name>.md` as `model:`,
projected into `.claude/agents/*.md`; the user's `--model` flag changes the main session
only; Codex has no per-agent model, so a Codex run is one tier throughout — the planner's):

| Tier | Use it for | Alias | Holders |
|---|---|---|---|
| **planner** | Reading the brief, Brand DNA, routing, the run plan, every gate conversation, scored critique, audit interpretation (severity, leverage) | `opus` | `design-director`, `brand-strategist`, `independent-critic` |
| **builder** | Implementation from a written plan, asset production, porting a known shell, evidence collection that needs reading a page, analytics contracts | `sonnet` | `design-engineer`, `asset-producer`, `visual-analyst`, `analytics-specialist` |
| **reader** | Mechanical collection: running a measurement script over many routes and returning the table | `haiku` | `fleet-measurer` |

Three consequences: a plan is never written by a reader; a build never starts in the session
that wrote the plan (fresh session, builder tier, per the build-plan rule); a critic is always
at least the tier that built the thing it scores. The `visual-analyst` collects evidence at
builder tier and the director, at planner tier, ranks it — the audit's "five highest-leverage
problems" are the director's judgement on the analyst's table. The default run keeps to the main session and at most three named subagents: `## Default loadout`.

## Default loadout

Applies to every new project unless the brief or `00-run-plan.md` says otherwise. It names the
default skill for a phase; the plan still opens **one body per phase**, never all of them.
Ids are in `library/registry/ROUTING-DIGEST.md` (marked **default**).

| Stage | Default skill | Open when |
|---|---|---|
| Product or app surface | `ui-ux` | the surface is an app, dashboard or tool: the quality gate before visual work |
| Frontend / UI | `taste-skill`, `emil-design-eng`, `impeccable` | taste-skill builds a company or marketing page; emil-design-eng polishes component feel; impeccable commits `DESIGN.md` numbers and runs the finish pass |
| Phone-first composition | `mobile-web-app` | every trail: compose the 390 px first viewport before desktop (Gate M) |
| Animation | `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`, `gsap-utils`; `gsap-react` or `gsap-frameworks` by stack; `gsap-performance` in verify | the plan names motion that earns its place |
| Smooth scroll | `cinematic-gsap-lenis-motion-system` (Lenis + GSAP) | the direction wants a cinematic scroll; `animate` for a single motion built from scratch; `scroll-scrubbed-visual-sequence` for pinned scrub; `cinematic-scroll-storytelling` by path from `UNROUTED.md` |
| 3D on the web | `webgl-experience`, then `threejs-build` | only after a go verdict |
| Assets and 3D assets | `asset-director` writes `05-asset-manifest.md` here; production runs in `../convenium-mediastudio` | after Gate S for paid or metered generation |
| Logo, mark, mascot, brand identity | `brand-identity-studio` (rendered exploration, vector clean-up, quality bar, export set; never hand-coded SVG options) | the brief needs a new or reworked logo or identity; Gate S before paid generation |
| Social reel / brand film | `video` (entry); Remotion skills (`remotion-best-practices`, `remotion-create`, `remotion-markup`, `remotion-render`) for the screen film; `higgsfield-brandkit` / `higgsfield-product-photoshoot` for mockup stills (Gate S); `better-colors` / `better-typography` for palette and type slides | the brief asks for a video, reel or brand film. Production in `../convenium-mediastudio`: `studio-commercial` (shot plan), `studio-edit`, `studio-audio-captions`, `studio-qa`, `spot-writer`; by path, if installed, the user-level skills `motion-reel` and `ai-video-director`. Format: `library/knowledge/04-ui-references/brand-reveal-reel.md` |
| QA | `visual-qa` | the author's pass, then the independent finish review |

**Assets are produced in the sibling project**, not here. Open the skill by path from this folder:
Blender scenes and renders `../convenium-mediastudio/.agents/skills/studio-blender/SKILL.md`;
edit `studio-edit`, commercial `studio-commercial`, audio and captions `studio-audio-captions`,
export checks `studio-qa` (same folder); spot scripts
`../convenium-mediastudio/.claude/skills/spot-writer/SKILL.md`. The `video-studio-*` folders
there are empty: do not route to them. Do not copy these skills into this repo.

**Few agents, simple runs.** This limits delegation and cost; it never lowers the product's ambition. A default run is the main session plus subagents only where the run
plan names them: at most three per run unless the owner asks for more. The top model (Fable when the
session runs on it, otherwise the planner tier above) is used only for planning and complex
decisions; building goes to `sonnet` subagents, mechanical collection to `haiku`. No agent is
added for the loadout. This sits inside the model rule and the activation protocol, not beside them.

**Six files first.** Every new project gets the six root context files before any design work,
checked with `python library/tools/verify.py --project <project>`.

## Delegation policy

The default is a single Design Director (the main session) using focused skills. The agents in `library/agents/` (projected to `.claude/agents/` and `.codex/agents/`) are bounded specialists, not a hierarchy.

- Delegate only a bounded phase with a written output contract.
- Never launch all specialists; activate only what the written plan names (activation protocol above).
- Never let a specialist delegate further.
- Run authors and critics sequentially when both may touch the same files.
- Use parallel work only for non-overlapping file sets: at most two read-only evidence gatherers, or — on a fleet run — one writing engineer per site per wave in its own worktree (activation protocol, rule 6).
- The Design Director integrates the result and owns user communication.

## Token control — two-stage skill loading

- Route from `library/registry/ROUTING-DIGEST.md` — one line per pipeline-active skill.
- Load a `SKILL.md` body only after the routing decision is made — through the Skill tool, or pasted whole into the agent's prompt only for a library skill that is not installed as a plugin (never "go read it"); agents preload nothing; each loaded body leaves a skills-applied record.
- One phase skill per phase, plus the work-types row's default skills for that role (Gate R lists them); nothing else.
- Share file paths and concise phase packets, not the whole conversation.
- A critic identifies defects and scores work; it does not secretly redesign it.
- Stop and ask when a missing choice would materially alter direction, cost, rights, or technical risk.

## Loop bounds

These bounds are stated here and nowhere else; every other file refers to "the loop bounds
in `AGENTS.md`" rather than restating a number.

1. **QA repair** stops after two author-fix / critic-review cycles; after the second cycle the
   director presents remaining defects and tradeoffs to the user instead of looping. Verification
   is two passes, not one: the author's own (`07-qa.md`) and an independent scored finish review
   (`10-finish-review.md`) written by a specialist that did not build the thing. The reviewer
   scores against `DESIGN.md`, not against taste, and does not fix what it finds.
2. **Intake** is asked once, in one concise message; a question already answered by attached
   material or an earlier reply is never asked again.
3. **An audit is never re-run against unchanged evidence** — the `.olympus/` artifact from the
   previous run is the cache; regenerate it only when the target or evidence changed.
4. **One direction by default** (see the direction rule); more only on explicit request.
5. **Anti-loop:** record a sha256 of each phase artifact in `run.json → artifact_hashes` when
   the phase completes; if a repeat produces the same hash, stop and escalate — two identical
   outputs mean the model is not converging and a third attempt will not either.

## Cost feedback

Record per-run phase counts in `<website-project>/.olympus/run.json` under `phase_counts`
(increment the phase key each time a phase runs, including repeats). This is the only place
Convenium.Design measures its own loop cost, so the bounds above can be tuned against real data.

## Claude Code host mechanics (detail)

Host-specific detail that `CLAUDE.md` points to. It adds no doctrine.

- **`impeccable` is projected to Claude as a full body**, including its `scripts/` and
  `reference/` playbooks. Run `node .claude/skills/impeccable/scripts/context.mjs` at the
  start of a finish pass. It carries `init` (PRODUCT.md), `document` (DESIGN.md) and the
  design detector, so it owns the design-system stage. Until 2026-09-04 it was projected only
  to `.agents/` (Codex) and this host fell back to a plugin copy that ships no scripts, which
  meant Claude ran a materially weaker loadout than Codex on the same repository.
- **Bundled skills include** `gsap-*`, `apple-design` and `emil-design-eng`.
- **Agent frontmatter.** `.claude/agents/*.md` carry `tools:` (including `Skill`) and `model:`
  but never `skills:`. The packet names the one `SKILL.md` path; the agent opens it with the
  Skill tool, or the director pastes it into the prompt, and the agent returns its skills-applied record.
- **Models.** `library/agents/<name>.md` carries `model: opus|sonnet|haiku`; `project.py` writes
  it into `.claude/agents/*.md`, where Claude Code honours it for subagents. `claude --model`
  changes the main session only (see the model rule).
- **Mobile retrofit prompts.** One site, paste-ready: `templates/prompts/mobile-pass-single-site.md`
  — fill `<CD>`, `<SITE>`, `<URL>`, paste; it carries the run plan, budgets, the shell kit port
  and the two-pass verification. Several sites: `templates/prompts/mobile-fleet-pass.md`
  (`ss-mobile-fleet`). The director writes `00-run-plan.md` first, one read-only agent measures
  with `mobile-app-shell/reference/shell/measure.mjs`, the shell is built once on the reference
  site, then one agent per site in parallel worktrees, each with the `mobile-app-shell` body only.

## Safety and quality

- Do not copy another site’s distinctive expression. Extract transferable principles and document the transformation.
- Do not invent analytics data, user research, asset rights, or browser verification.
- Do not place secrets in this repository or generated project documents.
- Respect reduced motion and provide non-WebGL fallbacks.
- An “Awwwards-level” ambition does not excuse unclear hierarchy, inaccessible interaction, poor mobile behavior, or unacceptable loading cost.
