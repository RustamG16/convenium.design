# A: flow, gates and the phone gap (auditor notes)

Repo: convenium-design, branch feat/mobile-and-libraries, HEAD 33e1635. Read-only audit. Started 03:35 local, hard stop 03:57.
Status: all six sections written by 03:45; gaps are listed under "Not covered". Line numbers are as of HEAD 33e1635.

## 1. Run flow as it really is here

Correction to the lead's layout facts: `verify.py --plan` DOES exist in this public copy (library/tools/verify.py:391-426, CLI at :430-438), and two phone-specific ships already exist (`ss-mobile-retrofit`, `ss-mobile-fleet`). What does NOT exist here: `relay.py`, `trails.json`, `models.json`, any trail id `relay-award`. "Trail" here is a word in prose and one string field; the data is `workflows.json -> ships`.

Entry
- Read order: `ARCHITECTURE-ESSENTIALS.md` -> `AGENTS.md` -> `START-HERE.md` (CLAUDE.md:9-14; START-HERE.md:3).
- First response: read the brief; creative freedom cancels intake; else Brand DNA via `brand-strategist`, then three intake questions, then ask Gate A (START-HERE.md:9-32).
- Step 0: create `<project>/.olympus/` from `templates/`, write `00-run-plan.md`, check it with `verify.py --plan`, choose the trail and record `run.json -> trail` (START-HERE.md:36-46; templates/run.json:13 allows only `"full | abridged"`; templates/00-run-plan.md:15 allows `"full | abridged | fleet"`).
- Six root context files, checked with `verify.py --project` (START-HERE.md:66-70).

Ships (library/registry/workflows.json; `default` = `ss-full-run`, line 5)

| Ship (line) | Stage id -> phase -> crew -> artifacts | Gates |
|---|---|---|
| `ss-full-run` (7) | run-plan/diagnose/captain/`00-run-plan.md`; dna/diagnose/strategist/`brand-dna.json`,`BRAND.md`,`00-brief.md`; audit/diagnose/analyst/`01-audit.md`; **A**; direction/direct/captain+critic/`02-concepts.md`,`03-critique.md`; **B**; assets/prepare/producer/`05-asset-manifest.md`; plan/prepare/captain/`06-build-plan.md`; design-system/prepare/captain/`PRODUCT.md`,`DESIGN.md`,`design.json`; build/build/engineer/(none, line 107); verify/verify/critic+metrics/`07-qa.md`,`10-finish-review.md`,`08-metrics.md`; **C**; handoff/verify/captain/`09-handoff.md` | A (48), B (65), C (127) |
| `ss-abridged` (144) | run-plan; resolve/diagnose/captain/`00-brief.md`; plan/prepare/captain/`06-build-plan.md`; design-system/prepare/engineer; build/build/engineer/(none, 199); verify/verify/critic/`07-qa.md`,`10-finish-review.md` | C only (217); A and B "approved-in-plan" (START-HERE.md:52) |
| `ss-mobile-retrofit` (223) | run-plan; measure/diagnose/analyst/`01-audit.md`; plan/prepare/captain/`06-build-plan.md`; build/build/engineer/(none, 269); verify/verify/critic/`07-qa.md`,`10-finish-review.md`; ship-level `skills`: `mobile-app-shell`,`visual-qa` (227-230) | C (287) |
| `ss-mobile-fleet` (293) | plan/diagnose/captain/`00-run-plan.md`,`fleet.json`; measure/diagnose/gauge/`01-audit.md`; shell/prepare/engineer/`shell/PORTING.md`; fleet/build/engineer/`07-qa.json per site`,`02-results.md`; review/verify/critic/`03-finish-review.md` | 0 (326), 1 (341), 2 (357), C (372) |

Skill per phase (prose only, START-HERE.md): diagnose `ux-evidence-audit` / `reference-deconstruction` (:76-78); direct `concept-studio` then `award-rubric` (:88-95); prepare `asset-director`, `webgl-experience`, `awwwards-web-design` (:105-107); design system `impeccable` init+document (:117-119); build: none named beyond the plan (:132-138); verify `visual-qa` (author, :142) then read-only finish review (:146-150). Agents: `library/agents/*.md` (8 files); models per AGENTS.md:148-152.

Gates (all are user decisions; nothing in code passes or blocks them)
- A "approve the brief": interpreted problem, audience, constraints, success signal, missing assets, frozen direction (START-HERE.md:82-84). Recorded as `run.json -> gate_a` (templates/run.json:15).
- B "select one concept": recommendation + user choice in `04-decision.md` (START-HERE.md:99-101). `gate_b` (run.json:16).
- C "client review": what changed, before/after evidence, limitations, provenance, perf/a11y results (START-HERE.md:158-160). `gate_c` (run.json:17).
- Fleet 0/1/2: reference site + budgets; shell checked on a phone; results table (workflows.json:326-358; run.json:54-59).

Relay: not present in this copy (no `relay.py` in library/tools/, inventory at 03:36; the word appears only in the private backlog). Fresh-session rule exists as prose only (AGENTS.md:68-71; START-HERE.md:132-136).

Evidence artifacts: `library/registry/artifacts.json` is NOT the project-evidence list. It maps skills to Shipyard 3D "artifacts" (lens, wrench, calipers; artifacts.json:3-4, 23-35). The project-side evidence list lives in three places that must stay in step: `workflows.json` stage `artifacts`, `templates/*` (required list at verify.py:56-60), and START-HERE prose.

| Project artifact (`<project>/.olympus/` unless noted) | Writer | Reader |
|---|---|---|
| `00-run-plan.md` | director | `verify.py --plan`; every packet quotes its row (AGENTS.md:112-125) |
| `run.json` | director | nobody in code (no tool reads it; see section 2) |
| `brand-dna.json`, `BRAND.md` | brand-strategist | director at Gate A |
| `00-brief.md` | director | user at Gate A |
| `01-audit.md` | analyst evidence, director ranks (START-HERE.md:80) | director |
| `02-concepts.md` / `03-critique.md` | director (`concept-studio`) / critic (`award-rubric`) | user at Gate B |
| `04-decision.md` | director | build plan |
| `05-asset-manifest.md` | asset-producer / director | engineer |
| `06-build-plan.md` | director, plan mode | engineer in a fresh session |
| `PRODUCT.md`, `DESIGN.md`, `design.json` (project root) | director or engineer via `impeccable` | engineer; critic scores against `DESIGN.md` (templates/10-finish-review.md:32) |
| `07-qa.md` (fleet: `07-qa.json`) | the build's author | critic, user at Gate C |
| `10-finish-review.md` | independent-critic (opus, read-only) | director, user at Gate C |
| `08-metrics.md`, `09-handoff.md` | analytics-specialist / director | user |

## 2. Enforcement map

`verify.py` has exactly three modes (main, library/tools/verify.py:429-454):
- no flag: `check_library` (:107-235), `check_system` (:239-337), `check_shipyard` (:340-373). These check the SYSTEM REPO only: skill folders vs registry, phases/hosts/status, agents vs crew.json, slots/presets references, workflows.json shape (default ship exists :221; ship `skills` are registry ids :224-226; stage `phase` valid and `crew` ids exist :227-234; a stage with a `gate` key is skipped entirely :228-229), required files (:53-71), generated trees fresh (`project.py all --dry-run` plans 0 writes, :288-298), line caps, TODO markers.
- `--project <path>`: `check_project` (:377-388): the six context files exist and are non-empty; `CODEX.md` <= 120 lines. Nothing else. It never opens `.olympus/`.
- `--plan <file>`: `check_plan` (:391-426): fenced JSON parses; phase ids unique; `agent` has a library/agents file or is `director`; `skill` is one registered id or null; `outputs` and `stop` are non-empty; director never `parallel`. It does NOT check: which phases exist, that a verify or review phase is present, the `trail` value, the `gates` array, `skill_path`, `model`.

