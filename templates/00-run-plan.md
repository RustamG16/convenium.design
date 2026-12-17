# 00 — Run plan (the activation plan)

Written by the director at step 0 of **every** trail, before any agent exists, and checked with
`python <Convenium.Design>/library/tools/verify.py --plan <this file>` before the first spawn.
`06-build-plan.md` stays the creative document; this file is the roster. An agent, a skill body
or a parallel wave not in this file does not run — update the file first, re-check, then spawn.

`agent` is a sanctioned agent id or `director` (the main session). `role_file` is the absolute path of
`library/agents/<agent>.md`: the subagent is started **from it** (host agent type, or its content pasted into the
prompt), never as a generic agent wearing the label. `skill` is **one** registered skill id, or `null`. `skill_path`
is the absolute `SKILL.md` path; the body is loaded through the host's skill mechanism or pasted into the prompt —
telling an agent to "read the skill" is not use. Each phase returns a record for `.olympus/skills-applied.json`
(`library/schemas/skills-applied.schema.json`). `parallel: true` only for agents whose file sets do not overlap.

Top-level fields, all checked. Start from the request's row in `library/registry/WORK-TYPES.md`: it gives the
work type, trail, ship, role files and skills to put in the rows below.

- `work_type`: `new-brand` | `new-site` | `new-page` | `redesign` | `new-app` | `dashboard` | `video` |
  `scoped-change` | `repair` | `concept-only`.
- `ambition`: `high` whenever the owner asks for impressive, premium, award-level or "best you can" work; else `standard`.
- `trail`: `full` for new-brand, new-site, new-page, redesign or ambition `high`. `abridged` only for a
  `scoped-change` or `repair` to an approved design named in `abridged_basis`. `fleet` only for a repair pass.
- `unattended`: `true` when the owner will not be present to approve. Then Gate E is passed by the comparison against
  the reference, and publication falls back to a local preview unless Gates E and G passed.
- `references`: every reference the brief or the owner names (`slug`, `name`, `url`, `local_path`, `owner_own`);
  `[]` only when none was named. Any reference, and any design work, puts `reference-study` before every design phase.
- `three_d_planned`: `true` when the plan (or the reference) has 3D; Gate G then requires a canvas/WebGL on the page.
- `deliverables`: one entry per deliverable with its own route. Separate deliverables (concept site, brand concept,
  offer) stay separate pages unless `merge_approved_by_owner` quotes the owner.

```json
{
  "run": "<project or fleet name>",
  "work_type": "new-site",
  "ambition": "high",
  "trail": "full",
  "unattended": false,
  "references": [
    {"slug": "<slug>", "name": "<name>", "url": "<live url>", "local_path": "<folder or null>", "owner_own": true}
  ],
  "three_d_planned": true,
  "work_type_row": "cinematic-site",
  "requested_skills": [],
  "brief_sha256": "<verify.py --brief-id after reconciling owner words and project decisions>",
  "locales": ["en"],
  "service_ids": ["<service id>"],
  "deliverables": [
    {"name": "concept site", "route": "/"},
    {"name": "offer", "route": "/offer/"}
  ],
  "convenium_design": "<absolute path of the Convenium.Design folder on this machine>",
  "loadout": {
    "ui": ["ui-ux", "taste-skill", "emil-design-eng", "impeccable"],
    "phone": "mobile-web-app",
    "motion": ["gsap-core", "gsap-timeline", "gsap-scrolltrigger", "cinematic-gsap-lenis-motion-system", "animate"],
    "web_3d": ["webgl-experience", "threejs-build"],
    "assets": "asset-director; production in ../convenium-mediastudio (studio-blender and the other studio-* skills) after Gate S",
    "qa": "visual-qa",
    "subagents_max": 3
  },
  "phases": [
    {
      "id": "brand-dna",
      "agent": "brand-strategist",
      "role_file": "<convenium_design>/library/agents/brand-strategist.md",
      "skill": "product-marketing",
      "skill_path": "<convenium_design>/library/skills/07-research-intel/product-marketing/SKILL.md",
      "model": "opus",
      "inputs": [".olympus/00-owner-words.md", ".olympus/00-brief.md"],
      "outputs": [".olympus/brand-dna.json", ".olympus/BRAND.md"],
      "stop": "brand-dna.json validates against library/schemas/brand-dna.schema.json",
      "parallel": false
    },
    {
      "id": "reference-study",
      "agent": "visual-analyst",
      "role_file": "<convenium_design>/library/agents/visual-analyst.md",
      "skill": "reference-deconstruction",
      "skill_path": "<convenium_design>/library/skills/01-design-direction/reference-deconstruction/SKILL.md",
      "model": "sonnet",
      "inputs": [".olympus/00-owner-words.md"],
      "outputs": [".olympus/01-reference-study.md", ".olympus/reference/"],
      "stop": "screenshots at 390 and 1440 per reference; stack, components, motion, 3D and data displays inventoried; stack decision written with the comparison",
      "parallel": false
    },
    {
      "id": "story",
      "agent": "director",
      "skill": "cinematic-copy-handoff",
      "skill_path": "<convenium_design>/library/skills/05-content-copy/cinematic-copy-handoff/SKILL.md",
      "inputs": [".olympus/00-owner-words.md", ".olympus/01-reference-study.md"],
      "outputs": [".olympus/02-story.json"],
      "stop": "Verify visitor questions, proof, locale copy and the next step before concepts",
      "parallel": false
    },
    {
      "id": "visual-direction",
      "agent": "director",
      "skill": null,
      "inputs": [".olympus/00-owner-words.md", ".olympus/01-reference-study.md", ".olympus/02-story.json"],
      "outputs": [".olympus/04-visual-direction.json", ".olympus/direction/"],
      "stop": "Gate E: rendered boards approved by the owner (quote in 00-owner-words.md), or in an unattended run passed by the comparison against the reference",
      "parallel": false
    },
    {
      "id": "impact-gate",
      "agent": "independent-critic",
      "role_file": "<convenium_design>/library/agents/independent-critic.md",
      "skill": null,
      "inputs": [".olympus/01-reference-study.md", ".olympus/00-owner-words.md", ".olympus/06-build-plan.md"],
      "outputs": [".olympus/11-impact-gate.json", ".olympus/11-impact/"],
      "stop": "Gate G: side-by-side pairs at 390 and 1440, six axes scored for build and reference, floors and presence checks hold",
      "parallel": false
    }
  ],
  "gates": ["A", "B", "E", "S", "M", "G", "C"]
}
```

