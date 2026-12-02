# B: skills inventory, vendoring decisions, two new skill outlines

Auditor B. Repo: convenium-design, branch feat/mobile-and-libraries, HEAD 33e1635. Read-only audit; this file is the only write.
Started 03:35 local, hard stop 03:57 (about 20 minutes of working time). Method: one scripted pass over all 101 skill folders (name, size, lines, file count), registry parsed with ConvertFrom-Json, then full reads only of `mobile-app-shell`, `responsive-design`, `webgl-experience`, `visual-qa`, `asset-director` and the heads of `pick-ui-library`, `apple-design`, `impeccable`. Everything else is judged from frontmatter, size and greps; that is stated per row. Paths are relative to the repo root unless absolute.

## 1. Storage, registration, routing, projection

**Source of truth.** `library/skills/<NN-category>/<id>/SKILL.md` (+ optional `references/` or `reference/`, `agents/openai.yaml`, `APOLLO-NOTES.md` for vendored ones). Registry: `library/registry/skills.registry.json`, a flat JSON array, 101 objects, 1722 lines, one key per line, 2-space indent, UTF-8 with non-ASCII characters (en dashes, ×, ≤). Key order per object: `id, name, phase, group, defaultOn, description, runtimePrompt, category, hosts, status, enabled` (two entries, `product-marketing` and `competitor-profiling`, start with `phase` instead of `id`; see line 1298).

**Routing is the `phase` field.** Values in use: `always, diagnose, direct, prepare, build, verify, unrouted`. `library/tools/project.py:20-23` recomputes `enabled = (phase != "unrouted")`. 33 skills are routed (`library/registry/ROUTING-DIGEST.md:8-40`), 68 are unrouted (`ROUTING-DIGEST.md:4`). `UNSORTED.md` reports count 0.

**Generated, never hand-edit** (each root carries `GENERATED.md` + `MANIFEST.txt`; stale files not in the previous manifest are a hard halt, `project.py:7-11`):
- `.claude/skills/` : 38 folders = 33 routed + the 5 ids in `MANUAL_CLAUDE_SKILLS` (`project.py:217-223`: `image, animate, prototype, pick-ui-library, garden-web-design-engineer`). Filter is `project_to_claude`, `project.py:226-233`.
- `.agents/skills/` : all 101 (every record whose `hosts` contains `codex`, `project.py:256-266`).
- `.claude/agents/*.md`, `.codex/agents/*.toml` : 8 agents each, from `library/agents/`.
- `library/registry/ROUTING-DIGEST.md` and `UNROUTED.md` : written by `build_digest` (`project.py:429-462`).
- `ship/data/ship-data.js` (`project.py:276-310`), the shipyard knowledge base, and `.claude-plugin/` (`build_plugin`, `project.py:477`, `PLUGIN_VERSION = "0.4.0"`).
- Root `CLAUDE.md` "Do not" list repeats this: `.claude/`, `.agents/skills/`, `.codex/agents/`, `ship/data/`.

**Consequence for the wiring script.** `apply_wiring.py` may touch only `library/registry/*.json` and files under `library/skills/`; it must not write to any generated tree. After wiring, the applying session runs `python library/tools/project.py all` then `python library/tools/verify.py` (root `CLAUDE.md`, "Rebuild the generated trees"). Until that runs, `verify.py` fails by design (stale digest, stale ship data, projection missing the new folders). Python is not installed on this machine yet, so PLAN.md needs that as an explicit prerequisite step.

**Projection is text-only (important for any asset or 3D library).** `copy_skill_body` (`project.py:153-166`) walks the whole skill folder and reads every file as UTF-8 text, falling back to `errors="replace"` on a decode error (`:163-166`). A binary file inside a skill folder (GLB, PNG, WOFF2, KTX2) is therefore written to `.claude/skills` and `.agents/skills` with its bytes replaced, that is, corrupted. Rule for PLAN.md: new libraries that contain binaries must live outside `library/skills/` (for example a new top-level `library/assets/`), and skill folders added by this upgrade hold text only. **Confirmed on existing files:** 28 binary files sit in 15 skill folders (13 in `remotion-best-practices`, 2 in `remotion-markup`, 1 each in 10 other `remotion-*` skills... and in `scroll-scrubbed-visual-sequence`, `cinematic-scroll-storytelling`, `cinematic-gsap-lenis-motion-system`). Three were compared with their `.agents/skills` copies and all three differ and are larger, the signature of replacement characters: `scroll-scrubbed-visual-sequence/demo/preview.jpg` 104,186 → 195,244 bytes; `cinematic-scroll-storytelling/demo/preview.jpg` 78,320 → 142,149; `remotion-captions/assets/remotion-icon.png` 1,286 → 2,219. This is an existing defect in `project.py`; fixing it is a code edit (read and write bytes for non-text files), so it belongs in NEEDS-OWNER or as one clearly scoped wiring item, not in Additions.

**What `verify.py` checks for a new skill** (`library/tools/verify.py:8-28, 107-147, 191-195, 340-360`): folder has `SKILL.md` whose frontmatter `name:` equals the folder name; registry description is real text; every `slots.json` / `presets.json` skill id is a registry id; every registry skill resolves to an artifact family through its `category` (`library/registry/artifacts.json`, families keyed by category, so an existing category needs no artifacts edit); generated folders match.

**Counts per category** (folders = registry = `.agents/skills`, all 101):

| Category | Skills |
|---|---|
| 01-design-direction | 17 |
| 02-web-build | 9 |
| 03-motion-3d | 31 (8 gsap, 12 remotion) |
| 04-media-generation | 11 (8 higgsfield) |
| 05-content-copy | 3 |
| 06-ops-security | 4 |
| 07-research-intel | 5 |
| 08-qa-review | 6 |
| 09-engineering-workflow | 12 |
| 10-docs-deliverables | 2 |
| 11-meta-system | 1 |

## 2. Coverage: mobile / assets / UI / 3D

Quality: 5 = specific, testable, current; 1 = generic list. "Read" = full SKILL.md read; "head" = frontmatter + grep only.

### Mobile / responsive / touch