| Gate / rule | Enforced by code? | Where |
|---|---|---|
| Run plan well-formed | Yes | verify.py:391-426 |
| Six project context files | Yes | verify.py:377-388 |
| Gate A / B / C taken | No, prose | START-HERE.md:82-84, 99-101, 158-160; AGENTS.md:16. No tool reads `run.json` |
| Fleet gates 0/1/2 | No, prose | templates/prompts/mobile-fleet-pass.md; workflows.json:326-358 is display data |
| DESIGN.md has numbers, no "TBD" | No, prose | AGENTS.md:75-78; START-HERE.md:121-130 |
| Fresh session for the build | No, prose | AGENTS.md:68-71 |
| Two verification passes, independent reviewer | No, prose | AGENTS.md:185-189; START-HERE.md:140-150 |
| QA loop bound (2 cycles), anti-loop hashes | No, prose | AGENTS.md:185, 195-197 |
| "Verify desktop, mobile, ..." | No, prose | AGENTS.md:21; START-HERE.md:173 |
| Any screenshot exists, at any width | No | no code path looks for image files or a QA artifact |
| `07-qa.json` budgets (fleet) | No in Python; a Node script measures but nothing gates on its output | mobile-app-shell/reference/shell/measure.mjs (see section 3) |

`project.py`: generator (projects library/ into `.claude/`, `.agents/`, `.codex/`, `ship/data/ship-data.js`); no run-time gate. `apollo.py`: `attach <project>` / `doctor`; no gate. (Both skimmed by size and docstring only; see "Not covered".)

Consequence: every run-quality gate is honour-system. The only mechanical checks are the plan's shape and six file names.

## 3. Phone-viewport map

A. Where a phone viewport is demanded on the normal trails (full, abridged): only in general words, never a number, never a file.
- AGENTS.md:21 "Verify desktop, mobile, interaction states, reduced motion, console/runtime health, accessibility basics, and performance risks."
- START-HERE.md:76 "Inspect the live page at representative desktop and mobile widths."
- START-HERE.md:90 direction includes "mobile behavior" (one item in a list); templates/02-concepts.md:16 "- Mobile behavior:" (one line).
- START-HERE.md:142 "Use `$visual-qa` across the agreed routes, breakpoints, interaction states, and reduced-motion mode."
- START-HERE.md:173 "representative desktop and mobile states are visually verified".
- library/skills/08-qa-review/visual-qa/SKILL.md:12 "Cover agreed routes and at least representative wide desktop and narrow mobile widths."; :38 "Do not claim a pass without browser evidence."
- templates/07-qa.md:7 "- Viewports:" (free text); :12 matrix columns "Route/state | Desktop | Mobile | ..." (one cell for all phones, desktop column first).
- templates/10-finish-review.md:13 "- Viewport(s):" (free text); :37 hero type "checked explicitly, in vw".
- templates/06-build-plan.md:59-62 "## Responsive behavior / Per breakpoint, what changes - not 'it stacks'. If the client fixed a single target viewport, say so ..." It is the 8th section, after Creative system, Page sequence, Motion and Implementation notes.
- templates/DESIGN.md:53-54 "breakpoints: / target: # the designed viewport(s). name them, do not imply them".
- templates/09-handoff.md:15-16 "After desktop:" then "After mobile:".
- library/agents/design-director.md:51 "Verify - `$visual-qa` across routes, breakpoints, states, reduced motion."
- library/skills/01-design-direction/concept-studio/SKILL.md:31 "mobile adaptation rather than simple stacking" (mobile as an adaptation of something else).

B. Where real numbers exist: only in the phone repair lanes and in reference material.
- library/skills/02-web-build/mobile-app-shell/SKILL.md:8 "Treat the 360-430 px band as the ..."; :21 "Run per route at 390x844 (plus one 320-wide pass for overflow)"; :86-88 `viewport-fit=cover` + `env(safe-area-inset-*)` on all four sides; :119 "primary controls >= 44x44 px; nothing interactive under 24x24 px"; :123 "No horizontal overflow at any width from 320 px up"; :144 device matrix 360x780 ... 430x932; :166, :171 defect table.
- mobile-app-shell/reference/shell/measure.mjs:7 sizes `[[320,568],[360,780],[375,667],[390,844],[430,932]]` with `--all`, default 390x844 only; :17-21 measures screens, overflowX, `under24` (threshold 24, not 44), smallInputs (<16), bottomBar, bodyFont. No screenshot, no safe-area check, no thumb-zone check, no file written (prints JSON lines). Needs Playwright (:1, :3).
- templates/07-qa.json:4 `"viewport": "390x844"`; :8-11 before/after `under24`, `smallInputs`, `overflowX`, `bottomBar`; :37 `"desktop_unchanged_at_1280": true`. Fleet lane only.
- templates/prompts/mobile-app-grade-pass.md:29 "at 360x780, 390x844 and 430x932 plus an iPhone WebKit pass"; mobile-pass-single-site.md:36-38 `measure.mjs --all` and "a 390x844 full-page screenshot per route"; :68 "check desktop at 1280"; mobile-fleet-pass.md:67, :74.
- library/skills/01-design-direction/impeccable/reference/adapt.md:46 "Touch targets 44x44px minimum", :201-203 mobile-first CSS, :243-251 safe-area env(); audit.md:50; better-interface/SKILL.md:84 (320px); better-accessibility/SKILL.md:109 (reflow at 320px). These are skill bodies a run opens only if the plan routes them.
- `mobile-app-shell` IS routed: library/registry/ROUTING-DIGEST.md:34, phase `build`, but its routing line is worded as a repair trigger ("Rebuild a site's phone experience when mobile pages are too long, unoptimized or below cu..."). On a normal build the engineer may open exactly one body (AGENTS.md:175) and its listed routes are `impeccable, emil-design-eng, gsap-core` (library/agents/design-engineer.md:6), so the phone body loses the single slot. START-HERE.md:59-64 and CLAUDE.md name it for the retrofit lane only.

C. Paths to "done" with no phone evidence
1. `ss-full-run` and `ss-abridged`: the build stage has `"artifacts": []` (workflows.json:107, 199); the verify stage lists only `07-qa.md` / `10-finish-review.md` / `08-metrics.md` (:116-120, 208-211). No screenshot or probe file is an artifact of any ship.
2. No code opens `.olympus/` (section 2). `verify.py --project` passes with an empty evidence folder.
3. `07-qa.md` can be filled with one word in the single "Mobile" cell; `10-finish-review.md` "Viewport(s):" can read "1440".
4. The critic is read-only (library/agents/independent-critic.md:5) and reads what the packet names; nothing says which screenshots, at which widths, or in which order. Its scoring rubric is Design/Usability/Creativity/Content (templates/10-finish-review.md:20-26); "mobile behavior" is one clause of Usability in award-rubric/SKILL.md:22.
5. Concept stage: "one representative frame or wireframe" (START-HERE.md:90-91): one frame, viewport unstated.
6. Fleet lane: `07-qa.json` is one viewport (390x844) and carries `not_verified` (templates/07-qa.json:38-41); nothing gates on `pass`.

