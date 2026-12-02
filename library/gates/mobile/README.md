# Gate M: phone evidence

Gate M is a machine gate, not a user decision. It applies to every ship (full, abridged, mobile retrofit,
mobile fleet) and runs after the author's QA pass, before the independent finish review, and again right before
Gate C. A run is not finished while it fails.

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
| `.olympus/06-build-plan.md` | must contain `## First viewport at 390 px` before `## Page sequence`, with the lines `Navigation pattern:` and `Primary action:` |

Viewports (width x height): 320x568, 375x667, 390x844, 430x932. Take screenshots at device pixel ratio 1, 2 or 3;
the PNG must be exactly width x ratio pixels wide.

## What passes

| Probe field | Pass rule |
|---|---|
| `composed_first` | `390` |
| `inner_width`, `zoomed_out` | `inner_width` equals the width (a failed resize is caught here) and `zoomed_out` is not `true`: a phone browser widens the layout viewport past the screen when the content is wider than the screen, so `innerWidth` jumps to the content width; the probe measures against `screen.width` and reports that as `zoomed_out` |
| `scroll_y` | `0` when present: the probe runs at the top of the page |
| `horizontal_overflow`, `scroll_width` | `false`, and `scroll_width` not above the width; `overflow-x: hidden` on `html` or `body` is a warning, fix the overflow instead |
| `tap_targets` | no target under 44 px on either axis; inline links in running text have no 44 px minimum but fail under 24 px high; at least one target |
| `form_controls` | every input, select and textarea has a computed font of 16 px or more |
| `safe_area` | `viewport-fit=cover` and `env(safe-area-inset-bottom)` in the page CSS; fewer than all four sides is a warning |
| `primary_action` | the element marked `data-primary-action` is found, fully inside the first viewport, and either its vertical centre is at or below 40% of the viewport height or it is fixed or sticky with its bottom edge within 120 px of the bottom |
| `navigation_pattern` (per route) | `bottom-tab-bar`, `hamburger-drawer`, `top-bar-links`, `segmented-tabs`, `none-single-screen`, or `other:<name>`; the build sets it as `data-nav-pattern` on `<html>` and it equals the build plan's `Navigation pattern:` line |
| `screenshot` | the file exists under `.olympus/`, is a PNG of width x `dpr` pixels, and is not older than the newest source file |
| `media_queries` | warning when there are more `max-width` than `min-width` rules (desktop-first CSS) |

Tap targets: 44 px on both axes in CSS pixels, for every link, button, input, select, textarea, summary and element
with a button, link or tab role. The one exemption is an inline text link inside running text. This is stricter
than the 24 px count in `mobile-app-shell/reference/shell/measure.mjs`, which is not changed.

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
                              "in_first_viewport": true, "in_thumb_zone": true },
          "media_queries": { "min_width": 1, "max_width": 0 } }
      ]
    }
  ]
}
```

`fixtures/after/expected-probe.json` is a complete file with all four widths. A route may carry
`"primary_action_waiver": "<reason of 12 or more characters>"` (below).

The numbers in both fixture files were measured on `fixtures/before/index.html` and `fixtures/after/index.html` by
running `probe.js` in the Claude Code browser pane (Chrome mobile emulation) at the four sizes on 2 Dec 2026. The
screenshots of that run were not stored, so the files are used with `--rules-only` and by `--selftest`, which writes
synthetic PNGs for the project-mode cases. On the overflowing page `inner_width` is the content width (600, 601 at
430 px) in that tool; another tool may report a different number, the rule that fails is the same. The probe
tolerates 1 px when it tests whether the primary action is inside the first viewport, because layout positions
are fractional (667.33 on a 667 px screen was measured).

## Capturing the evidence

1. **Playwright runner.** In the website project, with Playwright installed (`docs/upgrade/NEEDS-OWNER.md`):
   `node <Convenium.Design>/library/gates/mobile/capture.mjs --base http://localhost:4173 --routes / /menu --out .olympus`.
   It writes the screenshots and the probe file. Nothing in this repository installs or runs it.
2. **A browser tool with device emulation** (for example chrome-devtools MCP, or the Claude Code browser pane): for
   each route and width set the emulated viewport and pixel ratio, load the page, scroll to the top, save a PNG file,
   evaluate `probe.js` in the page, and write the result into the probe file following the schema (route-level
   `navigation_pattern`; per viewport `url`, `captured_at`, `screenshot`, `dpr`).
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

`--evidence` points at the evidence folder when it is not `<project>/.olympus`. `--routes` takes several values, so
give it after the project folder. `--shots` only lists the PNG files in a folder and which gate widths they could be
(always exit 0); use it to look at screenshots that have no probe file yet.

| Exit | Meaning |
|---|---|
| 0 | pass |
| 1 | a rule failed (one `FAIL` line each) |
| 2 | usage error |
| 3 | evidence missing or malformed: no probe file, wrong schema, a missing viewport entry or screenshot |
| 4 | evidence stale: older than the sources |

With several kinds of problem the first of 3, 4, 1 wins. `--selftest` runs both fixtures and a temporary project
and exits 0 only when every case gives the expected code.

## Freshness

The probe file, every screenshot and every `captured_at` must not be older than the newest source file of the
project (extensions: html, css, scss, js, jsx, mjs, ts, tsx, vue, svelte, astro, php, njk, liquid and similar;
`node_modules`, `dist`, `build`, `.olympus` and other output folders are skipped; 120 seconds of tolerance on
`captured_at`). When the project has a `.git` folder and `build_id` is `git:<hash>`, the hash must be a prefix of
HEAD. Limit: file times mean nothing after a fresh clone or a copy, so capture the evidence in the working tree it
describes. `--src` narrows the scan to the folders that hold the source.

## Primary action waiver

A legal page or an article may have no primary action. The route then carries `primary_action_waiver` with a reason,
and the build plan's `Primary action:` line starts with `none`. The checker prints `WAIVED` so the reviewer and the
client see it. A waiver while the build plan names a primary action fails.

## What Gate M cannot prove

It checks numbers in an emulated phone. It does not show that the page was tried on a phone: the status-bar and
home-indicator overlap, the on-screen keyboard, real touch and scroll feel, installed-app storage and the GPU
budget of a real device need hardware. List every such check that was not run under "not verified" in `07-qa.md`.

## Files

`mobile_gate.py` the checker; `probe.js` the in-page probe; `capture.mjs` the optional Playwright runner;
`fixtures/before` and `fixtures/after` a failing page, its fix and the probe file of each; `fixtures/plans` three
run plans for the `verify.py --plan` rule (expected exit 0, 1, 1).