| Skill | Path | Routed | Size | Q | Reason | Lacks |
|---|---|---|---|---|---|---|
| `mobile-app-shell` | `library/skills/02-web-build/mobile-app-shell/` | build; workflows `ss-mobile-retrofit` (`workflows.json:223-229`) and `ss-mobile-fleet` (`workflows.json:293-299`) | 27 KB, 6 files, 174 lines | 5 | Read. Numbers everywhere: device matrix (`SKILL.md:144`), screen budgets (`:43-46`), svh/dvh/vh by job (`:117-118`), 44/24 px (`:119-120`), INP (`:121`), emulation blind spots (`:135-142`) | It is a **retrofit** skill ("Rebuild a site's phone experience", `SKILL.md:3`); nothing routes phone rules into `direct` or `prepare`, so a new design is still conceived at desktop and repaired later. Installability is two lines (`:92-93`): no standalone-mode behaviour, storage separation, service worker, status-bar style, external-link behaviour. No screenshot-judging rubric for phone frames. |
| `responsive-design` | `library/skills/02-web-build/responsive-design/` | unrouted (not in `.claude/skills`) | 44 KB, 6 files, SKILL.md 47 lines | 3 | Read. Body is a list of headings; substance is in `references/*.md` | SKILL.md line 26 says "the navigation tier above" but no such tier exists in the file (truncated during vendoring). Breakpoints fixed at 640/768/1024 (`references/details.md:57-59`). |
| `mobile-ios-design` | `library/skills/02-web-build/mobile-ios-design/` | unrouted | 49 KB, 5 files, 262 lines | not read | native iOS (SwiftUI) per `VERSIONS.md:18` | Native, not web; no home-screen web app content |
| `gesture-patterns` | `library/skills/02-web-build/gesture-patterns/` | unrouted | 2.8 KB, 51 lines | 2 (size) | head only | Too short to carry thresholds |
| `ui-ux` | `library/skills/01-design-direction/ui-ux/` | diagnose, defaultOn | 91 KB, 15 files | not read | description claims "mobile priorities" (`ROUTING-DIGEST.md:14`) | Only upstream place where phone thinking enters before build; depth unverified |
| `impeccable` `reference/adapt.md`, `ios.md`, `android.md`, `adapt.native.md`, `audit.native.md` | `library/skills/01-design-direction/impeccable/reference/` | build, defaultOn (whole skill) | 10.3 / 3.0 / 3.3 / 3.9 / 8.4 KB | 4 | grep only. `adapt.md:203` mobile-first rule; `ios.md:20` 44 pt; `android.md:20` 48 dp | Older than the 4.9.2 copies (section 4) |
| `better-layout`, `better-ui`, `better-accessibility` | `01-design-direction/`, `08-qa-review/` | unrouted (only `better-interface` is routed, verify) | 19 / 32 / 36 KB | not read | `better-accessibility/SKILL.md:51` gives 24 px AA floor, 44 px touch, 40 px desktop | `mobile-app-shell/SKILL.md:13` delegates "layout and safe-area rules" to `better-layout`, which is unrouted |

### Assets / media / imagery / icons / fonts

| Skill | Path | Routed | Size | Q | Reason | Lacks |
|---|---|---|---|---|---|---|
| `asset-director` | `library/skills/04-media-generation/asset-director/` | prepare; slot default (`slots.json:138-141`); preset (`presets.json:31`) | 2.9 KB, 47 lines | 3 | Read. Sound process (inventory, manifest, rights, approval) | **No library at all**: names no icon set, no font source, no stock source, no 3D model source, no formats/sizes table (AVIF/WebP widths, favicon and app-icon sizes, OG image). "licensed library media with recorded terms" is the whole of it. This is complaint (2). |
| `image` | `04-media-generation/image/` | unrouted, hand-projected to Claude | 30 KB | not read | generic image generation | |
| `garden-gpt-image-2` | `04-media-generation/` | unrouted | 817 KB, 103 files | not read | prompt gallery | |
| `higgsfield-*` (8) | `04-media-generation/` | unrouted | 3.7 KB to 699 KB | not read | vendor-specific generators; upstream commit "not recorded" (`VERSIONS.md:10`), and the lock file path it cites (`unused/root-docs/skills-lock.json`) does not match where the file is (`third-party/skills-lock.json`) | |

No skill covers icons, font selection/licensing/loading, or favicon and app-icon sets.

### UI components / design systems / libraries

| Skill | Path | Routed | Size | Q | Reason | Lacks |
|---|---|---|---|---|---|---|
| `pick-ui-library` | `library/skills/02-web-build/pick-ui-library/` | unrouted; slot candidate (`slots.json:95`); hand-projected to Claude (`project.py:221`) | 4.4 KB, 77 lines | 4 | head + section list (`SKILL.md:20, 30, 43, 52, 59`): one pick per task | `disable-model-invocation: true` (`SKILL.md:4`), so it never triggers; React-only; no provenance or licence recorded (section 5) |
| `impeccable` | `01-design-direction/impeccable/` | build, defaultOn | 3.07 MB, 153 files | 4 | owns PRODUCT.md / DESIGN.md / tokens (`ROUTING-DIGEST.md:33`) | older than 4.9.2 |
| `emil-design-eng` | `01-design-direction/` | build, defaultOn | 27 KB, 674 lines, 1 file | not read | component feel | provenance not in `VERSIONS.md` |
| `better-ui` | `01-design-direction/` | unrouted | 32 KB | not read | | |
| `prototype` | `02-web-build/` | unrouted, hand-projected | 15 KB | not read | variants behind a picker | |
| `garden-web-design-engineer` | `02-web-build/` | unrouted, hand-projected | 230 KB, 39 files | not read | `SKILL.md:335` "Touch targets ≥ 44px" | |

No registry of UI element recipes (nav patterns, sheets, tab bars, forms, tables on phones) exists beyond `mobile-app-shell/reference/shell/`.

### 3D / WebGL / Three.js

| Skill | Path | Routed | Size | Q | Reason | Lacks |
|---|---|---|---|---|---|---|
| `webgl-experience` | `library/skills/03-motion-3d/webgl-experience/` | prepare; slot candidate (`slots.json:126-127`) | 2.8 KB, 46 lines, 3 files | 3 | Read. A go/no-go test and a spec checklist; ends "Return a go/no-go verdict and the WebGL contract" (`SKILL.md:45`) | No build body: no loader, compression, lighting, input, DPR tiers as numbers, disposal code. `references/budget.md` explicitly refuses numbers ("Set project-specific targets instead of pretending one universal budget exists"). Confirms backlog item 3. |
| `library/knowledge/03-skill-briefs/webgl-implementation-guardrails.md` | knowledge, not a skill | not projected | not read | | A brief for exactly this gap already exists; the Sonnet session should read it before writing `threejs-build`. |

No other 3D skill exists; the 31 skills of `03-motion-3d` are GSAP (8), Remotion (12), scroll/cinematic (3), animation review (5), `video`, `game-feel`, `webgl-experience`.

### QA / review steps that take or judge screenshots

| Skill | Routed | Q | Finding |
|---|---|---|---|
| `visual-qa` (`library/skills/08-qa-review/visual-qa/SKILL.md`, 39 lines) | verify, defaultOn; slot default (`slots.json:184-187`) | 3 | Read. Matrix is "representative wide desktop and narrow mobile widths" (`SKILL.md:12`): **no widths, no device list, no phone-specific defect checklist, no rule that phone frames are judged first**. `mobile-app-shell` has the device matrix (`SKILL.md:144`) but `visual-qa` does not point to it. |
| `award-rubric` (47 lines) | direct | not read | scores the frozen direction; whether it scores a phone frame is not established |
| `better-interface` | verify | not read | umbrella over unrouted `better-*` bodies |
| `interface-review`, `better-accessibility` | unrouted | not read | |
| `ux-evidence-audit` (50 lines) | diagnose, defaultOn | not read | description names "responsive" evidence |

### Overlap clusters

1. **Tap targets and responsive floor**: `mobile-app-shell` §5, `responsive-design` Best Practices, `impeccable/reference/adapt.md`, `better-accessibility`, `garden-web-design-engineer`. Five statements of the same rule.
2. **Native platform conventions**: `mobile-ios-design` (wshobson), `apple-design` (WWDC-derived), `impeccable/reference/ios.md` (ehmo-derived). Three iOS sources with different lineages.
3. **Finish/critique**: `impeccable` (build), `better-interface` (verify), `interface-review` (unrouted), `visual-qa` (verify), `award-rubric` (direct), `emil-design-eng` (build). Six reviewers; only `visual-qa` requires browser evidence.
4. **Animation review**: `review-animations`, `improve-animations`, `find-animation-opportunities`, `animate`, `gsap-performance`.
5. **Image generation**: `image`, `garden-gpt-image-2`, 8 `higgsfield-*`.

### Contradictions on mobile