D. Is desktop composed first by instruction? No sentence says "desktop first". The order is implied everywhere: "desktop and mobile" / "wide desktop and narrow mobile" (AGENTS.md:21, START-HERE.md:76, 173, visual-qa:12), Desktop column before Mobile (07-qa.md:12), "After desktop" before "After mobile" (09-handoff.md:15-16), the build plan writes the page sequence with "[height]" per section first and "Responsive behavior" eight sections later (06-build-plan.md:36, 59), and the only phone-specific work is framed as a retrofit "on a built site" (CLAUDE.md "retrofit, not a redesign"; START-HERE.md:59). Nothing instructs a phone-first composition.

E. What the reviewer sees, and in what order: unspecified. The finish review template asks for "Evidence read:" (10-finish-review.md:14) and checks tokens against `DESIGN.md` and the hero size in vw (:32-38). No order, no required widths.

## 4. Reading, not fact: why phone output is weak

Reading, not fact. Ranked, strongest first.
1. The phone is a repair lane, not a design constraint. All concrete phone rules (numbers, budgets, shell kit, measure script) live in `mobile-app-shell`, which is worded as a repair trigger in the routing digest (ROUTING-DIGEST.md:34) and named only by the retrofit and fleet prompts (section 3B). With one skill body per build phase, a normal run builds with `impeccable` or `emil-design-eng` and never opens the phone body; a second run then repairs the phone. Evidence: START-HERE.md:59-64; workflows.json:223-227; design-engineer.md:6; AGENTS.md:175.
2. Nothing on the normal trails can fail for a phone reason. Every phone demand is an unquantified word ("mobile", "representative", "breakpoints") and no code reads evidence (section 2, 3C). A run reaches Gate C on desktop screenshots alone.
3. The design document is desktop-shaped. `06-build-plan.md` is the thing the build is made from (AGENTS.md:62-71) and it describes one page sequence, with "Responsive behavior" as a late short section (06-build-plan.md:59-62). The engineer in a fresh session has only that document, so the phone layout is improvised while typing, which is exactly the failure the design-system rule describes for type (AGENTS.md:80-84).
4. The strongest enforced-by-culture rule pushes type up for desktop. The hero is committed against the doctrine's `--display-max` and the review checks it "in vw" (AGENTS.md:86-88; 10-finish-review.md:37-38). Nothing commits phone type, phone spacing or a phone first viewport as numbers; `DESIGN.md` has one `breakpoints.target` line (templates/DESIGN.md:53-54).
5. The reviewer has no phone-first order and a rubric where phone is a sub-clause of one axis (section 3C4, 3E). A desktop-strong, phone-weak build can score PASS.
6. The existing measurement is weaker than the stated standard and optional: `measure.mjs` counts targets under 24 px while the skill says primary controls need 44 (SKILL.md:119 vs measure.mjs:18), checks neither safe areas nor thumb reach, takes no screenshot and needs a Playwright install that the repo does not provide (measure.mjs:1; config/MCP-SETUP.md:7).
7. Tooling is unassigned: the docs say "Codex browser control or Playwright CLI" (ARCHITECTURE.md:123) and "the project's existing Playwright setup" (config/MCP-SETUP.md:7). On Claude Code no screenshot tool is named, so phone emulation depends on what the host happens to have.

## 5. Mobile gate design

### 5.1 Decisions

- Gate name: **Gate M** ("phone evidence"). A machine gate, not a user decision. It runs after the author's QA pass and before the independent finish review, and again immediately before Gate C. Every ship, abridged and fleet included.
- New directory (additions rule: new files in new directories only): `library/gates/mobile/`. Not `library/tools/` (existing directory) and not `library/skills/` (a skill needs a registry record, a category family, host projection: verify.py:107-163, 340-354). `library/gates/` is walked by nothing except the TODO-marker scan (verify.py:329-337), so new files there must not contain the two marker strings built at verify.py:329.
  - `library/gates/mobile/mobile_gate.py` (checker, stdlib only, Python 3.12)
  - `library/gates/mobile/probe.js` (in-page probe, one expression)
  - `library/gates/mobile/README.md` (how to produce evidence with each browser tool)
  - `library/gates/mobile/fixtures/before/index.html`, `fixtures/before/expected-probe.json`, `fixtures/after/index.html`, `fixtures/after/expected-probe.json`
- Project-side evidence (follows the existing `NN-name` numbering; 07 is the QA number, templates/07-qa.md, 07-qa.json):
  - `.olympus/07-mobile-probe.json`: the probe file.
  - `.olympus/07-mobile/<slug>--<width>.png`: phone screenshots, first viewport (not full page), one per route per width. `<slug>` = route with slashes as hyphens, `/` = `home` (`/about/team` -> `about-team`). `<width>` in 320, 375, 390, 430. Example `.olympus/07-mobile/home--390.png`.
  - `.olympus/07-desktop/<slug>--<width>.png`: desktop shots (1280 or 1440). Not required by Gate M; the folder name is what lets the reviewer order phone before desktop.
- Viewports (width x height): 320x568, 375x667, 390x844, 430x932 (all four are in measure.mjs:7; 375, 390 and 430 are also in the device matrix at SKILL.md:144).
- Freshness rule (mechanical, no git command needed): let S = newest mtime of any source file under the project root with extension in `.html .htm .css .scss .sass .less .js .jsx .mjs .cjs .ts .tsx .vue .svelte .astro .php .njk .liquid`, skipping directories `.git node_modules .olympus dist build out .next .nuxt .svelte-kit .astro .cache .vercel .turbo coverage test-results playwright-report`. The gate is stale (exit 4) if the mtime of `07-mobile-probe.json` < S, or any required screenshot's mtime < S, or any viewport `captured_at` (UTC ISO 8601) is earlier than S minus 120 s clock tolerance. `--src DIR` (repeatable) narrows the scan. Secondary: if `<project>/.git/HEAD` exists and `build_id` starts with `git:`, the hash after it must be a prefix of the resolved HEAD (read `.git/HEAD`, then the ref file or `.git/packed-refs`; no git process).
- Screenshot integrity: file exists, starts with the PNG signature, and the IHDR width (bytes 16-19, big endian) equals `width * dpr` with `dpr` in 1, 2, 3. This stops a desktop shot being renamed.
- "390 composed first" is checked at two points, because order of work cannot be read from a finished page: (a) the run plan must name the gate (5.3 H2); (b) `06-build-plan.md`, when present, must contain the heading `## First viewport at 390 px` on a line before the line starting `## Page sequence` (5.3 H9). The probe also records `composed_first` (must equal 390) and the CSS `min-width` vs `max-width` media-query counts (warning only when max > min).
- Conflict to settle (lead): the repo's own floor is "primary controls >= 44x44 px; nothing interactive under 24x24 px" (mobile-app-shell/SKILL.md:119, :171) and `measure.mjs:18` counts only `under24`. Gate M uses 44 for every target except inline text links inside a text block, which are exempt from 44 but still fail under 24 high. This is stricter than the shell kit; no existing file is changed for it.

### 5.2 Probe JSON schema, `convenium.mobile-probe/1`

```json
{
  "schema": "convenium.mobile-probe/1",
  "project": "<folder name>",
  "base_url": "http://localhost:4173",
  "build_id": "git:33e1635",
  "tool": "playwright | chrome-devtools-mcp | claude-in-chrome | browser-pane | other",
  "composed_first": 390,
  "captured_at": "2026-12-02T02:40:00Z",
  "routes": [
    {
      "route": "/",
      "slug": "home",
      "navigation_pattern": "bottom-tab-bar",
      "viewports": [
        {
          "width": 390, "height": 844, "dpr": 2,
          "url": "http://localhost:4173/",
          "captured_at": "2026-12-02T02:40:05Z",
          "screenshot": "07-mobile/home--390.png",
          "inner_width": 390, "scroll_width": 390,
          "horizontal_overflow": false, "overflow_culprits": [],
          "tap_targets": { "total": 9, "min_px": 44, "under_44": [], "inline_exempt": 2, "inline_under_24": [] },
          "form_controls": { "total": 2, "min_font_px": 16, "under_16": [] },
          "safe_area": { "viewport_fit_cover": true, "env_sides": ["top", "right", "bottom", "left"], "unreadable_sheets": 0 },
          "primary_action": { "found": true, "selector": "[data-primary-action]", "top": 596, "bottom": 644, "fixed": false, "in_first_viewport": true, "in_thumb_zone": true },
          "media_queries": { "min_width": 3, "max_width": 0 }
        }
      ]
    }
  ]
}
```

