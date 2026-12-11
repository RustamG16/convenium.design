# Gate M: phone evidence

Gate M is a machine gate, not a user decision. It applies to every ship (full, abridged, mobile retrofit,
mobile fleet) and runs after the author's QA pass, before the independent finish review, and again right before
Gate C. A run is not finished while it fails.

**Gate M is hygiene, never evidence of quality.** Neither are contrast ratios, unit tests or link checks. All of them
passed on the VisaPanda page the owner rated 0 out of 10 (`library/knowledge/00-rules/incident-2026-12-11-visapanda.md`).
Quality is judged at Gate E (`library/gates/direction/README.md`) and Gate G (`library/gates/impact/README.md`).

## The rule

The 390 px first viewport is composed before any desktop layout. The gate does not pass without fresh
first-viewport screenshots at 320, 375, 390 and 430 px and a probe file (JSON) that records, for every route and
width: no horizontal overflow, tap targets of at least 44 px, form controls of at least 16 px font, safe-area
handling, a primary action within thumb reach, and the navigation pattern used. The reviewer opens the phone
screenshots before the desktop ones.

## Evidence in a project

| File | What it is |
|---|---|
| `.olympus/07-mobile-probe.json` | the probe file (schema `convenium.mobile-probe/1`, below) |
| `.olympus/07-mobile/<slug>--<width>.png` | first-viewport screenshots, one per route and width; `/` is `home`, `/about/team` is `about-team` |
| `.olympus/07-desktop/<slug>--<width>.png` | desktop shots; Gate M does not require them, the folder name is what lets the reviewer open phone first |
| `.olympus/06-build-plan.md` | must contain `## First viewport at 390 px` before `## Page sequence`, with the lines `Navigation pattern:` and `Primary action:`; the checker fails when the file is missing |

Viewports (width x height): 320x568, 375x667, 390x844, 430x932. Take screenshots at device pixel ratio 1, 2 or 3;
the PNG must be exactly width x ratio pixels wide and viewport height x ratio tall.

## What passes

| Probe field | Pass rule |
|---|---|
| `composed_first` | `390` |
| routes and viewports | every route has exactly one entry for each of 320, 375, 390 and 430; a route or a width listed twice is malformed evidence |
| `inner_width`, `zoomed_out` | `inner_width` equals the width (a failed resize is caught here) and `zoomed_out` is not `true`: a phone browser widens the layout viewport past the screen when the content is wider than the screen, so `innerWidth` jumps to the content width; the probe measures against `screen.width` and reports that as `zoomed_out` |
| `scroll_y` | `0` when present: the probe runs at the top of the page |
| `horizontal_overflow`, `scroll_width` | `false`, and `scroll_width` not above the width. `overflow-x: hidden` on `html` or `body` while elements stick out past the screen fails: it hides the overflow instead of fixing it |
| `tap_targets` | no target under 44 px on either axis; a link inside running text (words around it) has no 44 px minimum, but its line must be 24 px or more (a 16 px body at line height 1.5); `total` and `min_px` must agree with the lists; at least one target |
| `form_controls` | every input, select and textarea has a computed font of 16 px or more; `min_font_px` must agree with the list |
| `safe_area` | `viewport-fit=cover` and `env(safe-area-inset-bottom)` in the page CSS (a text test; the reviewer looks at the shot); fewer than all four sides is a warning |
| `primary_action` | the element marked `data-primary-action` is found, fully inside the first viewport, and either its vertical centre is at or below 40% of the viewport height or it is fixed or sticky with its bottom edge within 120 px of the bottom; the checker recomputes this from the recorded `top`, `bottom`, `fixed` and the screen height, and nothing may cover its centre point (`covered_by` empty: a cookie banner over it fails) |
| `navigation_pattern` (per route) | `bottom-tab-bar`, `hamburger-drawer`, `top-bar-links`, `segmented-tabs`, `none-single-screen`, or `other:<name>`; the build sets it as `data-nav-pattern` on `<html>` and it equals the build plan's `Navigation pattern:` line |
| `screenshot` | a whole, valid PNG under the evidence folder that is not blank, is width x `dpr` wide and about viewport height x `dpr` tall (a full-page capture fails), differs from every other entry's file, and is not older than the newest source file |
| `captured_at`, `build_id` | ISO 8601, not in the future, not older than the newest source file. In a git checkout (a linked worktree too) `build_id` is `git:<7 to 40 hex digits>` and a prefix of the current HEAD, so capture after the last commit |
| `media_queries` | warning when there are more `max-width` than `min-width` rules (desktop-first CSS) |
| `blind_spots` | warning when the page has iframes: they are not inspected, look at them by eye |

