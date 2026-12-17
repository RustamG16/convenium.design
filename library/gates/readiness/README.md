# Gate R: readiness before every build

Owner, 12 Dec 2026: "Make this already a rule to check if the skills and like every setup is properly set up before
running any task. Agent should tell his skill set and how it's connected, and confirm before the build that all the
skills and the tools are working correctly." Incident record:
`library/knowledge/00-rules/incident-2026-12-12-convenium-az-preview.md`.

Gate R sits before the first build phase and before every later build phase (any `design-engineer` phase, previews
included). No build starts until the director has written `.olympus/03-readiness.json`
(`library/schemas/readiness.schema.json`, template `templates/03-readiness.json`) and shown the readiness table.

## Cross-host preflight

Use `verify.py --routes <project>` after planning. Mark named skills in the plan's `requested_skills` list. Adding a skill to the catalog makes it discoverable. Put it in an applicable phase or a role default to select it. Document its output in the skill map, regenerate with `project.py all` and run the library checks. Do not auto-load the whole catalog.

Every bundled skill needs the SHA256 of the file actually read, even when the host loads it by name. Use `proof.sha256` for readiness and `skill_sha256` for the application record. Codex can read a full bundled body by path with mechanism `codex-file`. A name or digest alone cannot establish application. Record three distinct rules and the corresponding real outputs. External plugins require the exact returned name. Report unavailable plugins as missing.

Run `verify.py --before-build <project>` before editing a site, including shell-driven edits. Codex installation uses `init_project.py <project> --codex`. Review the hook in Codex, open the target project as the workspace and confirm it is trusted. The project hook intercepts apply_patch under preview*, src and app. It does not intercept arbitrary scripts, other workspaces or spending. Gate S remains separate.

For cinematic projects use `verify.py --story <project>` before concepts. The fixture at `library/gates/olympus/story-fixture.json` illustrates the fields. Declare plan locales and service_ids to prevent silent omissions. Use proof_type interaction, comparison, artifact, walkthrough or excerpt for each demonstration. A cross-library copy_handoff declares skill_path and a project-relative JSON output. Schedule that output before the story and pass it into the story phase. It contains skill_sha256 of the loaded writer skill, buyer_intent, query_evidence, claim_source, review_status and a copy object with one draft per locale. Keep assumptions and pending reviews explicit. Before finishing, record the independent URL-only response in `.olympus/08-story-review.json` with scope rendered-only, first_impression, understood_offer, understood_connection, next_step, evidence, observations keyed by service ID and verdict. Get the responses before mapping them to IDs. A failure stays open. Run `verify.py --story <project> --finish`. Never manufacture observations, approvals or historical skill use.

## What the director checks and records

One entry in `checks` per build, or per group of builds with no owner checkpoint between them:

1. **Agents and skill sets.** For each agent that will work (design-director, design-engineer, independent-critic,
   any other covered role): its role file, and its skill set = the work-types row's `default_skills` for that role
   plus the phase skills. For each skill the mechanism and a **load proof**:
   - a skill installed as a plugin (anything with a colon, anything in `registry/external-skills.json`, and every
     library skill that is also installed as a plugin on this machine, such as `impeccable`, `emil-design-eng` and
     the `gsap-*` skills) is loaded with the **Skill tool**; the proof is `loaded_as`, the name the tool returned;
   - pasting (`prompt-included`) is accepted only for a library skill that is not installed as a plugin; the proof is
     the sha256 of the SKILL.md pasted in full. `prompt-included` for an installable plugin skill fails.
2. **Tools.** A command and its result for: `node`, `npm`, `browser` (Playwright or the browser tool), `npm:<pkg>`
   for every package of the row's `default_stack` installed in the build folder, and `generation-connector` when the
   plan has paid batches. A tool with `ok: false` stops the build until it is fixed.
3. **UI reference.** At least one library entry with `interface_reference: true` that serves the row's reference
   type, and the path of the written interface direction (`templates/03-interface-direction.md`: reference, ground
   and colours, type scale with sizes, structure, art framing, components, banned template tells). Scene or art
   directions from the owner are not an interface direction. The interface look comes from the approved reference;
   for cinematic sites the house default is `visapanda-hero-preview` (dark stage, glass panels, large light
   capitals, hairline structure, one accent) unless the owner approves another.