| Field | Type | Pass rule (checker) |
|---|---|---|
| `schema` | string | equals `convenium.mobile-probe/1` (else exit 3) |
| `base_url`, viewport `url` | string | non-empty, starts with `http://` or `https://` or `file://` |
| `build_id` | string | non-empty; `git:<hash>` must match HEAD when `.git` exists |
| `composed_first` | int | equals 390 |
| `captured_at` (top and per viewport) | string, UTC ISO 8601 | parses; passes the freshness rule |
| `routes` | array | at least 1; with `--routes / /menu` every listed route must be present |
| `navigation_pattern` | string | one of `bottom-tab-bar`, `hamburger-drawer`, `top-bar-links`, `segmented-tabs`, `none-single-screen`, or `other:<3+ chars>` |
| `viewports` | array | widths 320, 375, 390 and 430 all present for every route |
| `inner_width` | int | equals `width` (else the shot was not taken at that width) |
| `horizontal_overflow` | bool | `false`, and `scroll_width <= inner_width` |
| `tap_targets.under_44` | array of `{sel,w,h}` | empty; `inline_under_24` empty; `total >= 1` |
| `form_controls.under_16` | array of `{sel,px}` | empty (a page with `total` 0 passes) |
| `safe_area` | object | `viewport_fit_cover` true and `env_sides` contains `bottom`; fewer than four sides prints WARN (repo rule is four sides, SKILL.md:86-88) |
| `primary_action` | object | `found`, `in_first_viewport` and `in_thumb_zone` all true at all four widths |
| `screenshot` | string, relative to `.olympus/` | file exists, PNG, IHDR width = `width*dpr`, fresh |
| `media_queries` | object | WARN only when `max_width > min_width` |

Thumb zone definition (probe): the element marked `data-primary-action` is fully inside the first viewport at scroll 0 and its vertical centre is at or below 40% of `innerHeight`, or it is `position: fixed|sticky` with its bottom edge within 120 px of the viewport bottom.

### 5.3 Checker CLI and hooks

```
python library/gates/mobile/mobile_gate.py <project> [--routes R ...] [--src DIR ...] [--build-plan PATH]
python library/gates/mobile/mobile_gate.py --probe <probe.json> --rules-only      # fixtures: no screenshots, no freshness
python library/gates/mobile/mobile_gate.py --selftest                               # runs both fixtures, expects 1 and 0
```
Exit codes: 0 pass; 1 a rule failed (prints one `FAIL <route> <width> <field>: <detail>` line each, same print style as verify.py:451-453); 2 usage; 3 evidence missing or malformed (no `.olympus/07-mobile-probe.json`, bad JSON, wrong schema, missing screenshot file); 4 evidence stale. With several problems the highest-priority code wins in the order 3, 4, 1.

All files are LF (.gitattributes: `*.md`, `*.json`, `*.py` eol=lf; checked: workflows.json and START-HERE.md contain no CR). The wiring script must read and write UTF-8 bytes with LF, match anchors on ASCII substrings (several lines contain an em dash), insert whole lines, and treat the presence of its own inserted text as "already applied". If an anchor is missing it prints `SKIP <file>: anchor not found (<anchor>)` and continues; it exits non-zero only if a file it changed no longer parses (JSON) or compiles (`py_compile`).

After wiring, generated trees are stale by design (verify.py:288-298): H4, H7 and H8 change sources that are projected. The script ends by printing: `run: python library/tools/project.py all && python library/tools/verify.py`.

| # | File | Anchor today (line) | Insert | Where |
|---|---|---|---|---|
| H1 | library/tools/verify.py | `    if argv[:1] == ["--project"]:` (439) | block H1 below | before the anchor |
| H2 | library/tools/verify.py | `    if not plan.get("phases"):` (424) | block H2 below | before the anchor |
| H3 | library/tools/verify.py | `    "library/registry/artifacts.json",` (70) | `    "library/gates/mobile/mobile_gate.py", "library/gates/mobile/probe.js",` | after the anchor |
| H4 | library/registry/workflows.json | every line equal to `          "gate": "C",` (127, 217, 287, 372); the insertion point is the `        {` line directly above it (126, 216, 286, 371) | block H4 below | before that `        {` line, in all four ships |
| H5 | START-HERE.md | line starting `**Pass two, independent.**` (146) | block H5 below plus one blank line | before the anchor |
| H6 | AGENTS.md | `- Verify desktop, mobile, interaction states, reduced motion, console/runtime health, accessibility basics, and performance risks.` (21) | `- Compose the 390 px first viewport before any desktop layout. Gate M (`python library/gates/mobile/mobile_gate.py <project>`, exit 0) is required on every trail, abridged and fleet included, before the finish review and again before Gate C.` | after the anchor |
| H7 | library/agents/independent-critic.md | last line, starting `Act as an independent Olympus critic.` (19) | blank line, then: `Phone first. Before any desktop screenshot, open `.olympus/07-mobile/` in this order: 390, 320, 375, 430; then `.olympus/07-mobile-probe.json`. Open `.olympus/07-desktop/` last. If Gate M has not exited 0 for the current build, return FAIL without scoring.` | after the anchor |
| H8 | library/skills/08-qa-review/visual-qa/SKILL.md | line starting `Cover agreed routes and at least representative wide desktop` (12) | blank line, then: `Phone first: capture and judge 390 px, then 320, 375 and 430 px, before any desktop width. Save first-viewport screenshots as `.olympus/07-mobile/<slug>--<width>.png`, run `library/gates/mobile/probe.js` in the page at each width and write `.olympus/07-mobile-probe.json`. Gate M (`library/gates/mobile/mobile_gate.py`) must exit 0 before `07-qa.md` claims a pass.` | after the anchor |
| H9 | templates/06-build-plan.md | `## Page sequence and media map` (31) | block H9 below plus one blank line | before the anchor |
| H10 | templates/10-finish-review.md | `- Evidence read:` (14) | `- Order read: phone screenshots first (390, 320, 375, 430 from `.olympus/07-mobile/`), then `.olympus/07-mobile-probe.json`, desktop last. Gate M exit code:` | after the anchor |
| H11 | templates/07-qa.md | `- Evidence paths:` (8) | `- Phone evidence (captured first): `.olympus/07-mobile/<slug>--{320,375,390,430}.png`, `.olympus/07-mobile-probe.json`, Gate M exit code:` | after the anchor |
| H12 | templates/run.json | `  "finish_score": null,` (32) | `  "mobile_gate": { "exit_code": null, "probe": ".olympus/07-mobile-probe.json", "checked_at": null },` | after the anchor |
| H13 | templates/00-run-plan.md | `- One phase, one agent, one skill body. A phase that needs two bodies is two phases.` (36) | `- Every trail has a `mobile-gate` phase (agent `director`, skill `null`) whose outputs include `.olympus/07-mobile-probe.json` and whose stop is "mobile_gate.py exits 0"; `verify.py --plan` fails without it. A concept-only run sets `"mobile_gate": "not-applicable: concept-only"` at the top level instead.` | after the anchor |