Tap targets: 44 px on both axes in CSS pixels, for every link, button, input, select, textarea, summary and element
with a button, link or tab role, in the page and in open shadow roots; visually hidden helpers such as a skip link
that only appears on focus are ignored. This is stricter than the 24 px count in
`mobile-app-shell/reference/shell/measure.mjs`, which is not changed.

## Probe file

```json
{
  "schema": "convenium.mobile-probe/1",
  "project": "<folder name>",
  "base_url": "http://localhost:4173",
  "build_id": "git:33e1635",
  "tool": "playwright",
  "composed_first": 390,
  "captured_at": "2026-12-02T02:40:00Z",
  "routes": [
    {
      "route": "/", "slug": "home", "navigation_pattern": "bottom-tab-bar",
      "viewports": [
        { "width": 390, "height": 844, "dpr": 2, "url": "http://localhost:4173/",
          "captured_at": "2026-12-02T02:40:05Z", "screenshot": "07-mobile/home--390.png",
          "inner_width": 390, "screen_width": 390, "zoomed_out": false,
          "scroll_width": 390, "scroll_y": 0, "horizontal_overflow": false,
          "overflow_culprits": [],
          "tap_targets": { "total": 4, "min_px": 44, "under_44": [], "inline_exempt": 0, "inline_under_24": [] },
          "form_controls": { "total": 1, "min_font_px": 16, "under_16": [] },
          "safe_area": { "viewport_fit_cover": true, "env_sides": ["top", "right", "bottom", "left"], "unreadable_sheets": 0 },
          "primary_action": { "found": true, "selector": "a", "top": 796, "bottom": 844, "fixed": true,
                              "in_first_viewport": true, "in_thumb_zone": true, "covered_by": null },
          "media_queries": { "min_width": 1, "max_width": 0 },
          "blind_spots": { "iframes": 0 } }
      ]
    }
  ]
}
```

`fixtures/after/expected-probe.json` is a complete file with all four widths. A route may carry
`"primary_action_waiver": "<reason of 12 or more characters>"` (below). Write the file as UTF-8; a byte-order mark
(what Windows PowerShell 5.1 `Out-File` adds) is accepted, `NaN` and `Infinity` are not.

The numbers in the three fixture files were measured on `fixtures/before/index.html`, `fixtures/after/index.html`
and `fixtures/tricky/index.html` by running `probe.js` in the Claude Code browser pane (Chrome mobile emulation) at the
four sizes on 2 Dec 2026. The screenshots of that run were not stored, so the files are used with `--rules-only` and by
`--selftest`, which writes synthetic PNGs for the project-mode cases. On the overflowing page `inner_width` is the content
width (600, 601 at 430 px) in that tool; another tool may report a different number, the rule that fails is the same.
The probe tolerates 1 px when it tests whether the primary action is inside the first viewport, because layout positions
are fractional (667.33 on a 667 px screen was measured).

## Capturing the evidence

1. **Playwright runner.** In the website project, with Playwright installed (`docs/upgrade/NEEDS-OWNER.md`):
   `node <Convenium.Design>/library/gates/mobile/capture.mjs --base http://localhost:4173 --routes / /menu --out .olympus`.
   It writes the screenshots and the probe file. Nothing in this repository installs or runs it.
2. **A browser tool with device emulation** (for example chrome-devtools MCP, or the Claude Code browser pane): for
   each route and width set the emulated viewport and pixel ratio, load the page, scroll to the top, save a PNG file,
   evaluate `probe.js` in the page, and write the result into the probe file following the schema (route-level
   `navigation_pattern`; per viewport `url`, `captured_at`, `screenshot`, `dpr`, and the nominal `width` and `height`).
