# Proof of Stage 2

What was applied on branch `feat/mobile-and-libraries` on 2 Dec 2026 and what each check printed. Python 3.12.10, the
repository's own tools, no package installed. Commits after Stage 1: additions, wiring, generated trees, the catalogue
licence check, and a last commit with the review fixes and this file (`git log` lists them). Nothing was pushed.

## 1. The repository's health check

| Moment | Output |
|---|---|
| Baseline, `33e1635` (before any change) | `skills 101 / registry records 101`, `CLEAN (library + system)`; `project.py all --dry-run` plans 0 writes |
| Wiring applied, trees not yet rebuilt (expected to fail) | 6 problems: no `.claude/skills` and no `.agents/skills` folder for `threejs-build` and for `mobile-web-app`, `ship/data/ship-data.js` stale, "generated trees are stale: `project.py all --dry-run` plans 42 write(s)" |
| After `project.py all` and `build_index.py` | `skills 103 / registry records 103`, `CLEAN (library + system)`, exit 0 |
| After the review fixes (checker, probe, verify.py hooks, skill text) and a second `project.py all` | `skills 103 / registry records 103`, `CLEAN (library + system)`, exit 0 |

`project.py all` wrote 17 + 3 + 17 + 3 files the first time (skills and agents for both hosts), the ship console data and the
routing digest (35 active skills, was 33); `UNROUTED.md` (68) and the plugin manifest did not change; after the review
fixes it wrote the two projected copies of the `mobile-web-app` skill. The generated console data shows Gate M before Gate C
in all four ships and Gate S plus `asset-production` before the build in the two design ships. The repository's other
checks: `scripts/validate-system.ps1` exit 0 (CLEAN); `apollo.py doctor` exit 0, it writes nothing, three warnings (no
Playwright, personal skills in the Codex folder named like the repo's, a machine path in `library/tools/origins.json`);
`scripts/validate-project-context.ps1` on a synthetic project with the six template files exit 0, with one removed exit 1.

## 2. Wiring

| Step | Result |
|---|---|
| `apply_wiring.py --check` before | 36 missing, 3 not applicable (`trails.json` is absent in this copy), 1 present (the inbox ignore rule, applied alone with `--only W-10` so delivered cards stay untracked); every anchor was found; exit 1 |
| `--apply` | 36 applied; exit 0 |
| `--check` after | 37 present, 3 not applicable; exit 0 |
| `--apply` a second time | nothing changed; `git status` identical before and after |
| After the review: `verify.py` restored to its original bytes, then `--apply --only H1 --only H1b --only H2 --only H2g --only H2h --only H3` | 6 applied; `--check`: 39 present, 3 not applicable; exit 0 |
| `--self-test` | 14 checks ok: strips each insertion from a temporary copy, re-applies, proves idempotence, valid JSON, `verify.py` still compiles, line endings kept (the CRLF `.gitignore`), and a missing anchor is reported and writes nothing |

The wiring touches 22 hand-written files plus `.gitignore`. The three-commit layout means the generated commit can be
dropped and rebuilt with `project.py all` after the owner's cleanup.

## 3. Gate M

**Checker self-test:** 49 cases ok (three fixtures, then a temporary project). Among them: a fresh project passes; a source
file touched after capture gives 4; a deleted, wrong-width, wrong-height (full-page), blank, header-only or duplicated
screenshot gives 3 or 1; a build plan that is missing, lacks the 390 px section, names two navigation patterns, hides the
section in a code block or leaves the primary action empty fails, while a bold or list-formatted plan passes; a probe that
is `null`, a list, has `NaN`, a duplicate width, a duplicate route or one screenshot used twice gives 3; a probe with a
UTF-8 byte-order mark passes; recorded numbers that contradict each other, a covered primary action, `overflow-x: hidden`
hiding elements, a future `captured_at` and a `build_id` of another commit in a linked git worktree are caught; waivers are
accepted only when the build plan says `Primary action: none`.

**Fixtures** (`library/gates/mobile/fixtures`): the failing page exits 1 with 34 `FAIL` lines (for example `composed_first:
1440`, `navigation_pattern: ''`, at every width `zoomed_out`, `horizontal_overflow` with the culprit `div.wide`, four
tap targets under 44 px, a 14 px input, no `viewport-fit=cover`, no primary action); the fixed page exits 0 with nothing to
report; the tricky page exits 1 with 12 `FAIL` lines (a 30 px button inside a shadow root, a running-text link on a 1.2 line
height, a primary action covered by a cookie banner) and 8 warnings (safe area on one side only, an iframe not inspected).

**Measured, not computed:** the probe was run on all three fixture pages at 320, 375, 390 and 430 px in the Claude Code
browser pane (Chrome mobile emulation, DPR 2), twice: before the first commit and again after the review changed the probe.
The first run found two things the first draft got wrong: an overflowing page makes the browser widen `innerWidth` to the
content width, so the draft probe reported "no overflow" (the probe now measures against `screen.width` and reports
`zoomed_out`), and a bar on the bottom edge measured 667.33 against a 667 px screen, so the first-viewport test allows 1 px.
The screenshots of those runs were not stored; the expected-probe files hold the measured numbers and the self-test writes
synthetic PNGs for the project-mode cases.

**Plan rule** (`verify.py --plan`): the three repository fixtures give 0, 1, 1 (with the gate phase, without it, reviewer
reading desktop first). A further battery of 14 plans made from the passing one, all as intended: the passing plan 0; no
probe phase, reviewer reading desktop first, reviewer that is not an independent critic, reviewer inputs as a string,
outputs as a string, a Gate M stop that does not name the checker, a typo in the concept-only flag, the flag while the plan
builds, and a plan whose critic only comes before the probe phase: 1; a concept-only plan with no build: 0; a plan that is a
JSON list, a phase that is a string, `phases` as an object: 1 without a traceback. `verify.py --mobile`: no evidence 3, no
project 2, `--rules-only` refused 2, `--selftest` passed through 0.

## 4. Phone app (snapshot of 2 Dec 08:59, read-only)

`mobile_gate.py --shots` on `convenium-hub/.worktrees/mobile/docs/mobile/evidence`: 80 PNG files in `m1` and `m2` (ten
screens: `sign-in`, `system-states-offline`, `system-states-unknown`, `today`, `work-company`, `work-leads`,
`work-pipeline`, `work-tasks`, `work-tasks-error`, `work-visit`; each at 320x568, 375x667, 390x844 and 430x932, in light and
dark, DPR 1). All four gate widths are present for every screen; none is missing. (An earlier snapshot at 08:35 held 32
files, four screens; the folder keeps growing as the phone-app session works.)

`mobile_gate.py <worktree> --evidence <evidence folder> --src <worktree>/src/mobile`: **exit 3**, `no probe file`. The
phone app has screenshots but no probe record, so the gate cannot pass. What would make it pass: run `probe.js` in the app
at each of the four widths for each screen (a theme can be a separate route label such as `/today (dark)`), write
`07-mobile-probe.json` beside the screenshots with `dpr: 1`, the nominal `width` and `height`, and each `screenshot` as a path
relative to the evidence folder (any file name works); give the app's build plan a `## First viewport at 390 px` section
with `Navigation pattern:` and `Primary action:` lines (the worktree is a git checkout, so `build_id` must be
`git:<short hash>` of its HEAD); set `data-nav-pattern` and `data-primary-action` in the app. A live probe was not run: it
needs the app's server, which was off limits tonight.

## 5. Independent review of the gate

An Opus reviewer read the checker, probe, runner, README, fixtures, the `verify.py` plan block and the wiring engine, and
attacked them with 62 probe cases and 19 plan cases (verdict: ship after the high and medium fixes). Every high and medium
finding and the cheap low ones are fixed; the reviewer's harness was adapted to expected exit codes and re-run against the
fixed checker with no difference, then its screenshot helper was changed to produce real PNGs because fake ones now fail.

| Finding | Outcome |
|---|---|
| H1 header-only, blank or wrong-height PNGs and copies pass | fixed: whole-file PNG check (chunks, checksums, image data that decompresses), blank frames refused, height must match viewport times ratio, identical files and repeated paths refused |
| H2 `--src` with an empty or missing folder switches freshness off | fixed: a missing folder is exit 2, no source file found is exit 3 |
| H3 a missing build plan disables the plan checks and accepts any waiver | fixed: exit 3 in project mode; the waiver without a plan is accepted only by `--rules-only`, with a warning |
| H4 tracebacks on malformed input | fixed: type guards, `RecursionError` caught, a last-resort handler that ends as exit 3 |
| H5 a duplicate width hides a failing entry | fixed: a repeated width, route or screenshot is malformed evidence |
| H6 contradictory recorded numbers are trusted, `NaN` passes | fixed: counts must agree with the lists, the thumb-zone rule is recomputed from `top`, `bottom`, `fixed` and the screen height, non-finite numbers are refused |
| M1 the plan rule is easy to satisfy | fixed: exact output name in a list, the Gate M stop must name the checker, an independent critic must follow when a design engineer builds, the critic's first input must be the probe file, the flag typo is named, the waiver is refused when the plan builds or outputs code |
| M2 `overflow-x: hidden` on the body with elements sticking out passes | fixed: fails |
| M3 a byte-order mark gives exit 3 | fixed for the probe and the build plan |
| M4 `build_id` ignored in a linked worktree or when not a hash | fixed: `.git` files are followed (with the common folder); in a git checkout `build_id` must be `git:<hash>` of the current HEAD |
| M5 timestamps not checked | fixed in part: future timestamps are malformed and the top-level `captured_at` is checked against the sources; a screenshot file time more than 15 minutes from `captured_at` is a warning only, to avoid false fails |
| M6 inline links: every body link fails 24 px, nav links in a list pass | fixed in the probe: running text means words around the link, height is the line box, the skill asks for body line height 1.5 to 1.6 |
| M7 probe blind spots | fixed: visually hidden skip links ignored, open shadow roots, `@import`ed and adopted sheets read, a covered primary action detected; not fixed and documented: iframes (warned), closed shadow roots, safe area as a text test |
| M8 `--rules-only` prints CLEAN | fixed: labelled "not a Gate M pass", refused by `verify.py --mobile` |
| L1 to L6 plan parsing, source scan, `--plan` crashes on malformed plans, landscape `zoomed_out`, README and waiver polish, the H2 idempotence marker | all fixed (two small guard operations H2g and H2h for the crashes) |

## 6. Catalogues

77 rows in three files (assets 27, UI 25, 3D 25). 65 are `verified 2026-12-02`; 12 stay `to verify` because their licence
pages were blocked, empty or behind a sign-in (listed in `NEEDS-OWNER.md`). Three Haiku readers opened the licence pages
of the sources that have no repository; GitHub's licence endpoint and the npm registry were queried by script for every
repository and package. Findings that corrected the starting lists: React Bits is MIT plus the Commons Clause (no selling or
redistributing the components), Quaternius uses its own licence and not CC0, `@base-ui-components/react` is deprecated in
favour of `@base-ui/react`, Material Web is in maintenance mode, Lucide's file names a subset derived from Feather,
Higgsfield and Kling may train on inputs and outputs and Kling asks written permission for commercial use of output. The
research drafts expected in the overnight folder never arrived, so nothing was merged from them. A reader's summary of a
page is not a legal opinion; open the page again before client use.

## 7. Not verified

- A real iPhone or Android device. Everything about installed web apps that has no primary source (separate storage,
  the 16 px zoom, out-of-scope links, status-bar values) is marked "observed" in `mobile-web-app/reference/sources.md`.
- A live probe of the phone app or of any real website: only the three fixture pages were measured, in one browser tool.
- `capture.mjs`: syntax-checked with `node --check`, never run (Playwright is not installed); the checker's behaviour on real
  Playwright output is therefore untested, although the probe was run in a real browser.
- Iframes and closed shadow roots (not inspected by the probe) and a probe forged on purpose with convincing screenshots.
- The twelve catalogue rows above; the shadcn MCP install command in `NEEDS-OWNER.md`.
- The owner's newer private shape (`trails.json`, `relay.py`): the script reports `needs-manual` and never edits it; no copy of
  it was available.
- `project.py shipyard` on a machine that has `shipyard/`: its knowledge base must be rebuilt there.
- The `threejs-build` budget figures are starting numbers, not measurements; `reference/sources.md` lists which API
  statements could not be read (the three.js colour and cleanup manual pages returned 404).