Do not add the H6 sentence to CLAUDE.md: verify.py:319-327 fails when CLAUDE.md shares a 16-word run with AGENTS.md. H8 cites two repo paths in backticks; verify.py:125-130 requires them to exist, so the additions must land before or with the wiring.

Block H1 (`subprocess`, `sys`, `os`, `LIB` already exist: verify.py:31, 34):
```python
    if argv[:1] == ["--mobile"]:
        gate = os.path.join(LIB, "gates", "mobile", "mobile_gate.py")
        if len(argv) < 2 or not os.path.isfile(gate):
            print("usage: verify.py --mobile <project>   (checker: " + gate + ")")
            return 2
        return subprocess.call([sys.executable, gate] + argv[1:])
```
Block H2:
```python
    if plan.get("phases") and plan.get("mobile_gate") != "not-applicable: concept-only" and not any(
            "07-mobile-probe.json" in str(o) for ph in plan["phases"] for o in (ph.get("outputs") or [])):
        bad.append(f"{path}: no phase outputs .olympus/07-mobile-probe.json (Gate M applies to every trail)")
```
Block H4 (a row with a `gate` key is skipped by the stage validation, verify.py:228-229, and rendered generically by ship/ship.js:211-212):
```json
        {
          "gate": "M",
          "label": "Gate M: phone evidence, mobile_gate.py exits 0 (320/375/390/430 shots + probe)"
        },
```
Block H5:
```
**Between the passes, Gate M.** Take first-viewport screenshots at 320, 375, 390 and 430 px into `.olympus/07-mobile/`, run `library/gates/mobile/probe.js` in the page at each width, write `.olympus/07-mobile-probe.json`, then run `python <Convenium.Design>/library/gates/mobile/mobile_gate.py <project>`. It must exit 0 before the finish review starts and again before Gate C, on every trail. The reviewer opens the phone screenshots before the desktop ones.
```
Block H9:
```
## First viewport at 390 px

Compose this before any desktop layout; the sections below derive from it. At 390 x 844 state: what is visible without scrolling, the headline size in px, the primary action and where it sits (lower 60% of the screen or a fixed bottom bar; it carries `data-primary-action`), the navigation pattern (`bottom-tab-bar`, `hamburger-drawer`, `top-bar-links`, `segmented-tabs` or `none-single-screen`; set as `data-nav-pattern` on `<html>`), the smallest tap target (44 px floor), input font size (16 px floor), and how safe areas are handled (`viewport-fit=cover` plus `env(safe-area-inset-*)`).
```

Where Gate M sits per ship: `ss-full-run` after stage `verify` (workflows.json:113-125), before Gate C (126); `ss-abridged` after `verify` (205-215), before Gate C (216); `ss-mobile-retrofit` after `verify` (275-285), before Gate C (286); `ss-mobile-fleet` after `review` (361-370), before Gate C (371), run once per site. In prose (H5) it sits between QA pass one and the finish review; workflows.json cannot express that because both passes are one stage.

Newer private shape: if `library/registry/trails.json` or `library/tools/relay.py` exists, the wiring script does not edit them (schema not visible from here). It prints `SKIP trails.json: add a phase {id: "mobile-gate", agent: "director", skill: null, outputs: [".olympus/07-mobile-probe.json"], stop: "mobile_gate.py exits 0"} before the finish-review phase of every trail (relay-award, full, abridged), by hand`. H1, H3, H5 to H13 use anchors that are plain sentences and should survive; H2 depends on `check_plan` keeping the line `    if not plan.get("phases"):`.

### 5.4 Probe script, `library/gates/mobile/probe.js` (new file, full text)

One expression; returns the per-viewport object of 5.2 minus `url`, `captured_at`, `screenshot`, `dpr`, which the caller adds. Runs in any tool that can evaluate JS in the page.

```js
(() => {
  const d = document.documentElement, iw = window.innerWidth, ih = window.innerHeight;
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const sel = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '')).slice(0, 80);
  const culprits = [...document.querySelectorAll('body *')].filter(e => vis(e) && e.getBoundingClientRect().right > iw + 1)
    .slice(0, 8).map(e => ({ sel: sel(e), right: Math.round(e.getBoundingClientRect().right) }));
  const targets = [...document.querySelectorAll('a[href],button,select,textarea,summary,input:not([type=hidden]),[role=button],[role=link],[role=tab],[onclick]')].filter(vis);
  const inline = e => e.tagName === 'A' && getComputedStyle(e).display === 'inline' && !!e.closest('p,li,dd,blockquote,figcaption,td');
  const box = e => { const r = e.getBoundingClientRect(); return { sel: sel(e), w: Math.round(r.width), h: Math.round(r.height) }; };
  const block = targets.filter(e => !inline(e)).map(box), inl = targets.filter(inline).map(box);
  const ctrls = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]):not([type=file]):not([type=submit]):not([type=button]),select,textarea')].filter(vis)
    .map(e => ({ sel: sel(e), px: parseFloat(getComputedStyle(e).fontSize) }));
  let css = '', unreadable = 0, minW = 0, maxW = 0;
  for (const sh of document.styleSheets) { try { for (const r of sh.cssRules) { css += r.cssText + '\n';
      if (r.media) { const m = r.media.mediaText; if (/min-width/.test(m)) minW++; if (/max-width/.test(m)) maxW++; } } } catch (e) { unreadable++; } }
  document.querySelectorAll('[style]').forEach(e => { css += e.getAttribute('style') + '\n'; });
  const sides = ['top', 'right', 'bottom', 'left'].filter(s => css.includes('safe-area-inset-' + s));
  const meta = document.querySelector('meta[name=viewport]');
  const pa = document.querySelector('[data-primary-action]');
  let primary = { found: false, selector: '[data-primary-action]', top: null, bottom: null, fixed: false, in_first_viewport: false, in_thumb_zone: false };
  if (pa && vis(pa)) { const r = pa.getBoundingClientRect(); let fixed = false;
    for (let e = pa; e && e !== d; e = e.parentElement) { const p = getComputedStyle(e).position; if (p === 'fixed' || p === 'sticky') { fixed = true; break; } }
    const inFirst = r.top >= 0 && r.bottom <= ih && r.left >= 0 && r.right <= iw;
    const zone = inFirst && ((r.top + r.bottom) / 2 >= ih * 0.4 || (fixed && ih - r.bottom <= 120));
    primary = { found: true, selector: sel(pa), top: Math.round(r.top + scrollY), bottom: Math.round(r.bottom + scrollY), fixed, in_first_viewport: inFirst, in_thumb_zone: zone }; }
  return {
    width: iw, height: ih, inner_width: iw, scroll_width: d.scrollWidth,
    horizontal_overflow: d.scrollWidth > iw, overflow_culprits: culprits,
    navigation_pattern: d.dataset.navPattern || '',
    tap_targets: { total: targets.length, min_px: block.length ? Math.min(...block.map(b => Math.min(b.w, b.h))) : null,
      under_44: block.filter(b => b.w < 44 || b.h < 44), inline_exempt: inl.length, inline_under_24: inl.filter(b => b.h < 24) },
    form_controls: { total: ctrls.length, min_font_px: ctrls.length ? Math.min(...ctrls.map(c => c.px)) : null, under_16: ctrls.filter(c => c.px < 16) },
    safe_area: { viewport_fit_cover: !!meta && /viewport-fit\s*=\s*cover/.test(meta.content), env_sides: sides, unreadable_sheets: unreadable },
    primary_action: primary, media_queries: { min_width: minW, max_width: maxW }
  };
})()
```
Run it at scroll position 0, after load. `navigation_pattern` is moved by the caller from the viewport object to the route object.