3. **Any tool that can evaluate JavaScript.** `probe.js` is one expression and works wherever the page runs. The
   screenshot must exist as a file at width x ratio pixels; a screenshot that was only shown to the model is not
   evidence. A desktop browser window cannot normally be 320 px wide: emulate the viewport.

## Running the checker

```
python library/gates/mobile/mobile_gate.py <project> [--evidence DIR] [--routes R ...] [--src DIR ...] [--build-plan PATH]
python library/gates/mobile/mobile_gate.py --probe <probe.json> --rules-only
python library/gates/mobile/mobile_gate.py --shots <folder>
python library/gates/mobile/mobile_gate.py --selftest
python library/tools/verify.py --mobile <project>        # the same checker, once the wiring is applied
```

`--evidence` points at the evidence folder when it is not `<project>/.olympus`. `--src` names the folder or folders that
hold the page source for the freshness rule; it must exist (else exit 2) and must contain a source file (else exit 3),
so it cannot be used to switch freshness off. `--routes` takes several values, so give it after the project folder.
`--rules-only` checks the rules of one probe file and prints `RULES ONLY ... not a Gate M pass`: it looks at no
screenshot, no freshness and no build plan, and `verify.py --mobile` refuses it. `--shots` only lists the PNG files in a
folder and which gate widths they could be (exit 0, or 2 for a folder that does not exist); use it to look at
screenshots that have no probe file yet.

| Exit | Meaning |
|---|---|
| 0 | pass |
| 1 | a rule failed (one `FAIL` line each) |
| 2 | usage error, including a `--src` folder that does not exist |
| 3 | evidence missing or malformed: no probe file or build plan, wrong schema, a missing or duplicated entry, a missing, corrupt, blank or duplicate screenshot, numbers that are not numbers |
| 4 | evidence stale: older than the sources, or a `build_id` that is not the current commit |

With several kinds of problem the first of 3, 4, 1 wins. The checker never prints a traceback for bad evidence: an
unexpected input ends as exit 3 with a message. `--selftest` runs the three fixtures and a temporary project with about
fifty cases and exits 0 only when every case gives the expected code.

## Freshness

The probe file, every screenshot and every `captured_at` must not be older than the newest source file of the
project (html, css, scss, js, jsx, mjs, ts, tsx, vue, svelte, astro, php, njk, liquid, md, mdx, json, yaml, hbs, svg and
similar; lock files are ignored; `node_modules`, `dist`, `.olympus` and other output folders are skipped at any depth,
`build` and `out` only directly under the scanned folder because `src/build` is source; the evidence folder itself is
never scanned; 120 seconds of tolerance on `captured_at`). A `captured_at` in the future is malformed. Limit: file times
mean nothing after a fresh clone or a copy, so capture the evidence in the working tree it describes. If the project
is a git checkout, `build_id` must name the current commit.

## Primary action waiver

A legal page or an article may have no primary action. The route then carries `primary_action_waiver` with a reason
(text, 12 or more characters), and the build plan's `Primary action:` line starts with `none`. The checker prints
`WAIVED` so the reviewer and the client see it. A waiver while the build plan names a primary action fails.

## What Gate M cannot prove

It checks numbers in an emulated phone and that those numbers agree with each other and with the screenshot files. It
cannot re-run a probe, so a deliberately forged probe with convincing screenshots can still pass; the reviewer looks at
the shots, phone first. It does not inspect iframes or closed shadow roots, and the safe-area test is a text search of
the CSS. It does not show that the page was tried on a phone: the status-bar and home-indicator overlap, the on-screen
keyboard, real touch and scroll feel, installed-app storage and the GPU budget of a real device need hardware. List
every such check that was not run under "not verified" in `07-qa.md`.

## Files

`mobile_gate.py` the checker; `probe.js` the in-page probe; `capture.mjs` the optional Playwright runner;
`fixtures/before` a failing page, `fixtures/after` its fix, `fixtures/tricky` a page with the DOM shapes the probe must
get right (visually hidden skip link, running-text links at two line heights, a scrolling rail, a button in an open
shadow root, an iframe, a cookie banner over the primary action), each with its probe file; `fixtures/plans` three run
plans for the `verify.py --plan` rule (expected exit 0, 1, 1).