## Notes

- Adapt work_type_row, locales, service_ids and requested_skills to the actual brief. Cinematic concepts, visual direction, asset production, build planning, readiness, engineering and QA take `.olympus/02-story.json` as input. Use a URL-only reviewer before recording `.olympus/08-story-review.json`. Keep the separate reference comparison outside that blind review.

- `loadout` is the default from `AGENTS.md` § Default loadout. Keep what the brief uses, delete the rest, and give
  each kept skill its own phase row below: the loadout names defaults, it opens nothing. At most three subagents —
  a limit on delegation, never on the product's ambition.
- One phase, one agent, one skill body. A phase that needs two bodies is two phases.
- Order for design work: brand DNA → reference study → direction → Gate E → build plan and `DESIGN.md` → build
  → author QA → Gate M → Gate G (`impact-gate`) → finish review → Gate C → publish. The example rows above show the
  new phases; insert the build, QA, Gate M and finish-review rows from the trail in `START-HERE.md`.
- Every trail has a phase whose outputs include `.olympus/07-mobile-probe.json` and whose stop is "mobile_gate.py exits 0" (Gate M); the finish-review phase after it lists `.olympus/07-mobile-probe.json` first in `inputs`. `verify.py --plan` fails without both. A concept-only plan with no build phase sets `"mobile_gate": "not-applicable: concept-only"` at the top level instead.
- Every `independent-critic` phase lists `.olympus/00-owner-words.md` in its inputs and never the author's concept
  file; the finish review also lists `.olympus/11-impact-gate.json`. Gate G's inputs start with the reference study.
- A collaborative run (`"unattended": false`) puts each owner stop in its own phase: `"agent": "director"`,
  `"owner_checkpoint": true`, a stop naming the owner's decision. Repeat per character, scene or text as needed.
- A paid generation batch is its own phase: `"agent": "asset-producer"`, `"paid_batch": true`, inputs include
  `.olympus/05-asset-manifest.md`, stop "quote shown and the owner's yes recorded for this batch", and `"S"` in `gates`.
- A publish phase sets `"publish": true`, comes after Gate G and lists `.olympus/11-impact-gate.json`; in an
  unattended run its stop says it falls back to a local preview when Gate E or G has not passed.
- Every packet the director sends quotes this file's row for that phase and nothing from the
  conversation, plus the role file and the skill body as the host mechanism allows.
- Record each phase's artifact hash in `run.json → artifact_hashes` when it completes; the
  anti-loop bound in `AGENTS.md` compares hashes, not impressions. `verify.py --project` treats a phase listed there,
  or whose outputs all exist, as completed and asks for its skills-applied record.