Which browser tool the repo assumes: none is bundled. ARCHITECTURE.md:123 "Codex browser control or Playwright CLI"; config/MCP-SETUP.md:7 "Browser control already available in Codex, or the project's existing Playwright setup", :43 optional `chrome-devtools-mcp`; `measure.mjs:1` and mobile-pass-single-site.md:37 need a local Playwright install. So the probe must not depend on one tool: Playwright `page.evaluate`, chrome-devtools-mcp `evaluate_script`, or a Claude browser tool's JavaScript call all work, each with its own resize and screenshot call. A real desktop browser window usually cannot be made 320 px wide; the tool must emulate the viewport (the checker's `inner_width == width` rule catches a failed resize).

Needs owner (nothing installed tonight):
- Python 3.12 on this machine (`winget install Python.Python.3.12`), required to run `apply_wiring.py`, `verify.py`, `mobile_gate.py`.
- For an automated capture runner (optional later file `library/gates/mobile/capture.mjs`, a Playwright loop over routes x four viewports that writes the screenshots and the probe file): in the website project, `npm i -D playwright` then `npx playwright install chromium`.
- Or, for Claude Code without Playwright: `claude mcp add chrome-devtools -- npx chrome-devtools-mcp@latest` (the Codex form is already at config/MCP-SETUP.md:43).
- After wiring: `python library/tools/project.py all` then `python library/tools/verify.py`.

### 5.5 Fixture (new directory `library/gates/mobile/fixtures/`)

`fixtures/before/index.html` (fails: overflow, 32 px targets, 14 px input, no safe-area handling, primary action unmarked and off-screen):
```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gate M fixture, before</title>
<style>
  body { margin: 0; font: 16px/1.5 system-ui, sans-serif; }
  .bar { display: flex; gap: 8px; padding: 8px; }
  .bar a { display: block; width: 32px; height: 32px; background: #ddd; }
  .wide { width: 600px; height: 200px; background: #cde; }
  input { font-size: 14px; height: 32px; }
  .cta { display: block; width: 120px; height: 32px; margin-top: 1200px; background: #124; color: #fff; }
</style>
</head>
<body>
  <nav class="bar"><a href="#a" aria-label="A"></a><a href="#b" aria-label="B"></a></nav>
  <div class="wide"></div>
  <form><label>Email <input type="email" name="email"></label></form>
  <a class="cta" href="#book">Book</a>
</body>
</html>
```
`fixtures/after/index.html` (passes):
```html
<!doctype html>
<html lang="en" data-nav-pattern="bottom-tab-bar">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Gate M fixture, after</title>
<style>
  body { margin: 0; font: 16px/1.5 system-ui, sans-serif;
    padding: env(safe-area-inset-top) max(16px, env(safe-area-inset-right)) calc(72px + env(safe-area-inset-bottom)) max(16px, env(safe-area-inset-left)); }
  .wide { max-width: 100%; height: 200px; background: #cde; }
  input { font-size: 16px; min-height: 44px; width: 100%; box-sizing: border-box; }
  .tabs { position: fixed; left: 0; right: 0; bottom: 0; display: flex; padding-bottom: env(safe-area-inset-bottom); background: #fff; }
  .tabs a { flex: 1; min-height: 48px; display: flex; align-items: center; justify-content: center; }
  @media (min-width: 768px) { .tabs { position: static; } }
</style>
</head>
<body>
  <div class="wide"></div>
  <form><label>Email <input type="email" name="email"></label></form>
  <nav class="tabs"><a href="#a">Menu</a><a href="#book" data-primary-action>Book</a><a href="#b">Find us</a></nav>
</body>
</html>
```
`fixtures/before/expected-probe.json`: schema header as in 5.2 with `"composed_first": 1440`, one route `/` with `"navigation_pattern": ""`, four viewports; at each width: `"horizontal_overflow": true`, `"scroll_width": 600`, `overflow_culprits` = `[{"sel":"div.wide","right":600}]`, `tap_targets.under_44` = the two `nav.bar` links at 32x32 plus `a.cta` at 120x32 (the email input at 32 high is also listed), `form_controls.under_16` = `[{"sel":"input","px":14}]`, `safe_area` = `{"viewport_fit_cover": false, "env_sides": [], "unreadable_sheets": 0}`, `primary_action.found` false.
`fixtures/after/expected-probe.json`: `"composed_first": 390`, `"navigation_pattern": "bottom-tab-bar"`; at each width `horizontal_overflow` false, `scroll_width` = width, `under_44` empty, `under_16` empty, `safe_area` = `{"viewport_fit_cover": true, "env_sides": ["top","right","bottom","left"], "unreadable_sheets": 0}`, `primary_action` = `{found: true, fixed: true, in_first_viewport: true, in_thumb_zone: true}`, `media_queries` = `{min_width: 1, max_width: 0}`.
The exact pixel numbers in both expected files must be captured from a real browser run when a browser tool is available; the values above are computed by reading the CSS, not measured.

Expected checker results: `mobile_gate.py --probe fixtures/before/expected-probe.json --rules-only` exits 1 and prints at least these FAIL kinds per width: `composed_first`, `navigation_pattern`, `horizontal_overflow`, `tap_targets.under_44`, `form_controls.under_16`, `safe_area`, `primary_action`. The same command on `fixtures/after/expected-probe.json` exits 0. `mobile_gate.py --selftest` runs both and exits 0 only when it sees 1 then 0. A project folder with no `.olympus/07-mobile-probe.json` exits 3; touching any source file after capture exits 4.

### 5.6 Extra hooks for the three kickoff prompts (needed because of H2)

Each prompt lists its phases, so a plan written from it would fail `verify.py --plan` after H2. Anchors are matched on the ASCII prefix shown.

| # | File | Anchor today (line) | Insert | Where |
|---|---|---|---|---|
| H14 | templates/prompts/mobile-pass-single-site.md | line starting `> **Gate C**: show me the before/after table` (78) | `> **Gate M** (before the finish review and again before Gate C): the run plan carries a `mobile-gate` phase; first-viewport screenshots at 320, 375, 390 and 430 px go to `.olympus/07-mobile/`, the probe (`<CD>/library/gates/mobile/probe.js`) to `.olympus/07-mobile-probe.json`, and `python <CD>/library/gates/mobile/mobile_gate.py <SITE>` exits 0.` | before the anchor |
| H15 | templates/prompts/mobile-app-grade-pass.md | `>    budgets in step 2. The builder never writes `10-finish-review.md`.` (57) | `> 5. **Gate M**: a `mobile-gate` phase in the run plan; screenshots at 320, 375, 390 and 430 px in `.olympus/07-mobile/`, `.olympus/07-mobile-probe.json`, and `library/gates/mobile/mobile_gate.py` exiting 0, before the finish review and again before Gate C.` | after the anchor |
| H16 | templates/prompts/mobile-fleet-pass.md | line starting `> **Phase 3 ` (51) | `> **Gate M, per site.** Each site's run folder gets `07-mobile/` screenshots at 320, 375, 390 and 430 px and `07-mobile-probe.json`; `library/gates/mobile/mobile_gate.py <site path>` exits 0 for every site before Phase 3 starts.` then a line containing only `>` | before the anchor |

Supporting fact: `apollo.py doctor` already warns when Playwright is absent, naming "`measure.mjs` (mobile passes) and visual-qa captures" (library/tools/apollo.py:169-172). So Playwright is the tool this repo assumes for captures, as an optional per-project install.