| Topic | Statement A | Statement B |
|---|---|---|
| Tap target minimum | 44×44 px primary, 24×24 hard floor with 8 px clearance (`mobile-app-shell/SKILL.md:119-120`) | "44x44px minimum" with no floor (`responsive-design/SKILL.md:36`); 48×48 dp (`impeccable/reference/android.md:20`); 44 px touch **and 40 px desktop** (`better-accessibility/SKILL.md:51`). Not wrong individually (pt, dp and CSS px differ), but no skill says which governs a web build. Proposed rule for the new skill: web = CSS px, 44 primary, 24 floor; 48 only for Android-native. |
| Phone breakpoint | shell applies at ≤ 767 px (`mobile-app-shell/SKILL.md:80`); primary band 360 to 430 (`:8`) | Tailwind-style 640/768/1024 `min-width` ladder (`responsive-design/references/details.md:57-59`); `sizes="(max-width: 640px) 100vw"` (`details.md:378`) versus `(max-width: 768px)` (`impeccable/reference/adapt.md:272`) |
| Direction of authoring | mobile-first `min-width` (`impeccable/reference/adapt.md:203, 312`; `responsive-design/SKILL.md:30`) | `mobile-app-shell` ships its shell as "one media-query layer" over an existing desktop site (`SKILL.md:149-150`), which is a `max-width` retrofit by construction. Correct for a retrofit, but it is the only routed mobile skill, so the pipeline's default behaviour is desktop-first plus repair. |
| Viewport height | `100svh` first screen, `100dvh` sticky stages, `vh` runways (`mobile-app-shell/SKILL.md:117-118`) | "100vh issues on mobile browsers" named with no fix (`responsive-design/SKILL.md:43`) |
| Real devices | "Test Real Devices: Simulators don't catch all issues" (`responsive-design/SKILL.md:34`) | `mobile-app-shell` §6 verifies by emulation plus "one WebKit iPhone pass" (`SKILL.md:144-145`); neither lists what **cannot** be verified without hardware. |

## 3. Reachability

- **Registered but missing a body:** none. Registry ids (101) = `library/skills/*/*` folders (101).
- **On disk but not registered:** none.
- **`.agents/skills` versus library:** same 101 names; spot checks equal (`mobile-app-shell/SKILL.md` SHA-256 identical in `library/`, `.agents/`, `.claude/`; `impeccable` 153 files in all three). A full per-file hash comparison was not run.
- **Registered, unrouted, and absent from the Claude host (63 skills):** 68 unrouted minus the 5 hand-projected. Those that matter for the three complaints: `responsive-design`, `mobile-ios-design`, `gesture-patterns`, `better-layout`, `better-ui`, `better-typography`, `better-colors`, `better-accessibility`, `interface-review`, `gamified-ui`, all `higgsfield-*`, `garden-gpt-image-2`, all `remotion-*`, `video`. This is backlog item 2.
- **Dangling delegation:** `mobile-app-shell/SKILL.md:12-15` hands off to `better-layout`, `gesture-patterns`, `mobile-ios-design` and `responsive-design`. On Claude Code none of the four is in `.claude/skills`, so the Skill tool cannot open them; they are reachable only by reading `library/skills/...` by path, and only when Convenium's root is readable from the project. The body admits this for one of the four ("unrouted — load its references only when needed", `:15`). `better-interface` (routed, verify) has the same problem with the other `better-*` bodies.
- **`pick-ui-library` cannot self-trigger:** `disable-model-invocation: true` (`SKILL.md:4`) plus `phase: unrouted`. It is a slot candidate (`slots.json:95`), so it runs only when a slot or a person names it.
- **Referenced but not owned:** `external-skills.json` lists 10 plugin ids, 7 builtin ids and 1 unresolved (`claude-api`). Among them `anthropic-skills:frontend-design` and `anthropic-skills:web-design-pro` are filed as builtin; on this machine they appear as separate plugins, so that classification is machine-dependent.
- **Stale record:** `third-party/VERSIONS.md:10` cites `unused/root-docs/skills-lock.json`; the file is at `third-party/skills-lock.json` and there is no `unused/` directory at the repo root.

## 4. impeccable: repo copy versus Codex copy