4. **Starter changes.** Every part of the starter the build brief removes (shader, canvas, motion system, cursor,
   preloader) with what replaces it. Removing without a replacement fails.
5. **Confirmation.** Collaborative run: `shown_to_owner` with the owner's acknowledgement, verbatim in
   `00-owner-words.md`. Unattended run: `director_confirmed` with a date.

## The readiness table (printed to the owner)

At the start of the run and before each build, the director prints:

| Agent | Role file | Skill | Kind | Loaded by | Proof |
|---|---|---|---|---|---|

then the tool table (tool, command, result, ok), the UI reference with its screenshots, the interface direction, and
the starter changes. Anything not working is fixed before the build, not reported after it.

## After the build: the critic comparison

An independent critic (`library/agents/independent-critic.md`, an agent that did not build) compares every preview
and build with the interface reference and the owner-named reference before the owner sees it, and records it in
`.olympus/08-critic-comparison.json` (`library/schemas/critic-comparison.schema.json`). Gate G
(`11-impact-gate.json`) is the final comparison of the finished build.

## Gate E and previews

A build waits for Gate E. A preview before Gate E runs only when the owner ordered it: the plan sets
`"preview_before_gate_e": {"quote": "<owner's words>"}` and marks those phases `"preview": true`. Readiness and the
critic comparison are still required for them.

## What verify.py checks

- `--plan`: a director phase that outputs `.olympus/03-readiness.json` before every `design-engineer` phase with no
  owner checkpoint between; an `independent-critic` phase (outputs `08-critic-comparison.json` or
  `11-impact-gate.json`) after every build and before the next owner checkpoint or publish phase; a declared
  `work_type_row` exists and matches the work type.
- `--project`, for every completed build phase: a readiness check that lists it and is dated before it ran (its
  skills-applied record date, else its outputs' time); the full skill set per role with accepted mechanisms and
  proofs; working tools; an interface reference and a complete interface direction; replacements for removed starter
  parts; the owner's acknowledgement; a skills-applied record with >= 3 rules for every default skill of the row per
  role that worked (design-director, design-engineer, and independent-critic once a critic phase ran); a critic
  comparison; Gate E approved, or an owner-ordered preview.
- Proof: `python library/gates/olympus/selftest.py` builds passing and failing projects for each rule.

## What a check cannot see

Whether the skill truly shaped the work (the record is evidence, not proof); whether the critic looked honestly;
whether the interface direction is good; whether the owner read the table before acknowledging it.

## The hook

`library/tools/readiness_hook.py` is a Claude Code PreToolUse hook, installed into a project by
`python library/tools/init_project.py <project>` (template `templates/claude-settings.json`; matcher
`Agent|Task|Write|Edit|MultiEdit`). In a project with `.olympus/` it blocks, with exit code 2 and a message that names
what is missing and how to produce it:

- a subagent whose `subagent_type` is `design-engineer`, or whose description or prompt asks to build, implement,
  code or develop a page, preview, site, section, hero, chapter or interface;
- a Write or Edit of a file under `preview*/`, `app/` or `src/` of the project;

unless `.olympus/03-readiness.json` parses with schema `convenium.readiness/1`, is newer than `00-run-plan.md`, and its
latest check gives design-director, design-engineer and independent-critic their identity (`model`, `memory_file`)
and every default skill of the row with an accepted load (plugin skills by the Skill tool, with `loaded_as`), and
names an approved style in `ui_reference.style`. It never blocks reads, research subagents, or writes inside
`.olympus/`. If the hook itself crashes it prints a warning and allows the action. The full record (tools, interface
direction, the owner's acknowledgement, dates against the build) is still checked by `verify.py --project`.
`python library/tools/readiness_hook.py --selftest` runs its pass, block and fail-open cases.

## Identity and style

Each agent entry carries `model`, `memory_file` (`library/agents/memory/<agent>.md`), `memory_last_entry` and the
printed `identity` block (`AGENTS.md` § Identity). `ui_reference.style` names an owner-approved style file in
`library/references/styles/` (a line `Approved by the owner: <date>`); the house default is
`cinematic-house-style.md`, and the interface direction's `## Reference` section cites it.