### 5.7 Checker source, `library/gates/mobile/mobile_gate.py` (draft, never executed: Python is not installed here)

```python
#!/usr/bin/env python3
"""Gate M: phone evidence check for a Convenium.Design project. stdlib only.

    python mobile_gate.py <project> [--routes R ...] [--src DIR ...] [--build-plan PATH]
    python mobile_gate.py --probe <probe.json> --rules-only
    python mobile_gate.py --selftest

Exit 0 pass, 1 rule failed, 2 usage, 3 evidence missing or malformed, 4 evidence stale.
"""
import argparse, datetime as dt, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = "convenium.mobile-probe/1"
WIDTHS = (320, 375, 390, 430)
NAV = {"bottom-tab-bar", "hamburger-drawer", "top-bar-links", "segmented-tabs", "none-single-screen"}
SRC_EXT = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx", ".mjs", ".cjs", ".ts",
           ".tsx", ".vue", ".svelte", ".astro", ".php", ".njk", ".liquid"}
SKIP = {".git", "node_modules", ".olympus", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit",
        ".astro", ".cache", ".vercel", ".turbo", "coverage", "test-results", "playwright-report"}
TOLERANCE_S = 120


class Result:
    def __init__(self):
        self.fails, self.missing, self.stale, self.warns = [], [], [], []

    def code(self):
        return 3 if self.missing else 4 if self.stale else 1 if self.fails else 0


def iso(value):
    try:
        t = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return t.timestamp()


def newest_source(roots):
    best, where = 0.0, None
    for root in roots:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP]
            for fn in fns:
                if os.path.splitext(fn)[1].lower() in SRC_EXT:
                    p = os.path.join(dp, fn)
                    m = os.path.getmtime(p)
                    if m > best:
                        best, where = m, p
    return best, where


def png_width(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">I", head[16:20])[0]


def git_head(project):
    g = os.path.join(project, ".git")
    try:
        head = open(os.path.join(g, "HEAD"), encoding="utf-8").read().strip()
        if not head.startswith("ref:"):
            return head
        ref = head[4:].strip()
        p = os.path.join(g, *ref.split("/"))
        if os.path.isfile(p):
            return open(p, encoding="utf-8").read().strip()
        for line in open(os.path.join(g, "packed-refs"), encoding="utf-8"):
            if line.strip().endswith(" " + ref):
                return line.split()[0]
    except OSError:
        pass
    return None


def check_rules(probe, res, routes_wanted=()):
    if probe.get("schema") != SCHEMA:
        res.missing.append(f"schema: {probe.get('schema')!r}, expected {SCHEMA!r}")
        return
    if probe.get("composed_first") != 390:
        res.fails.append(f"composed_first: {probe.get('composed_first')!r}, must be 390")
    if not str(probe.get("build_id", "")).strip():
        res.fails.append("build_id: empty")
    routes = probe.get("routes") or []
    if not routes:
        res.missing.append("routes: none")
    have = {r.get("route") for r in routes}
    for want in routes_wanted:
        if want not in have:
            res.missing.append(f"{want}: route not in probe")
    for r in routes:
        name = r.get("route", "?")
        nav = str(r.get("navigation_pattern", ""))
        if nav not in NAV and not (nav.startswith("other:") and len(nav) >= 9):
            res.fails.append(f"{name} navigation_pattern: {nav!r}")
        by_w = {v.get("width"): v for v in r.get("viewports") or []}
        for w in WIDTHS:
            v, tag = by_w.get(w), f"{name} {w}"
            if v is None:
                res.missing.append(f"{tag}: viewport entry missing")
                continue
            if v.get("inner_width") != w:
                res.fails.append(f"{tag} inner_width: {v.get('inner_width')!r}, viewport was not {w} wide")
            if v.get("horizontal_overflow") is not False or (v.get("scroll_width") or 0) > w:
                res.fails.append(f"{tag} horizontal_overflow: scroll_width {v.get('scroll_width')!r}")
            t = v.get("tap_targets") or {}
            if not isinstance(t.get("under_44"), list) or not isinstance(t.get("inline_under_24"), list):
                res.missing.append(f"{tag} tap_targets: not measured")
            elif t["under_44"] or t["inline_under_24"] or not t.get("total"):
                res.fails.append(f"{tag} tap_targets.under_44: {len(t['under_44'])} under 44 px, "
                                 f"{len(t['inline_under_24'])} inline under 24 px, total {t.get('total')!r}")
            f = v.get("form_controls") or {}
            if not isinstance(f.get("under_16"), list):
                res.missing.append(f"{tag} form_controls: not measured")
            elif f["under_16"]:
                res.fails.append(f"{tag} form_controls.under_16: {len(f['under_16'])} control(s) under 16 px")
            s = v.get("safe_area") or {}
            sides = set(s.get("env_sides") or [])
            if s.get("viewport_fit_cover") is not True or "bottom" not in sides:
                res.fails.append(f"{tag} safe_area: viewport_fit_cover={s.get('viewport_fit_cover')!r}, sides={sorted(sides)}")
            elif len(sides) < 4:
                res.warns.append(f"{tag} safe_area: only {sorted(sides)}; the shell rule is all four sides")
            p = v.get("primary_action") or {}
            if not (p.get("found") is True and p.get("in_first_viewport") is True and p.get("in_thumb_zone") is True):
                res.fails.append(f"{tag} primary_action: found={p.get('found')!r}, in_first_viewport="
                                 f"{p.get('in_first_viewport')!r}, in_thumb_zone={p.get('in_thumb_zone')!r}")
            m = v.get("media_queries") or {}
            if (m.get("max_width") or 0) > (m.get("min_width") or 0):
                res.warns.append(f"{tag} media_queries: more max-width than min-width rules (desktop-first CSS)")


def check_files(project, probe, probe_path, src_roots, res):
    olympus = os.path.join(project, ".olympus")
    newest, where = newest_source(src_roots)
    if os.path.getmtime(probe_path) < newest:
        res.stale.append(f"probe file is older than {where}")
    for r in probe.get("routes") or []:
        for v in r.get("viewports") or []:
            if v.get("width") not in WIDTHS:
                continue
            tag = f"{r.get('route', '?')} {v.get('width')}"
            rel = str(v.get("screenshot") or "")
            shot = os.path.join(olympus, *rel.split("/"))
            if not rel or not os.path.isfile(shot):
                res.missing.append(f"{tag} screenshot: {rel!r} not found under .olympus/")
                continue
            width = png_width(shot)
            if width is None:
                res.missing.append(f"{tag} screenshot: {rel} is not a PNG")
            elif v.get("dpr") not in (1, 2, 3) or width != v["width"] * v["dpr"]:
                res.fails.append(f"{tag} screenshot: {rel} is {width} px wide, expected width x dpr ({v.get('dpr')!r})")
            if os.path.getmtime(shot) < newest:
                res.stale.append(f"{tag} screenshot: {rel} is older than {where}")
            ts = iso(v.get("captured_at"))
            if ts is None:
                res.missing.append(f"{tag} captured_at: {v.get('captured_at')!r} is not ISO 8601")
            elif ts < newest - TOLERANCE_S:
                res.stale.append(f"{tag} captured_at is earlier than the newest source file {where}")
    head, bid = git_head(project), str(probe.get("build_id", ""))
    if head and bid.startswith("git:") and not head.startswith(bid[4:]):
        res.stale.append(f"build_id {bid} is not the current HEAD {head[:12]}")


def check_build_plan(path, res):
    if not os.path.isfile(path):
        res.warns.append(f"build plan not found at {path}; phone-first heading not checked")
        return
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    find = lambda prefix: next((i for i, l in enumerate(lines) if l.strip().lower().startswith(prefix)), None)
    first, seq = find("## first viewport at 390"), find("## page sequence")
    if first is None:
        res.fails.append("06-build-plan.md: no '## First viewport at 390 px' section")
    elif seq is not None and first > seq:
        res.fails.append("06-build-plan.md: '## First viewport at 390 px' comes after the page sequence")


def load(path, res):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        res.missing.append(f"{path}: {e}")
        return None


def report(res, label):
    for kind, items in (("MISSING", res.missing), ("STALE", res.stale), ("FAIL ", res.fails), ("WARN ", res.warns)):
        for item in items:
            print(kind, item)
    code = res.code()
    print(f"\nCLEAN (Gate M, {label})" if code == 0 else f"\nGate M not passed ({label}): exit {code}")
    return code


def selftest():
    got = []
    for name in ("before", "after"):
        res = Result()
        probe = load(os.path.join(HERE, "fixtures", name, "expected-probe.json"), res)
        if probe is not None:
            check_rules(probe, res)
        got.append(res.code())
    print(f"selftest: before={got[0]} (want 1), after={got[1]} (want 0)")
    return 0 if got == [1, 0] else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="mobile_gate.py", description="Gate M: phone evidence check.")
    ap.add_argument("project", nargs="?")
    ap.add_argument("--probe")
    ap.add_argument("--rules-only", action="store_true")
    ap.add_argument("--routes", nargs="*", default=[])
    ap.add_argument("--src", action="append", default=[])
    ap.add_argument("--build-plan")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)                      # argparse exits 2 on a usage error
    if a.selftest:
        return selftest()
    res = Result()
    if a.rules_only:
        if not a.probe:
            ap.print_usage()
            return 2
        probe = load(a.probe, res)
        if probe is not None:
            check_rules(probe, res, a.routes)
        return report(res, a.probe)
    if not a.project or not os.path.isdir(a.project):
        ap.print_usage()
        return 2
    project = os.path.abspath(a.project)
    probe_path = a.probe or os.path.join(project, ".olympus", "07-mobile-probe.json")
    if not os.path.isfile(probe_path):
        res.missing.append(f"{probe_path}: no probe file")
        return report(res, project)
    probe = load(probe_path, res)
    if probe is not None:
        check_rules(probe, res, a.routes)
        if not res.missing or probe.get("schema") == SCHEMA:
            check_files(project, probe, probe_path, a.src or [project], res)
    check_build_plan(a.build_plan or os.path.join(project, ".olympus", "06-build-plan.md"), res)
    return report(res, project)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```