**Repo copy** (`library/skills/01-design-direction/impeccable/`): `SKILL.md` 10,588 bytes, no version in frontmatter (explained in `third-party/VERSIONS.md:24`), `reference/` 35 files, `agents/`, `scripts/`; 153 files, 3.07 MB. It is projected with scripts to both hosts.
**Codex copy** (the owner's personal `~/.codex/skills/impeccable`, outside the repo): `SKILL.md` 12,769 bytes, `metadata.version: 4.9.2`, `scripts/VERSION` present, `reference/` 45 files, 5 agent TOMLs + `openai.yaml`, `scripts/` with a launcher, a `.cmd`, a 566 KB browser bundle and data. No LICENSE or NOTICE file anywhere in it.

**File-level diff of `reference/`:**
- Only in the Codex copy (10): `component-review.md` (8.0 KB), `critique-rubric.md` (19.9 KB), `foundations.md` (7.6 KB), `generate.md` (13.2 KB), `mode-operate.md` (4.7 KB), `mode-persuade.md` (3.6 KB), `mode-read.md` (4.4 KB), `new-work-comp.md` (14.5 KB), `new-work-world.md` (19.9 KB), `region-map.md` (3.4 KB).
- Only in the repo copy: none.
- **The repo copy already has the mobile files.** `ios.md`, `android.md`, `adapt.md`, `adapt.native.md`, `audit.native.md` exist in both. Sizes repo → Codex: `ios.md` 2,975 → 3,812; `android.md` 3,253 → 4,203; `adapt.md` 10,307 → 11,375; `audit.native.md` 8,357 → 8,883; `adapt.native.md` 3,910 = 3,910. So the lead's premise "the repo copy lacks ios.md / adapt.md / android.md" is not correct for this clone: they are present but older.

**What the records say.**
- `third-party/VERSIONS.md:7`: Impeccable, `https://github.com/pbakaus/impeccable`, commit `1cbee026c319af4b8afc95bbf3cd2f736aeab484`, vendored 2026-08-09 (`:22`). Line 24 says "The pinned upstream commit and package version remain recorded here", but **no package version number is recorded** anywhere in the file.
- `third-party/IMPECCABLE-LICENSE.txt`: Apache License 2.0, "Copyright 2025 Paul Bakaus".
- `third-party/IMPECCABLE-NOTICE.md:5-11`: upstream's own notice: `ios.md` and `android.md` are distilled from ehmo's `platform-design-skills`, MIT.
- `third-party/skills-lock.json`: only the 8 `higgsfield-*` skills (source `higgsfield-ai/skills`, SHA-256 per SKILL.md). Impeccable is not in it.
- No statement of changes exists for impeccable, although the repo's `SKILL.md` differs from upstream at least by the removed `version` key (`VERSIONS.md:24`). Apache-2.0 section 4(b) requires modified files to carry a notice of change. That is an existing gap, independent of this upgrade.

**Decision.**
1. Do **not** replace or edit the existing vendored copy (owner's unpushed cleanup may touch it; a full 4.9.2 upgrade changes the launcher and 3 MB of scripts and is an owner decision: list in NEEDS-OWNER as "upgrade impeccable 1cbee02 → 4.9.2 from upstream").
2. Vendor, as an Addition, **text only, exactly five files**, the newer mobile references: `ios.md`, `android.md`, `adapt.md`, `adapt.native.md`, `audit.native.md`. Never `scripts/`, `agents/`, bundles, `.cmd`, `VERSION`, `command-metadata.json`.
3. Do not vendor the ten Codex-only files now. They are sub-pages of the 4.9.2 command router (`mode-*`, `new-work-*`, `generate`, `critique-rubric`) and are addressed by a SKILL.md the repo does not have; copied alone they are unreachable. `critique-rubric.md` is the one worth a Stage-2 look for complaint (3).
4. **Source of the bytes:** the Codex folder is a personal install with no licence file and unknown local edits. Stage 2 must fetch the five files from `https://github.com/pbakaus/impeccable` at the tag or commit that corresponds to 4.9.2, record that commit, and compare with the Codex copy. If the fetch is impossible, copy from the Codex folder and record "source: local install reporting metadata.version 4.9.2, upstream commit not established".
5. **Target directory (new):** `library/skills/02-web-build/mobile-web-app/reference/impeccable-4.9.2/`. Reason: `copy_skill_body` projects a whole skill folder, so the files reach both hosts with the new original skill, with no extra registry entry and without touching `01-design-direction/impeccable/`.
6. **Licence lines required** (Apache-2.0 §4 a, b, d and upstream's MIT attribution):
   - `third-party/IMPECCABLE-LICENSE.txt` already holds the licence copy: reuse, do not duplicate.
   - New file `library/skills/02-web-build/mobile-web-app/reference/impeccable-4.9.2/NOTICE.md`, exact text:
     ```
     # Notice

     The five files in this directory (ios.md, android.md, adapt.md, adapt.native.md, audit.native.md)
     are copied from Impeccable by Paul Bakaus, https://github.com/pbakaus/impeccable,
     version 4.9.2, commit <FILL IN STAGE 2>, licensed under the Apache License 2.0.
     Copyright 2025 Paul Bakaus. Licence text: third-party/IMPECCABLE-LICENSE.txt in this repository.

     Changes made by Convenium.Design: none to the five files. README.md and this NOTICE.md were added.

     Upstream's own third-party notice applies to ios.md and android.md: they are distilled from
     ehmo's platform-design-skills (https://github.com/ehmo/platform-design-skills, MIT, author ehmo).
     See third-party/IMPECCABLE-NOTICE.md.
     ```
   - One new row for `third-party/VERSIONS.md` (wiring, insert after line 20, the `gesture-patterns` row), exact text:
     `| Impeccable mobile references 4.9.2 (5 text files: ios, android, adapt, adapt.native, audit.native) | https://github.com/pbakaus/impeccable — Apache-2.0, vendored 2026-12-02 into `library/skills/02-web-build/mobile-web-app/reference/impeccable-4.9.2/`; notice beside the files; the older full copy in `01-design-direction/impeccable/` is unchanged | `<FILL IN STAGE 2>` |`
7. **Do they work without the launcher?** Yes as reading matter, with three caveats found by grep: `adapt.md:197` and `adapt.native.md:51` end with a hand-off to `$impeccable polish`; `audit.native.md:105, 124, 130` recommend `$impeccable <command>` names and `:143` asks to save a report; `audit.native.md:3` itself says no browser tooling or detector applies. None of the five calls `scripts/`. README text, exact:
   ```
   # Impeccable mobile references (4.9.2), read-only

   Reference pages only. They are not a second copy of the impeccable skill and there is no launcher here.
   - Where a page says `$impeccable <command>`, use the repo's own impeccable skill
     (library/skills/01-design-direction/impeccable) or simply apply the rule by hand.
   - ios.md and android.md describe NATIVE apps (pt and dp units). For a web build the unit is CSS px
     and mobile-web-app/SKILL.md governs.
   - adapt.md is the web page; read it for the mobile-first breakpoint reasoning.
   - Do not edit these files. Changes go in mobile-web-app/SKILL.md.
   ```

## 5. pick-ui-library and apple-design

### pick-ui-library

- **Already in the public repo:** `library/skills/02-web-build/pick-ui-library/SKILL.md` (4.4 KB, 77 lines), projected to `.agents/skills` and `.claude/skills`. It is not the same file as the Codex copy (SHA-256 differs; the Codex description is shorter and newer).
- **Provenance on record:** `library/knowledge/01-skill-repos/emilkowalski-skills.md:2-11` names `emilkowalski/skills` (`https://github.com/emilkowalski/skills`), "licence: MIT", "verified: '2026-08-28'", and lists `pick-ui-library` and `apple-design` among its skills (`:22, :26`). I did not re-verify this online.
- **Gap:** `third-party/` has no licence text for that repository and `third-party/VERSIONS.md` has no row for any of the nine Emil Kowalski skills in the library (`animate, animation-vocabulary, apple-design, emil-design-eng, find-animation-opportunities, improve-animations, pick-ui-library, prototype, review-animations`). MIT requires the copyright and permission notice to travel with the copies. The Codex copy has no licence file either.
- **Decision:** do **not** copy the Codex version. Keep the existing repo copy untouched. Additions for Stage 2 (needs one fetch): new file `third-party/EMILKOWALSKI-SKILLS-LICENSE.txt` holding the upstream LICENSE verbatim (must be fetched, not typed from memory), and a `VERSIONS.md` row with the commit. If upstream turns out to have no LICENSE file, move all nine to NEEDS-OWNER ("public redistribution without a licence").
- **NEEDS-OWNER:** "Nine skills from emilkowalski/skills are redistributed without the licence text or a VERSIONS.md row; confirm the commit they were taken from."
- **What to write originally instead of re-vendoring:** the library complaint (2) is better served by an original, framework-neutral registry than by a newer copy of a React-only pick list. Outline for an Addition `library/registry/ui-libraries.json` (new file, no existing reader, so no wiring risk): array of `{ "task", "pick", "stack", "licence", "why", "phoneNote" }`, with rows for primitives, sheets/drawers, toasts, command menu, forms, tables/virtualisation, charts, icons, fonts, carousels, date pickers, maps, 3D. Each row written by the Stage-2 session from the libraries' own sites, with licence checked per row. `pick-ui-library` stays as the opinionated shortcut; the new file is the neutral catalogue. (Auditor for libraries should own the row content; this note only fixes the shape.)

### apple-design

Two different skills share this name.
- **Repo copy** `library/skills/01-design-direction/apple-design/SKILL.md` (22 KB, 1 file, 282 lines): motion and gesture principles "distilled" from WWDC talks, per its own line 8; part of the Emil Kowalski set above. Routed `direct`, defaultOn.
- **Hub copy** `.claude/skills/apple-design` in the separate convenium-hub project (13 files, 168 KB): a HIG reviewer whose frontmatter says "123 pages pulled from developer.apple.com"; `references/hig/` holds 12 pages (`color, dark-mode, disclosure-controls, layout, liquid-glass, materials, motion, searching, segmented-controls, sidebars, typography, windows`).
- **Decision: do not vendor the hub copy, in whole or in part.** `references/hig/*.md` is Apple's text; a public repository cannot redistribute it, and the skill has no licence file. Do not copy its SKILL.md either: it would collide with the existing `apple-design` id (`verify.py:123` requires name = folder, registry ids are unique) and its body is built around the HIG pages.
- **NEEDS-OWNER:** "A HIG-based `apple-design` exists in convenium-hub. It cannot go into the public repo. If wanted for private runs, attach it per project as a personal skill under a different name (for example `hig-review`)."
- **Original replacement (Addition), a pointer card.** New file `library/knowledge/07-private-pointers/hig-review.md`, exact text:
  ```
  # Pointer: HIG review skill (not in this repository)

  - What: a reviewer skill grounded in Apple's Human Interface Guidelines.
  - Why it is not here: the guideline pages are Apple's copyright and the skill has no licence file,
    so a public repository cannot carry it.
  - Where: the owner keeps it outside this repository as a personal or project skill. Ask the owner.
  - Public source of the same rules: https://developer.apple.com/design/human-interface-guidelines/
    (read online; quote nothing longer than a sentence).
  - In this repository use instead: `apple-design` (motion and gesture principles),
    `mobile-web-app` (home-screen web apps), and `mobile-web-app/reference/impeccable-4.9.2/ios.md`
    (native iOS conventions, Apache-2.0).
  ```
  The card deliberately gives no machine path, so it holds no personal data.

## 6. Third-party candidates

Nothing was fetched in this run (time). **All rows are "to verify in Stage 2"**: fetch the raw LICENSE and the SKILL.md, record the commit, vendor only text. None may be copied on the strength of this table.

| Candidate | Where to look | Topic | Licence | Status |
|---|---|---|---|---|
| Anthropic `frontend-design` | `https://github.com/anthropics/skills` (folder `skills/frontend-design`) | UI, anti-generic design | to verify (the repo has had per-skill LICENSE.txt files; some skills there are source-available, not open) | to verify in Stage 2; already listed as external in `external-skills.json` |
| Vercel web interface guidelines / React skills | `https://github.com/vercel-labs/agent-skills` | UI rules, React performance | to verify | to verify in Stage 2 |
| Expo skills | `https://github.com/expo/skills` | native mobile (Expo / React Native) | to verify | to verify in Stage 2; native, so low value for web output |
| shadcn/ui | `https://github.com/shadcn-ui/ui` | UI component registry; check whether a skill folder exists | MIT for the library, to verify for any skill text | to verify in Stage 2 |
| ehmo `platform-design-skills` | `https://github.com/ehmo/platform-design-skills` | iOS / Android / web platform rules | MIT per `third-party/IMPECCABLE-NOTICE.md:9-11` (second-hand) | to verify in Stage 2; the best mobile candidate because impeccable already derives from it |
| Impeccable 4.9.2 full upgrade | `https://github.com/pbakaus/impeccable` | finish, critique rubric, modes | Apache-2.0 (in repo) | owner decision, section 4 |
| emilkowalski `animate-expo` | `https://github.com/emilkowalski/skills` | native motion | MIT per repo knowledge file | not needed (rejected as out of scope in `emilkowalski-skills.md:29`) |

For 3D no well-known publisher skill was identified; `threejs-build` is written originally. Already rejected by the owner's 2026-10-19 intake and not to be re-proposed: `ceorkm/mobile-app-ui-design` and `awesome-skills/mobile-app-design` (no licence), `szilu/ux-designer-skill` (`library/knowledge/01-skill-repos/2026-10-19-mobile-ui.md:23-25`).

## 7. Outlines for two original skills

### House conventions found (follow these)

- **Frontmatter:** only `name` and `description`, both single-line. `name` = folder name (`verify.py:123`). Description = what it owns, then "Use when …"; 300 to 700 characters (`mobile-app-shell/SKILL.md:3`, `webgl-experience/SKILL.md:3`). No `license`, no `version`, no `disable-model-invocation`.
- **Body pattern** (in-house build body, `mobile-app-shell/SKILL.md`): `# Title` in sentence case; a 2-line stance; a paragraph "This skill owns … It points out for the rest: …" naming sibling skills in backticks; numbered sections `## 0. Measure …` to `## 7.` with imperative headings; bullets that start with a bold term and carry a number; one table per section at most; a closing `## Before you finish` table of Symptom → Fix. About 170 lines, 10 KB, hard-wrapped near 100 columns, LF line endings.
- **Authorship line** for original text (`gamified-ui/SKILL.md:13-14`): "Authored for Convenium.Design on <date>. It is original text…".
- **Support files:** `reference/` in `mobile-app-shell`, `references/` in `webgl-experience` and `gamified-ui`. Use `reference/` for `mobile-web-app` (sibling of `mobile-app-shell`) and `references/` for `threejs-build` (sibling of `webgl-experience`).
- **Optional `agents/openai.yaml`** (`webgl-experience/agents/openai.yaml`): three keys under `interface:` : `display_name`, `short_description`, `default_prompt` with `$skill-id`.
- **Registry entry:** 16 lines, keys in the order shown below; `hosts` always `claude, codex, studio`; `status: "active"`; `enabled` true when routed; `runtimePrompt` one or two sentences for routed skills, `""` for unrouted.
- **Tone:** declarative, numeric, no marketing words; rules are testable ("each one is checkable, none is taste", `mobile-app-shell/SKILL.md:109`).

### 7a. `mobile-web-app`

Path (Addition): `library/skills/02-web-build/mobile-web-app/SKILL.md` (+ `reference/impeccable-4.9.2/` from section 4, + `agents/openai.yaml`).

Frontmatter, exact:
```
---
name: mobile-web-app
description: Build a site that is added to the iPhone or Android home screen and runs standalone. Owns the manifest and Apple meta tags, the separate storage and sign-in state of an installed web app, safe areas, dynamic viewport units, the 16 px input rule, touch-only interaction, in-app navigation without browser chrome, service worker scope and update flow, and the list of things only a real device can prove. Use when a site must be installable, when it will be opened from a home-screen icon, or when a phone design is conceived from scratch rather than retrofitted (for a retrofit of an existing site use mobile-app-shell).
---
```

Opening (exact): "A home-screen web app is a different runtime from a browser tab. It has no address bar, no back button, its own storage, and it is judged against native apps. Design it at 390×844 first; desktop is the adaptation." Then: "This skill owns standalone behaviour. It points out for the rest: page budgets, scrub media, the tab bar kit and the emulation checks are `mobile-app-shell`; native platform conventions are in `reference/impeccable-4.9.2/` (read its README first); component feel is `emil-design-eng`; the finish review is `visual-qa`." Then: "Authored for Convenium.Design on 2026-12-02. It is original text."

Sections and key rules:

**## 0. Decide the mode first**
- Write into `06-build-plan.md`: `display` mode (`standalone` default; `browser` means this skill stops here), target OS versions, whether sign-in exists, whether offline is promised.
- Detect at runtime with `matchMedia('(display-mode: standalone)')` (plus `navigator.standalone` on iOS) and set a `data-standalone` attribute on `<html>`; style from that, never from user-agent strings.

**## 1. Manifest and head**
- `manifest.webmanifest`: `name`, `short_name` (≤ 12 characters), `id`, `start_url` and `scope` relative to the deployed base, `display: "standalone"`, `background_color` and `theme_color` from `DESIGN.md`, `icons` 192 and 512 `any` plus a 512 `maskable` with the mark inside the central 80 % safe zone.
- iOS head: `<link rel="apple-touch-icon" href="…180.png">` (180×180, opaque, no transparency, no pre-rounded corners), `<meta name="apple-mobile-web-app-title">`, `<meta name="mobile-web-app-capable" content="yes">` together with the `apple-` prefixed form for older iOS, `<meta name="apple-mobile-web-app-status-bar-style">`.
- Status-bar style is a layout decision: `default` keeps a bar above the page; `black-translucent` draws the page under the status bar, so the top safe-area inset becomes mandatory. State which one in the plan.
- `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`. Never `user-scalable=no` or `maximum-scale=1`.
- `theme-color` once per colour scheme with `media="(prefers-color-scheme: …)"`.

**## 2. Storage and sign-in are separate from Safari**
- On iOS an installed web app has its own cookie jar and its own localStorage / IndexedDB / Cache Storage. A visitor signed in in Safari is signed out in the installed app; a cart filled in Safari is empty.
- Rules: the first standalone launch must work signed out; never assume state from the tab; put any hand-over in the URL the manifest starts at or ask the user to sign in again; `start_url` must not depend on a session.
- Sign-in flows that leave the scope (OAuth, magic links from the mail app) open in a browser sheet or in Safari and may not return to the app: prefer a code the user types, or a same-scope redirect, and test the full round trip on hardware.
- Storage can be evicted; treat local data as a cache of the server, and request `navigator.storage.persist()` only where the product depends on it.

**## 3. Safe areas and viewport units**
- Pad all four sides: `padding-top: max(var(--margin), env(safe-area-inset-top))` and the same for right, bottom, left. Fixed bars add the inset to their own height, not to the page.
- Units by job: first screen `100svh`; full-height app shells and sticky stages `100dvh`; never bare `100vh` for anything that must fit the screen. Give a `vh` fallback line before the `dvh` line.
- In standalone there is no collapsing toolbar, so `svh` = `dvh` = `lvh`; the same CSS must also be right in a tab, where they differ. Test both.
- Landscape: left and right insets are non-zero on notched phones. Either support landscape with those insets or lock expectations in the plan (`orientation` in the manifest is a hint, not a lock on iOS).
- The home indicator overlaps the bottom 34 px on most iPhones: no tap target inside `env(safe-area-inset-bottom)`.

**## 4. Inputs, keyboard and zoom**
- Every `input`, `select`, `textarea` computes to ≥ 16 px font size, or iOS zooms on focus and does not zoom back. Fix the font size; do not disable zoom.
- Set `inputmode`, `autocomplete`, `enterkeyhint` on every field; one-time codes use `autocomplete="one-time-code"`.
- The on-screen keyboard does not resize the layout viewport on iOS: keep the focused field and its submit control visible with the `visualViewport` API or `scroll-margin-bottom`; never pin a bottom bar under the keyboard.
- Tap targets: CSS px govern on the web. Primary ≥ 44×44, hard floor 24×24 with 8 px clearance (same numbers as `mobile-app-shell` §5; the 48 dp figure in `android.md` is for native Android).

**## 5. Touch, not hover**
- No information or action that exists only on hover. Wrap hover styles in `@media (hover: hover) and (pointer: fine)`.
- Give every control an `:active` state that responds within 100 ms; remove the grey tap flash only if a designed pressed state replaces it.
- `touch-action: manipulation` on controls; `overscroll-behavior: contain` on sheets and rails so they do not drag the page; decide pull-to-refresh explicitly (standalone has no reload button, so offer a refresh affordance).
- No long-press-only actions; `-webkit-touch-callout` and text selection are switched off only on chrome, never on content.

**## 6. Navigation without browser chrome**
- There is no back button on iOS standalone. Every screen deeper than a tab root shows its own back control, top-left, ≥ 44 px, and the history stack must make it work (`history.back()` with a fallback route when the stack is empty, as after a cold launch on a deep link).
- Links that leave `scope` leave the app: on iOS they open in an in-app browser sheet or Safari. Mark them as external in the design, never use them for a primary flow, and never `target="_blank"` an in-scope link.
- No reload and no URL to copy: provide a share action (`navigator.share`) where sharing matters, and restore scroll position and tab state on relaunch.
- Tab bar rules, sizes and the kit are `mobile-app-shell` §3; do not restate them.

**## 7. Service worker: scope and updates**
- Only add one if the plan promises offline, repeat-visit speed or push. A service worker is not required for installation on iOS.
- Serve the worker file from the scope root (or send `Service-Worker-Allowed`); its scope must equal the manifest `scope`.
- Cache by kind: app shell = precache with revisioned file names; HTML = network-first with an offline page; images = stale-while-revalidate with a size cap; API = never cached by default.
- Update flow, written down before coding: new worker installs → waits → the page shows "Update available" → on tap `postMessage('SKIP_WAITING')` → `controllerchange` → one reload. Never call `skipWaiting()` unconditionally on a site with multi-step forms.
- Version the cache name; delete old caches in `activate`; ship a kill switch (a worker that unregisters itself) with the first release.
- Serve `sw.js` and the manifest with `Cache-Control: no-cache`.

**## 8. What a real device must prove**
Table (Check | Why emulation cannot show it): status-bar style and the real top inset; home-indicator overlap; keyboard covering a field or a bottom bar; focus zoom at < 16 px; separate storage (sign in in Safari, open from the icon, confirm signed out); external-link behaviour and the return path; OAuth / magic-link round trip; icon and splash appearance on the home screen and in the app switcher; update flow after a second deploy; scroll momentum, rubber-banding and 120 Hz smoothness; real GPU and thermal behaviour; push permission on an installed app. Rule: if no device was available, the hand-off says so in one line per unverified item. Never write "verified on iPhone" from an emulator run.
Emulation that is still worth doing first: the `mobile-app-shell` §6 list and device matrix.

**## Before you finish** (Symptom → Fix table, about 12 rows): signed out after install → §2; content under the clock → status-bar style + top inset; page zooms on focus → 16 px; dead end with no back control → §6; bottom bar under the keyboard → `visualViewport`; `100vh` shell taller than the screen → `100dvh`; users stuck on an old version → update flow; hover-only menu → §5; primary link opens Safari → keep it in scope; transparent or rounded apple-touch-icon → opaque square 180; `maximum-scale=1` in the viewport tag → remove; "verified on device" claimed from emulation → list as unverified.

`agents/openai.yaml`, exact:
```
interface:
  display_name: "Mobile Web App"
  short_description: "Build installable home-screen web apps"
  default_prompt: "Use $mobile-web-app to make this site work as a standalone home-screen app."
```

Registry lines, exact. **Anchor:** in `library/registry/skills.registry.json` find the line `    "id": "mobile-app-shell",` (line 1468 at HEAD 33e1635); the first following line that is exactly `  },` (line 1483) closes that entry; insert the block **after** it. Idempotence test: skip if the file contains `"id": "mobile-web-app"`. Write as UTF-8, LF, no BOM.
```
  {
    "id": "mobile-web-app",
    "name": "Mobile Web App",
    "phase": "build",
    "group": "Web Build",
    "defaultOn": false,
    "description": "Build a site that is added to the phone home screen and runs standalone: manifest and Apple meta tags, storage and sign-in separate from the browser, safe areas, dynamic viewport units, 16 px inputs, touch-only interaction, navigation without browser chrome, service worker scope and update flow, and what only a real device can prove.",
    "runtimePrompt": "Design the phone screen first at 390x844 and treat the home-screen app as its own runtime: separate storage, no back button, no hover, safe areas on four sides, 16 px inputs. List every check that was not run on a real device.",
    "category": "02-web-build",
    "hosts": [
      "claude",
      "codex",
      "studio"
    ],
    "status": "active",
    "enabled": true
  },
```
Why `phase: build` and not `unrouted`: an unrouted skill is not projected to `.claude/skills` unless `MANUAL_CLAUDE_SKILLS` in `project.py:217` is edited (a code edit). Routing it is the smaller wiring and makes it appear in `ROUTING-DIGEST.md` on the next rebuild. Cost: one more frontmatter in the Claude system prompt per turn.

Pointer line (wiring, optional but recommended), `library/skills/02-web-build/mobile-app-shell/SKILL.md`: after line 93 (exact text `  icons, `apple-touch-icon`.`) insert the line
`  Standalone behaviour after install (storage, navigation, service worker) is `mobile-web-app`.`
Idempotence test: skip if the file contains `is `mobile-web-app`.`

### 7b. `threejs-build`

Path (Addition): `library/skills/03-motion-3d/threejs-build/SKILL.md` (+ `references/budgets.md`, + `agents/openai.yaml`). Read `library/knowledge/03-skill-briefs/webgl-implementation-guardrails.md` first; it records that an earlier `three-js-implementation` skill was deleted in the unification, and the backlog (`CONVENIUM-GAPS.md:16`, item 3) asks for it back as a build body. The backlog calls it `webgl-build`; the lead's name `threejs-build` is used here. PLAN.md should state the two names are the same thing.

**Relation to `webgl-experience`:** `webgl-experience` (phase `prepare`) answers *whether* and writes the WebGL contract into `06-build-plan.md` (`webgl-experience/SKILL.md:45`). `threejs-build` (phase `build`) is opened only when that contract exists and says go; it implements the contract and never reopens the verdict. If no contract exists, it stops and sends the run back to `webgl-experience`. `webgl-experience/references/budget.md` asks for project-specific targets; `threejs-build/references/budgets.md` supplies default numbers to start from.

Frontmatter, exact:
```
---
name: threejs-build
description: Implement an approved Three.js scene on a website. Owns the GLB pipeline (export, meshopt or Draco, KTX2 textures), the renderer and lighting setup, pointer picking with raycast hover, DOM-projected controls that keep the scene accessible, device-pixel-ratio and quality tiers, the render loop and its pauses, full disposal, and the reduced-motion, no-WebGL and context-loss fallbacks with phone GPU budgets. Use only after webgl-experience returned a go verdict and a WebGL contract; it builds that contract and does not decide whether 3D is justified.
---
```

Opening (exact): "A 3D scene on a website is a guest in a document. The document must work without it, the scene must leave no trace when it goes, and a three-year-old phone sets the budget." Then the "points out" paragraph: go/no-go and the contract are `webgl-experience`; scroll choreography is `gsap-scrolltrigger` and `scroll-scrubbed-visual-sequence`; React lifecycle is `gsap-react`; phone layout around the canvas is `mobile-app-shell`; model sourcing and rights are `asset-director`. Authorship line as above.

Sections and key rules:

**## 0. Read the contract, then measure the asset**
- Refuse to start without the WebGL contract from `06-build-plan.md`. Copy its budget table into the task.
- Inspect every model before writing code: triangles, draw calls (meshes × materials), texture count and dimensions, file size, animation clips. A model over budget is an asset problem; fix it in the pipeline, not in the renderer.

**## 1. GLB pipeline**
- One format in production: binary glTF (`.glb`), Y-up, metres, real-world scale, transforms applied, one root.
- Geometry compression: meshopt (`EXT_meshopt_compression`) as the default because its decoder is small and fast and it also compresses animation and morph data; Draco only when the file is geometry-dominated and static. Never both on one primitive.
- Textures: KTX2 / Basis (UASTC for normal maps, ETC1S for colour where banding allows); power-of-two; default cap 1024 px on phones, 2048 px on desktop; ORM packed in one texture.
- Clean-up pass: weld, dedupe, prune unused nodes, join meshes sharing a material, instance repeats (`InstancedMesh`), resample animations.
- Loading: `GLTFLoader` with `MeshoptDecoder` (and `DRACOLoader` / `KTX2Loader` only when used); decoders self-hosted, not from a third-party CDN; a single `LoadingManager`; the poster image is in the DOM from first paint and the canvas fades in over it only after the first rendered frame.
- Record for each asset in the asset manifest: source, licence, original and shipped size, triangle count.

**## 2. Renderer, colour and lighting**
- One renderer and one canvas per page. `antialias` decided once at creation (off on tier-low), `alpha: true` only if the page shows through, `powerPreference: 'high-performance'` only for the hero scene.
- Colour: sRGB output, colour textures tagged sRGB, data textures linear; one tone mapping choice (ACES or Neutral) fixed in the plan and matched against the `DESIGN.md` palette on screen.
- Lighting recipe by cost: (1) an environment map (prefiltered, small HDR or a generated room) for all ambient and reflections; (2) one directional key light; (3) shadows last: baked, or a contact-shadow plane, or one shadow map at 1024 with a tight frustum. No real-time shadows on tier-low. No more than 3 dynamic lights.
- Materials: `MeshStandardMaterial` by default; `MeshPhysicalMaterial` (transmission, clearcoat) is a budget line and is switched off on phones.
- Post-processing is opt-in per effect with a frame-time cost written down; none on tier-low.

**## 3. Quality tiers and DPR**
- Three tiers decided at start and adjustable at runtime: `high` (desktop, discrete or recent integrated GPU), `mid` (recent phones, laptops), `low` (older phones, Save-Data, battery saver where detectable).
- DPR cap: `renderer.setPixelRatio(Math.min(devicePixelRatio, cap))` with cap 2 (high), 1.5 (mid), 1 (low). A phone at DPR 3 renders 9× the pixels of DPR 1; never pass the raw value.
- Decide the tier from signals, not user-agent: `(pointer: coarse)`, viewport area, `navigator.hardwareConcurrency`, `navigator.deviceMemory` where present, `prefers-reduced-data`. Then verify: measure the first 60 frames and step down one tier if the median frame time exceeds the tier target; step down only, with hysteresis, never oscillate.
- Starting budgets (put the table in `references/budgets.md`; a project's contract overrides it):

| | low (phone) | mid | high |
|---|---|---|---|
| Triangles on screen | ≤ 100k | ≤ 300k | ≤ 1M |
| Draw calls | ≤ 50 | ≤ 100 | ≤ 200 |
| Texture memory | ≤ 64 MB | ≤ 128 MB | ≤ 256 MB |
| 3D transfer (compressed) | ≤ 1.5 MB | ≤ 3 MB | ≤ 6 MB |
| Frame target | 30 fps steady | 60 fps | 60 fps |
| DPR cap | 1 | 1.5 | 2 |

  These are original starting figures, not measurements; the Stage-2 writer keeps the sentence "starting figures; replace with measured numbers from the project's own devices".

**## 4. Render loop**
- Render on demand when nothing moves (static product, orbit only): draw on input and on animation ticks, not every frame.
- Pause when the canvas is off screen (`IntersectionObserver`) and when the tab is hidden (`visibilitychange`); resume without a time jump (clamp delta).
- One clock. If GSAP drives the scene, GSAP's ticker calls `render`; never two `requestAnimationFrame` loops.
- Resize with a `ResizeObserver` on the canvas container, not `window.resize`; update camera aspect and renderer size only when the size changed; keep reserved layout space so there is no layout shift.

**## 5. Pointer picking and hover**
- One `Raycaster`, one pointer vector, pointer events on the canvas only. Raycast against a short list of pickable proxies (low-poly or bounding meshes), never the whole scene; throttle to once per frame, and only when the pointer moved.
- Hover is an enhancement: on `(pointer: coarse)` there is no hover, so tap selects and a second tap or a visible button acts. Cursor changes to `pointer` over pickables.
- Do not block scroll: `touch-action: pan-y` on the canvas unless the contract gives the scene the gesture; orbit controls on phones need an explicit "drag to rotate" mode or a two-finger rule.

**## 6. DOM-projected controls**
- Every action a person can take in the scene exists as a real `<button>` or `<a>` in the DOM, in reading order, with a text name. The scene is `aria-hidden="true"` or has `role="img"` with a text alternative; it is never the only way to reach something.
- Position labels and hotspot buttons by projecting the 3D anchor to screen space each rendered frame (`vector.project(camera)` → CSS `translate3d`), hide them when behind the camera or occluded, and keep them ≥ 44×44 px on phones.
- Focus and hover are one state: focusing the DOM button highlights the mesh; hovering the mesh highlights the button. Keyboard order follows the DOM, not camera distance.
- Announce scene state changes in a polite live region; text content stays in the DOM, not in textures.

**## 7. Fallbacks**
- Order of checks before any 3D code is downloaded: `prefers-reduced-motion: reduce` → poster (or a scene that renders one still frame, with no autoplay and no scroll-linked camera); no WebGL2 context → poster; Save-Data / `prefers-reduced-data` → poster with a "Load 3D" button; tier-low with a failed frame test → poster.
- The poster is a real `<img>` (AVIF/WebP, rendered from the same camera), present in the HTML, sized to the reserved box; it is the LCP element. The scene is lazy-loaded with dynamic `import()` after first paint or on approach.
- Handle `webglcontextlost` (prevent default, show the poster) and `webglcontextrestored` (rebuild or stay on the poster). Phones drop contexts when backgrounded.
- No-JavaScript: the poster and all text and links work.

**## 8. Disposal**
- One `dispose()` per scene module, called on route change, on unmount and on fallback: stop the loop; disconnect observers; remove listeners; `traverse` the scene and dispose every geometry, every material and each texture on it (maps, env map, render targets); dispose controls, composer passes, the PMREM generator, decoders; `renderer.dispose()`; remove the canvas; null the references.
- Prove it: mount and unmount 10 times; `renderer.info.memory.geometries` and `.textures` return to the starting numbers and the JS heap does not climb.

**## 9. Verify**
Table (Check | How): frame time per tier on a mid-range Android phone and an older iPhone (real devices; emulation does not model GPU or thermal limits); 5-minute soak for thermal throttling; mount/unmount leak test (§8); context-loss test (`WEBGL_lose_context`); reduced-motion and no-WebGL paths show the poster and every action still works by keyboard; LCP is the poster, CLS 0 from the canvas; transfer size against the budget; picking works by touch; `visual-qa` receives the poster and scene screenshots at the phone matrix.

**## Before you finish** (Symptom → Fix): raw `devicePixelRatio` → cap by tier; loop runs off screen → observer pause; memory climbs across routes → §8; hotspot only clickable in canvas → DOM button; white flash before the model → poster under the canvas; Draco decoder from a CDN → self-host or meshopt; 4096 textures on phones → KTX2 at 1024; real-time shadows on phones → baked or contact plane; two rAF loops → one ticker; scene blocks page scroll → `touch-action: pan-y`; no contract → stop, go back to `webgl-experience`.

`agents/openai.yaml`, exact:
```
interface:
  display_name: "Three.js Build"
  short_description: "Build an approved Three.js scene"
  default_prompt: "Use $threejs-build to implement the approved WebGL contract with fallbacks and disposal."
```

Registry lines, exact. **Anchor:** find the line `    "id": "webgl-experience",` (line 1281 at HEAD 33e1635); the first following line that is exactly `  },` (line 1296) closes that entry; insert the block **after** it. Idempotence test: skip if the file contains `"id": "threejs-build"`.
```
  {
    "id": "threejs-build",
    "name": "Three.js Build",
    "phase": "build",
    "group": "Production",
    "defaultOn": false,
    "description": "Implement an approved Three.js scene: GLB pipeline with meshopt or Draco and KTX2, renderer and lighting, raycast hover, DOM-projected controls, DPR and quality tiers, render-loop pauses, full disposal, and reduced-motion, no-WebGL and context-loss fallbacks with phone GPU budgets. Runs only after webgl-experience returned a go verdict.",
    "runtimePrompt": "Build only the WebGL contract in 06-build-plan.md. Cap pixel ratio by tier, keep every action as a DOM control, ship a poster fallback first, pause off screen, and dispose everything on unmount.",
    "category": "03-motion-3d",
    "hosts": [
      "claude",
      "codex",
      "studio"
    ],
    "status": "active",
    "enabled": true
  },
```
Both blocks end with `  },` and are inserted after an entry that already ends with `  },`, so the array stays valid and the last entry of the file (lines 1705-1721, which the owner's cleanup may move) is never touched. If either anchor id is missing (the cleanup removed or renamed it), the script must stop with an error and not fall back to the end of the file.

Pointer line (wiring, recommended), `library/skills/03-motion-3d/webgl-experience/SKILL.md`: after line 45 (exact text starts `Return a go/no-go verdict and the WebGL contract for `06-build-plan.md`.`) insert an empty line and then
`On a go verdict the build phase loads `threejs-build`, which implements this contract and does not reopen the verdict.`
Idempotence test: skip if the file contains `loads `threejs-build``.

Pointer line (wiring, recommended, closes the QA finding in section 2), `library/skills/08-qa-review/visual-qa/SKILL.md`: after line 12 (exact text starts `Cover agreed routes and at least representative wide desktop and narrow mobile widths.`) insert an empty line and then
`Phone widths are fixed, not chosen by eye: use the device matrix in `mobile-app-shell` §6 (360×780 to 430×932 plus one WebKit iPhone pass) and review the phone frames before the desktop frames.`
Idempotence test: skip if the file contains `review the phone frames before the desktop frames`.

No edit to `slots.json`, `presets.json`, `artifacts.json`, `workflows.json` or `crew.json` is required for either skill: artifact families resolve by category (`verify.py:340-353`), and slots list candidates by choice, not by obligation. Adding `threejs-build` to the motion slot next to `webgl-experience` (`slots.json:125-128`) is optional and was left out to keep wiring minimal.

After wiring: `python library/tools/project.py all`, then `python library/tools/verify.py`. Expected generated changes: two new folders in `.claude/skills` and `.agents/skills`, two new rows in `ROUTING-DIGEST.md` (35 routed), plugin manifest and ship data refreshed.

## Not covered

- Full bodies of about 90 skills were not read (by instruction and by time). Quality scores marked "not read" are not scores.
- `ui-ux`, `award-rubric`, `better-interface`, `interface-review`, `ux-evidence-audit`, `mobile-ios-design`, `gesture-patterns`, `better-layout`: only frontmatter, size and greps. Whether `award-rubric` or `ux-evidence-audit` judge a phone frame is not established.
- `slots.json`, `crew.json`, `workflows.json`, `presets.json`: only grepped for the skills of interest, not read in full. `.claude-plugin/plugin.json`, `marketplace.json`, `.codex/config.toml`: sizes only.
- `library/knowledge/01-skill-repos` and `03-skill-briefs`: three files read in part (`emilkowalski-skills.md`, `2026-10-19-mobile-ui.md`, `webgl-implementation-guardrails.md`).
- No per-file hash comparison of `.agents/skills` and `.claude/skills` against `library/skills`; three spot checks only.
- No online verification of any licence or commit (sections 4, 5, 6). The Impeccable 4.9.2 upstream commit, the emilkowalski/skills licence file and every row of section 6 are open for Stage 2.
- Whether the repo's impeccable `SKILL.md` carries owner edits beyond the removed `version` key was not checked against upstream.
- Backlog items 4, 5 and 11 of `CONVENIUM-GAPS.md` were not read; only item 3 (line 16) and the existence of item 2.
- `project.py` `build_plugin` (line 477), `build_ship` and `build_shipyard` were not read line by line. `copy_skill_body` (lines 153-166) was read: it projects the whole folder as text.
- Binary corruption in projection was confirmed on 3 of 28 binary files (section 1); the other 25 and the `.claude/skills` copies were not compared.
- The budget table in 7b and the device behaviours in 7a are written from general knowledge, not measured here; the Stage-2 writer should keep the "starting figures" wording and re-check iOS behaviours against current Apple and MDN documentation before the skill is merged.