Review points for whoever applies this: it has not been run; `--routes` uses `nargs="*"` so it must come after the positional project; a `.git` that is a file (worktree) makes `git_head` return None and the HEAD check is skipped; the freshness scan walks the whole project unless `--src` is given.

## 6. Backlog cross-check (CONVENIUM-GAPS.md 1 to 11)

Counts here: 101 registry records, 33 routed (skills.registry.json, counted 03:42). No `relay.py`, `trails.json` or `models.json` anywhere in the tree; the word "relay" does not occur in AGENTS.md, START-HERE.md, CLAUDE.md, USAGE.md or ARCHITECTURE.md.

| # | Backlog item | In this public copy | Evidence |
|---|---|---|---|
| 1 | No trail includes `asset-producer` | Partly visible. `trails.json` does not exist; `ss-full-run` has an `assets` stage with crew `producer` but it outputs only `05-asset-manifest.md`; no ship has a media production stage; `ss-abridged` has no producer at all | workflows.json:69-78, 144-220 |
| 2 | Unrouted skills not projected to `.claude/skills/` | Visible. `higgsfield-generate` and `cinematic-gsap-lenis-motion-system` are `phase=unrouted, enabled=False`; neither has a `.claude/skills/` folder; parity is required only for enabled skills | skills.registry.json (records by id); verify.py:263-268 |
| 3 | No Three.js build body | Visible. `webgl-experience` is `phase=prepare`; `library/skills/03-motion-3d/` has no `webgl-build` | registry record `webgl-experience`; directory listing |
| 4 | No Blender / Scene Builder 3D skill | Visible. Eight `higgsfield-*` folders under `04-media-generation`, none for 3D assets | directory listing |
| 5 | `higgsfield-generate` is CLI-first | Visible. "Wraps the `higgsfield` CLI"; install by curl | library/skills/04-media-generation/higgsfield-generate/SKILL.md:29, :37 |
| 6 | tools.json says Higgsfield MCP `usable: false` | Visible | library/registry/tools.json:35-38 |
| 7 | No test-round resolution field | Visible. The manifest has "Dimensions/aspect" only | templates/05-asset-manifest.md:5, :15-19 |
| 8 | Relay packet quotes `plan["project"]` | Not applicable (no `relay.py`). The template half is visible: the plan JSON has `run`, no `project` | templates/00-run-plan.md:14 |
| 9 | One shared fix counter for every review | Not applicable as written (no `relay.fix_cycles`). Related and visible: `run.json` holds a single `qa_passes`, `finish_verdict`, `finish_score` | templates/run.json:30-32 |
| 10 | 480p test round and "no implementation on the architect model" are user rules | Not applicable (no relay kickoff prompt; `templates/prompts/` holds three mobile prompts only) | templates/prompts/ listing |
| 11 | No Kling skill | Visible. No `kling*` folder under `library/skills/` | directory listing |

Also different from the backlog's picture: AGENTS.md:148-152 has three model tiers (planner, builder, reader) and no "architect" tier; `verify.py --plan` exists here but checks shape only (section 2).

## Not covered

- `library/tools/project.py`, `apollo.py`, `build_index.py`: not read in full. Established only: project.py is a generator with subcommands `claude|codex|ship|digest|plugin|shipyard|all` (project.py:4), it reads workflows.json and dumps `ship-data.js` (project.py:281-305); apollo.py writes the attach text (apollo.py:52, 70). Not established: whether `project.py` hashes or copies anything under `library/gates/` (expected no), and what `apollo.py attach` writes into a project's AGENTS.md (the private copy's triage table mentions the relay).
- `ARCHITECTURE.md`, `USAGE.md`, `README.md`, `PROMPT.md`, `ARCHITECTURE-ESSENTIALS.md`: grepped for phone and browser terms, not read in full. `crew.json`, `slots.json`, `presets.json`, `ship/ship.js` (only :211-212, :253), `briefs/`, `.claude/agents/` (generated copies): not read.
- The three kickoff prompts in `templates/prompts/` were read only around their review and Gate C lines (hooks H14 to H16 in 5.6); the rest of each prompt was seen through grep only.
- `mobile_gate.py` (5.7) and `probe.js` (5.4) are drafts that have never been executed. `fixtures/*/expected-probe.json` are described field by field, not written out, and their pixel values are not measured. `library/gates/mobile/README.md` is named but not drafted.
- H4 idempotence: the wiring script should treat workflows.json as done when the count of lines `          "gate": "M",` equals the count of lines `          "gate": "C",`.
- H2 makes every existing project's old `00-run-plan.md` fail `verify.py --plan` until a `mobile-gate` phase is added. That is the intended effect, but it is a behaviour change for runs already in flight; the lead should decide whether H2 ships in the first wiring pass or a later one.
- `templates/07-qa.json` and `measure.mjs` keep the 24 px threshold; the 24 vs 44 conflict is left for the lead to settle (5.1).
- Not checked: whether `ship/ship.js` shows a fifth gate letter cleanly in the console, beyond the generic `st.gate` branch at :211.
- No tool was run; nothing in sections 5.3 to 5.5 has been executed.
