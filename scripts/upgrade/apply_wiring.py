#!/usr/bin/env python3
"""apply_wiring.py: insert the mobile-gate, asset-step and catalogue wiring into existing files. stdlib only, Python 3.12.

    python scripts/upgrade/apply_wiring.py --check  [--report FILE]        # dry run, writes nothing
    python scripts/upgrade/apply_wiring.py --apply  [--report FILE]        # insert what is missing
    python scripts/upgrade/apply_wiring.py --self-test                     # runs on a temp copy, never touches the repo
    python scripts/upgrade/apply_wiring.py --list                          # the operations, their files and tiers

    --root DIR      repository root (default: two levels above this script)
    --tier N        1 enforcement only, 2 plus doctrine and templates, 3 everything (default 3)
    --only ID       run only this operation (repeatable; a trailing * matches a prefix)
    --skip ID       leave this operation out (repeatable); H2 is the switch that softens the plan rule

Every operation inserts whole lines at a literal or regex anchor and has a presence test, so running it again changes
nothing. It never re-serialises a JSON file, keeps each file's line endings and byte-order mark, and when an anchor is
missing or ambiguous it skips that operation, says so, and exits non-zero. It never guesses a position.
Exit codes: 0 everything wired (or skipped on purpose), 1 something is missing or was skipped, 2 usage.
After --apply run:  python library/tools/project.py all  then  python library/tools/verify.py
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DEFAULT = os.path.dirname(os.path.dirname(HERE))
OK_STATES = {"present", "applied", "not-applicable", "skipped", "skipped-optional"}
SHIPS = ("ss-full-run", "ss-abridged", "ss-mobile-retrofit", "ss-mobile-fleet")
MOBILE_SKILL = "library/skills/02-web-build/mobile-web-app/SKILL.md"
THREEJS_SKILL = "library/skills/03-motion-3d/threejs-build/SKILL.md"
NOTICE = "library/skills/02-web-build/mobile-web-app/reference/impeccable-4.9.2/NOTICE.md"


def lit(line):
    """A whole-line literal anchor, including its newline."""
    return r"^" + re.escape(line) + r"\n"


# ------------------------------------------------------------------ texts to insert
GATE_M_ROW = (
    '        {\n'
    '          "gate": "M",\n'
    '          "label": "Gate M \u2014 phone evidence: 320/375/390/430 px shots + probe, mobile_gate.py exits 0"\n'
    '        },\n'
)
GATE_S_ROW = (
    '        {\n'
    '          "gate": "S",\n'
    '          "label": "Gate S \u2014 asset spend approved (service, quantity, cost cap)"\n'
    '        },\n'
)
ASSET_PRODUCTION = (
    '        {\n'
    '          "id": "asset-production",\n'
    '          "label": "Produce media from the approved manifest",\n'
    '          "phase": "prepare",\n'
    '          "artifacts": [\n'
    '            "05-asset-manifest.md"\n'
    '          ],\n'
    '          "crew": [\n'
    '            "producer"\n'
    '          ]\n'
    '        },\n'
)
ASSETS_STAGE = (
    '        {\n'
    '          "id": "assets",\n'
    '          "label": "Asset manifest",\n'
    '          "phase": "prepare",\n'
    '          "artifacts": [\n'
    '            "05-asset-manifest.md"\n'
    '          ],\n'
    '          "crew": [\n'
    '            "producer"\n'
    '          ]\n'
    '        },\n'
)
REG_MOBILE_WEB_APP = (
    '  {\n'
    '    "id": "mobile-web-app",\n'
    '    "name": "Mobile Web App",\n'
    '    "phase": "build",\n'
    '    "group": "Web Build",\n'
    '    "defaultOn": false,\n'
    '    "description": "Compose a page phone-first at 390 px and build it as a home-screen web app. Covers the 390 px first viewport, a primary action in thumb reach, one navigation pattern, manifest and Apple meta tags, separate storage and sign-in, safe areas, dvh units, 16 px inputs, touch-only interaction, standalone navigation, service worker scope and updates, and what only a real device can prove. To repair a site that is already built use mobile-app-shell.",\n'
    '    "runtimePrompt": "Compose the phone layout first at 390x844 and widen from there. Mark the primary action with data-primary-action, set data-nav-pattern on html, keep every tap target at 44 px or more and every input at 16 px, handle safe areas on four sides, and list every check that was not run on a real device. Gate M must exit 0 before the finish review.",\n'
    '    "category": "02-web-build",\n'
    '    "hosts": [\n'
    '      "claude",\n'
    '      "codex",\n'
    '      "studio"\n'
    '    ],\n'
    '    "status": "active",\n'
    '    "enabled": true\n'
    '  },\n'
)
REG_THREEJS_BUILD = (
    '  {\n'
    '    "id": "threejs-build",\n'
    '    "name": "Three.js Build",\n'
    '    "phase": "build",\n'
    '    "group": "Production",\n'
    '    "defaultOn": false,\n'
    '    "description": "Implement an approved Three.js scene with phone GPU budgets and fallbacks. Covers the GLB pipeline with meshopt or Draco and KTX2, renderer and lighting, raycast hover, DOM-projected controls, pixel-ratio tiers, render-loop pauses, full disposal, and reduced-motion, no-WebGL and context-loss fallbacks. Runs only after webgl-experience returned a go verdict.",\n'
    '    "runtimePrompt": "Build only the WebGL contract in 06-build-plan.md. Cap the pixel ratio by tier, keep every action as a DOM control, ship the poster fallback first, pause off screen, and dispose everything on unmount.",\n'
    '    "category": "03-motion-3d",\n'
    '    "hosts": [\n'
    '      "claude",\n'
    '      "codex",\n'
    '      "studio"\n'
    '    ],\n'
    '    "status": "active",\n'
    '    "enabled": true\n'
    '  },\n'
)
H1_TEXT = (
    '    if argv[:1] == ["--mobile"]:\n'
    '        gate = os.path.join(LIB, "gates", "mobile", "mobile_gate.py")\n'
    '        if len(argv) < 2 or not os.path.isfile(gate):\n'
    '            print("usage: verify.py --mobile <project>   (checker: " + gate + ")")\n'
    '            return 2\n'
    '        if "--rules-only" in argv:\n'
    '            print("verify.py --mobile checks a project; --rules-only is for fixtures, run mobile_gate.py directly")\n'
    '            return 2\n'
    '        return subprocess.call([sys.executable, gate] + argv[1:])\n'
)
H1B_TEXT = '    python library/tools/verify.py --mobile <path>    # Gate M: phone evidence of a website project\n'
H2_TEXT = r'''    # Gate M (phone evidence): inserted by scripts/upgrade/apply_wiring.py; rule in library/gates/mobile/README.md
    _ph = [p for p in (plan.get("phases") or []) if isinstance(p, dict)]
    _outs = lambda p: [str(o) for o in p.get("outputs")] if isinstance(p.get("outputs"), list) else []
    _probe = [i for i, p in enumerate(_ph) if any(o.endswith("07-mobile-probe.json") for o in _outs(p))]
    _builds = any(p.get("agent") == "design-engineer" for p in _ph)
    _code = any(re.search(r"(^|/)src/|\.(html|css|jsx?|tsx?|vue|svelte|astro)$", o) for p in _ph for o in _outs(p))
    _flag = plan.get("mobile_gate")
    if _flag not in (None, "not-applicable: concept-only"):
        bad.append(f"{path}: mobile_gate is {_flag!r}; the only accepted value is 'not-applicable: concept-only'")
    if _ph and not _probe and not (_flag == "not-applicable: concept-only" and not _builds and not _code):
        bad.append(f"{path}: no phase outputs .olympus/07-mobile-probe.json (Gate M applies to every trail; "
                   "a plan with no build may set mobile_gate to 'not-applicable: concept-only')")
    if _probe and "mobile_gate" not in str(_ph[_probe[0]].get("stop") or "").lower():
        bad.append(f"plan {_ph[_probe[0]].get('id', '?')}: the stop of the Gate M phase must say mobile_gate.py exits 0")
    _critics = [i for i, p in enumerate(_ph) if _probe and i > _probe[0] and p.get("agent") == "independent-critic"]
    if _probe and _builds and not _critics:
        bad.append(f"{path}: no independent-critic phase after the Gate M phase (the finish review reads the phone evidence)")
    for _i in _critics:
        _in = _ph[_i].get("inputs")
        if "07-mobile-probe.json" not in (str(_in[0]) if isinstance(_in, list) and _in else ""):
            bad.append(f"plan {_ph[_i].get('id', '?')}: the reviewer opens phone evidence first; its inputs must be a list "
                       "whose first entry is .olympus/07-mobile-probe.json")
'''
H2G_TEXT = (
    '    if not isinstance(plan, dict) or not isinstance(plan.get("phases", []), list):\n'
    '        bad.append(f"{path}: the json block must be an object whose phases is a list"); return path\n'
)
H2H_TEXT = (
    '        if not isinstance(ph, dict):\n'
    '            bad.append(f"{path}: a phase is not an object"); continue\n'
)
H3_TEXT = '    "library/gates/mobile/mobile_gate.py", "library/gates/mobile/probe.js",\n'
H6_TEXT = (
    '- Compose the 390 px first viewport before any desktop layout. Gate M (`python library/gates/mobile/mobile_gate.py <project>`, '
    'exit 0) is required on every trail, abridged and fleet included, before the finish review and again before Gate C.\n'
)
H5_TEXT = (
    '**Between the passes, Gate M.** Take first-viewport screenshots at 320, 375, 390 and 430 px into `.olympus/07-mobile/`, '
    'run `library/gates/mobile/probe.js` in the page at each width, write `.olympus/07-mobile-probe.json`, then run '
    '`python <Convenium.Design>/library/gates/mobile/mobile_gate.py <project>`. It must exit 0 before the finish review starts '
    'and again before Gate C, on every trail. The reviewer opens the phone screenshots before the desktop ones.\n\n'
)
W13A_TEXT = '  \u2192 Gate M (phone evidence at 320, 375, 390, 430 px; mobile_gate.py exits 0)\n'
W13B_TEXT = '  \u2192 Gate S (asset spend, only for paid or metered generation) \u2192 asset production\n'
W13C_TEXT = (
    '| Catalogues (assets, UI, 3D) \u00b7 gates \u00b7 knowledge inbox | `library/catalog/` \u00b7 `library/gates/` '
    '\u00b7 `knowledge/inbox/README.md` |\n'
)
H7_TEXT = (
    '\nPhone first. Before any desktop screenshot, open `.olympus/07-mobile/` in this order: 390, 320, 375, 430; then '
    '`.olympus/07-mobile-probe.json`. Open `.olympus/07-desktop/` last. If Gate M has not exited 0 for the current build, '
    'return FAIL without scoring.\n'
)
W06C_TEXT = (
    '\nPhone first: build the first viewport at 390 px from the build plan section `First viewport at 390 px` before any wider '
    'layout, set `data-nav-pattern` on `<html>`, mark the primary action with `data-primary-action`, and hand back only after '
    'Gate M (`library/gates/mobile/mobile_gate.py`) exits 0 on the evidence in `.olympus/07-mobile/`.\n'
)
W07_TEXT = (
    "\nBefore generating anything, look for a fitting source in `library/catalog/assets.md` (photos, illustration, icons, fonts) "
    "and `library/catalog/3d.md` (models, HDRIs, materials). Copy the entry's URL and licence into the manifest's "
    "Rights/provenance column after opening the source's own licence page. Paid or metered generation needs Gate S approved "
    "first: `library/gates/assets/README.md`.\n"
)
H9_TEXT = (
    '## First viewport at 390 px\n\n'
    'Compose this before any desktop layout; every section below derives from it. State it as numbers at 390 x 844:\n'
    'what is visible without scrolling, the headline size in px, the body size in px (16 or more), the side margin in\n'
    'px, the smallest tap target (44 px floor), the input font size (16 px floor), and how safe areas are handled\n'
    '(`viewport-fit=cover` plus `env(safe-area-inset-*)`). Then two lines that Gate M reads back from the built page:\n\n'
    'Navigation pattern: one of bottom-tab-bar, hamburger-drawer, top-bar-links, segmented-tabs, none-single-screen\n'
    'Primary action: its label and where it sits (lower 60% of the screen or a fixed bottom bar), or `none` with the reason\n\n'
    'The build sets the first as `data-nav-pattern` on `<html>` and marks the second with `data-primary-action`.\n'
    'Close with what changes at 320 px and at 430 px.\n\n'
)
H10_TEXT = (
    '- Order read: phone screenshots first (390, 320, 375, 430 from `.olympus/07-mobile/`), then '
    '`.olympus/07-mobile-probe.json`, desktop last. Gate M exit code:\n'
)
H11_TEXT = (
    '- Phone evidence (captured first): `.olympus/07-mobile/<slug>--{320,375,390,430}.png`, '
    '`.olympus/07-mobile-probe.json`, Gate M exit code:\n'
)
W11_TEXT = '  "gate_m": "pending",\n  "gate_s": "not-required",\n'
H13_TEXT = (
    '- Every trail has a phase whose outputs include `.olympus/07-mobile-probe.json` and whose stop is "mobile_gate.py exits 0" '
    '(Gate M); the reviewer phase after it lists `.olympus/07-mobile-probe.json` first in `inputs`. `verify.py --plan` fails '
    'without both. A concept-only plan with no build phase sets `"mobile_gate": "not-applicable: concept-only"` at the top '
    'level instead.\n'
)
H14_TEXT = (
    '> **Gate M** (before the finish review and again before Gate C): the run plan has a phase that outputs '
    '`.olympus/07-mobile-probe.json`; first-viewport screenshots at 320, 375, 390 and 430 px go to `.olympus/07-mobile/`, the '
    'probe (`<CD>/library/gates/mobile/probe.js`) to `.olympus/07-mobile-probe.json`, and '
    '`python <CD>/library/gates/mobile/mobile_gate.py <SITE>` exits 0.\n'
)
H15_TEXT = (
    '> 5. **Gate M**: the run plan has a phase that outputs `.olympus/07-mobile-probe.json`; screenshots at 320, 375, 390 and '
    '430 px in `.olympus/07-mobile/`, `.olympus/07-mobile-probe.json`, and `library/gates/mobile/mobile_gate.py` exiting 0, '
    'before the finish review and again before Gate C.\n'
)
H16_TEXT = (
    "> **Gate M, per site.** Each site's run folder gets `07-mobile/` screenshots at 320, 375, 390 and 430 px and "
    "`07-mobile-probe.json`; `library/gates/mobile/mobile_gate.py <site path>` exits 0 for every site before Phase 3 starts.\n"
    ">\n"
)
H8_TEXT = (
    'Phone first: capture and judge 390 px, then 320, 375 and 430 px, before any desktop width. Save first-viewport '
    'screenshots as `.olympus/07-mobile/<slug>--<width>.png`, run `library/gates/mobile/probe.js` in the page at each width '
    'and write `.olympus/07-mobile-probe.json`. Gate M (`library/gates/mobile/mobile_gate.py`) must exit 0 before `07-qa.md` '
    'claims a pass.\n\n'
)
BP1_TEXT = '  Standalone behaviour after install (storage, navigation, service worker) is `mobile-web-app`.\n'
BP2_TEXT = '\nOn a go verdict the build phase loads `threejs-build`, which implements this contract and does not reopen the verdict.\n'
W09_TEXT = (
    '| Find a stock photo, illustration, icon set or font | [`library/catalog/assets.md`](../catalog/assets.md) |\n'
    '| Find a UI component library or registry | [`library/catalog/ui.md`](../catalog/ui.md) |\n'
    '| Find a 3D model, HDRI, material or loader | [`library/catalog/3d.md`](../catalog/3d.md) |\n'
    '| See what the video intake tool has filed, before promotion | [`knowledge/inbox/README.md`](../../knowledge/inbox/README.md) |\n'
)
W10_TEXT = (
    '\n# Knowledge inbox: cards filed by the video intake tool stay on this machine.\n'
    "# Only the README is tracked. A card becomes library text only by the owner's decision.\n"
    'knowledge/inbox/*\n'
    '!knowledge/inbox/README.md\n'
)
WV_TEXT = (
    '| Impeccable mobile references 4.9.2 (5 text files: ios, android, adapt, adapt.native, audit.native) | '
    'https://github.com/pbakaus/impeccable (tag `cli-v4.9.2`) \u2014 Apache-2.0, vendored 2026-12-02 into '
    '`library/skills/02-web-build/mobile-web-app/reference/impeccable-4.9.2/` from the built copies under '
    '`.agents/skills/impeccable/reference/`; licence in `third-party/IMPECCABLE-LICENSE.txt`; notice beside the files; the '
    'older full copy in `01-design-direction/impeccable/` is unchanged | `bba37e8ff05a099ae8f72db929453b31c82bef20` |\n'
)

REG = "library/registry/skills.registry.json"
WF = "library/registry/workflows.json"
VERIFY = "library/tools/verify.py"
SHIP_GATE_C = r'^        \{\n          "gate": "C",\n'
SHIP_BUILD = r'^        \{\n          "id": "build",\n'


def op(id, file, kind, tier, **kw):
    d = {"id": id, "file": file, "kind": kind, "tier": tier}
    d.update(kw)
    return d


OPS = [
    # ---- tier 1: enforcement, registry, ships, ignore rule
    op("W-01", REG, "insert", 1, anchor=r"\A\[\n", position="after", insert=REG_MOBILE_WEB_APP,
       present_if=r'"id": "mobile-web-app"', requires_path=[MOBILE_SKILL], json="registry"),
    op("W-02", REG, "insert", 1, anchor=r"\A\[\n", position="after", insert=REG_THREEJS_BUILD,
       present_if=r'"id": "threejs-build"', requires_path=[THREEJS_SKILL], json="registry"),
    op("W-03", WF, "per-ship", 1, ships=list(SHIPS), anchor=SHIP_GATE_C, position="before", insert=GATE_M_ROW,
       present_if=r'"gate": "M"', json="workflows"),
    op("W-04", WF, "insert", 1, scope={"ship": "ss-full-run"}, anchor=SHIP_BUILD, position="before",
       insert=GATE_S_ROW + ASSET_PRODUCTION, present_if=r'"id": "asset-production"', json="workflows"),
    op("W-05", WF, "insert", 1, scope={"ship": "ss-abridged"}, anchor=SHIP_BUILD, position="before",
       insert=ASSETS_STAGE + GATE_S_ROW + ASSET_PRODUCTION, present_if=r'"id": "asset-production"', json="workflows"),
    op("H1", VERIFY, "insert", 1, anchor=lit('    if argv[:1] == ["--project"]:'), position="before", insert=H1_TEXT,
       present_if=r'argv\[:1\] == \["--mobile"\]', python=True),
    op("H1b", VERIFY, "insert", 1,
       anchor=lit("    python library/tools/verify.py --project <path>   # a website project's six context files"),
       position="after", insert=H1B_TEXT, present_if=r"verify\.py --mobile <path>", python=True),
    op("H2g", VERIFY, "insert", 1, anchor=lit('        bad.append(f"{path}: json block does not parse ({e})"); return path'), position="after",
       insert=H2G_TEXT, present_if=r"the json block must be an object whose phases is a list", python=True),
    op("H2h", VERIFY, "insert", 1, anchor=lit('        pid = ph.get("id", "?")'), position="before", insert=H2H_TEXT,
       present_if=r"a phase is not an object", python=True),
    op("H2", VERIFY, "insert", 1, anchor=lit('    if not plan.get("phases"):'), position="before", insert=H2_TEXT,
       present_if=r"Gate M \(phone evidence\): inserted by", python=True),
    op("H3", VERIFY, "insert", 1, anchor=lit('    "library/registry/artifacts.json",'), position="after", insert=H3_TEXT,
       present_if=r"library/gates/mobile/mobile_gate\.py", python=True,
       requires_path=["library/gates/mobile/mobile_gate.py", "library/gates/mobile/probe.js"]),
    op("W-10", ".gitignore", "append-eof", 1, insert=W10_TEXT, present_if=r"knowledge/inbox/\*"),
    # ---- tier 2: doctrine, agents, templates, kickoff prompts
    op("H6", "AGENTS.md", "insert", 2,
       anchor=lit("- Verify desktop, mobile, interaction states, reduced motion, console/runtime health, accessibility basics, and performance risks."),
       position="after", insert=H6_TEXT, present_if=r"Gate M"),
    op("H5", "START-HERE.md", "insert", 2, anchor=r"^\*\*Pass two, independent\.\*\*", position="before", insert=H5_TEXT,
       present_if=r"Between the passes, Gate M"),
    op("W-13a", "ARCHITECTURE-ESSENTIALS.md", "insert", 2, anchor=r"^.*07 QA \(author\) \+ 10 finish review.*\n",
       position="after", insert=W13A_TEXT, present_if=r"Gate M"),
    op("W-13b", "ARCHITECTURE-ESSENTIALS.md", "insert", 2, anchor=r"^.*PRODUCT\.md \+ DESIGN\.md committed as numbers.*\n",
       position="after", insert=W13B_TEXT, present_if=r"Gate S"),
    op("W-13c", "ARCHITECTURE-ESSENTIALS.md", "insert", 2, anchor=r"^\| Doctrines \| .*\n", position="after",
       insert=W13C_TEXT, present_if=r"library/catalog/"),
    op("H7", "library/agents/independent-critic.md", "append-eof", 2, insert=H7_TEXT, present_if=r"Phone first\."),
    op("W-06a", "library/agents/design-engineer.md", "list-append", 2, anchor=r"^(routes: \[[^\]\r\n]*)\]",
       token="mobile-web-app", requires_op="W-01"),
    op("W-06b", "library/agents/design-engineer.md", "list-append", 2, anchor=r"^(routes: \[[^\]\r\n]*)\]",
       token="threejs-build", requires_op="W-02"),
    op("W-06c", "library/agents/design-engineer.md", "append-eof", 2, insert=W06C_TEXT, present_if=r"data-primary-action"),
    op("W-07", "library/agents/asset-producer.md", "append-eof", 2, insert=W07_TEXT, present_if=r"library/catalog/assets\.md",
       requires_path=["library/catalog/assets.md", "library/catalog/3d.md", "library/gates/assets/README.md"]),
    op("H9", "templates/06-build-plan.md", "insert", 2, anchor=lit("## Page sequence and media map"), position="before",
       insert=H9_TEXT, present_if=r"## First viewport at 390 px"),
    op("H10", "templates/10-finish-review.md", "insert", 2, anchor=lit("- Evidence read:"), position="after",
       insert=H10_TEXT, present_if=r"Order read:"),
    op("H11", "templates/07-qa.md", "insert", 2, anchor=lit("- Evidence paths:"), position="after", insert=H11_TEXT,
       present_if=r"Phone evidence \(captured first\)"),
    op("W-11", "templates/run.json", "insert", 2, anchor=lit('  "gate_c": "pending",'), position="after", insert=W11_TEXT,
       present_if=r'"gate_m"', json="plain"),
    op("W-12", "templates/00-run-plan.md", "list-insert-before", 2, anchor=r'^(  "gates": \[[^\]\r\n]*)"C"\]',
       token='"M"', before='"C"'),
    op("H13", "templates/00-run-plan.md", "insert", 2,
       anchor=lit("- One phase, one agent, one skill body. A phase that needs two bodies is two phases."), position="after",
       insert=H13_TEXT, present_if=r"07-mobile-probe\.json"),
    op("H14", "templates/prompts/mobile-pass-single-site.md", "insert", 2,
       anchor=r"^> \*\*Gate C\*\*: show me the before/after table.*\n", position="before", insert=H14_TEXT,
       present_if=r"\*\*Gate M\*\*"),
    op("H15", "templates/prompts/mobile-app-grade-pass.md", "insert", 2,
       anchor=lit(">    budgets in step 2. The builder never writes `10-finish-review.md`."), position="after",
       insert=H15_TEXT, present_if=r"\*\*Gate M\*\*"),
    op("H16", "templates/prompts/mobile-fleet-pass.md", "insert", 2, anchor=r"^> \*\*Phase 3 .*\n", position="before",
       insert=H16_TEXT, present_if=r"Gate M, per site"),
    # ---- tier 3: pointers and the licence record
    op("H8", "library/skills/08-qa-review/visual-qa/SKILL.md", "insert", 3, anchor=r"^Cover agreed routes and at least representative wide desktop.*\n",
       position="before", insert=H8_TEXT, present_if=r"Phone first: capture and judge 390 px"),
    op("B-P1", "library/skills/02-web-build/mobile-app-shell/SKILL.md", "insert", 3, anchor=lit("  icons, `apple-touch-icon`."),
       position="after", insert=BP1_TEXT, present_if=r"is `mobile-web-app`\.", requires_op="W-01"),
    op("B-P2", "library/skills/03-motion-3d/webgl-experience/SKILL.md", "insert", 3,
       anchor=r"^Return a go/no-go verdict and the WebGL contract.*\n", position="after", insert=BP2_TEXT,
       present_if=r"loads `threejs-build`", requires_op="W-02"),
    op("W-09", "library/knowledge/README.md", "insert", 3, anchor=lit("| Pick a design doctrine | [`library/doctrines/`](../doctrines/) |"),
       position="after", insert=W09_TEXT, present_if=r"\.\./catalog/assets\.md",
       requires_path=["library/catalog/assets.md", "knowledge/inbox/README.md"]),
    op("W-V", "third-party/VERSIONS.md", "insert", 3, anchor=r"^\| `gesture-patterns` \|.*\n", position="after",
       insert=WV_TEXT, present_if=r"Impeccable mobile references 4\.9\.2", requires_path=[NOTICE], optional=True),
    # ---- the owner's newer shape: report only, never edited
    op("T-mobile-gate", "library/registry/trails.json", "report-only", 1, present_if=r'"gate": "M"',
       hint='add a phase that outputs ".olympus/07-mobile-probe.json" (stop: mobile_gate.py exits 0) before the finish-review phase of every trail'),
    op("T-asset-step", "library/registry/trails.json", "report-only", 1, present_if=r"asset-production",
       hint="add an asset-production phase (agent asset-producer, skill asset-director) after the plan and before the build phase of every design trail"),
    op("T-spend-gate", "library/registry/trails.json", "report-only", 1, present_if=r'"gate": "S"',
       hint="add a user gate S (asset spend) before the asset-production phase"),
]


# ------------------------------------------------------------------ files
class Doc:
    def __init__(self, root, rel):
        self.rel = rel
        self.path = os.path.join(root, *rel.split("/"))
        self.ok, self.state, self.reason = True, "", ""
        self.changed, self.bom, self.eol, self.text, self.added_final_newline = False, False, "\n", "", False
        if not os.path.isfile(self.path):
            self.ok, self.state, self.reason = False, "anchor-missing", "file not found"
            return
        with open(self.path, "rb") as f:
            raw = f.read()
        self.bom = raw.startswith(b"\xef\xbb\xbf")
        if self.bom:
            raw = raw[3:]
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            self.ok, self.state, self.reason = False, "unreadable", "not valid UTF-8"
            return
        crlf = s.count("\r\n")
        lf = s.count("\n") - crlf
        if crlf and lf:
            self.ok, self.state, self.reason = False, "mixed-eol", "mixed line endings; not normalised"
            return
        self.eol = "\r\n" if crlf else "\n"
        self.text = s.replace("\r\n", "\n")

    def write(self):
        data = self.text.replace("\n", self.eol).encode("utf-8")
        if self.bom:
            data = b"\xef\xbb\xbf" + data
        tmp = self.path + ".wiring-tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, self.path)


def get_span(text, scope):
    if not scope:
        return 0, len(text)
    if "ship" in scope:
        ms = re.search(r'^    \{\n      "id": "' + re.escape(scope["ship"]) + r'",$', text, re.M)
        if not ms:
            return None
        me = re.search(r'^    \{\n      "id": "', text[ms.end():], re.M)
        return ms.start(), (ms.end() + me.start() if me else len(text))
    ms = re.search(scope["start"], text, re.M)
    if not ms:
        return None
    me = re.search(scope["end"], text[ms.end():], re.M)
    return ms.start(), (ms.end() + me.start() if me else len(text))


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def validate(doc, op_):
    kind = op_.get("json")
    if kind:
        try:
            obj = json.loads(doc.text)
        except ValueError as e:
            return "invalid-json", str(e)
        if kind == "registry":
            if not isinstance(obj, list) or len({r.get("id") for r in obj if isinstance(r, dict)}) != len(obj):
                return "invalid-json", "registry must stay a list of records with unique ids"
        elif kind == "workflows":
            if not isinstance(obj, dict) or "ships" not in obj:
                return "invalid-json", "workflows.json must keep its ships list"
    if op_.get("python"):
        try:
            compile(doc.text, doc.rel, "exec")
        except SyntaxError as e:
            return "invalid-python", str(e)
    return None


def selected(op_, tier, only, skip):
    def hit(patterns):
        return any(op_["id"] == p or (p.endswith("*") and op_["id"].startswith(p[:-1])) for p in patterns)
    if op_["tier"] > tier:
        return f"tier {op_['tier']} is above --tier {tier}"
    if only and not hit(only):
        return "not in --only"
    if skip and hit(skip):
        return "named in --skip"
    return None


def one_insert(op_, doc, root, states, mode, rec):
    """The shared engine for insert, append-eof and list operations on one document."""
    kind = op_["kind"]
    text = doc.text
    span = get_span(text, op_.get("scope"))
    if span is None:
        rec.update(state="anchor-missing", reason="scope not found")
        return
    s, e = span
    scope_text = text[s:e]
    if kind in ("list-append", "list-insert-before"):
        m = re.search(op_["anchor"], text, re.M)
        if not m:
            rec.update(state="anchor-missing", reason="anchor not found: " + op_["anchor"])
            return
        group = m.group(1)
        rec["line"] = line_of(text, m.start())
        if kind == "list-append":
            members = [t.strip() for t in group.split("[", 1)[1].split(",")]
            if op_["token"] in members:
                rec["state"] = "present"
                return
        elif op_["token"] in group:
            rec["state"] = "present"
            return
    else:
        if re.search(op_["present_if"], scope_text):
            rec["state"] = "present"
            return
    for p in op_.get("requires_path", []):
        if not os.path.exists(os.path.join(root, *p.split("/"))):
            rec.update(state="prereq-missing", reason="needs " + p)
            return
    ro = op_.get("requires_op")
    if ro and states.get(ro) not in ("present", "applied", "missing"):
        rec.update(state="prereq-missing", reason=f"needs operation {ro} first")
        return
    new_text = None
    if kind == "append-eof":
        base = text if text.endswith("\n") else text + "\n"
        new_text = base + op_["insert"]
        rec["line"] = line_of(text, len(text))
        if base is not text:
            doc.added_final_newline = True
    elif kind == "list-append":
        new_text = text[:m.end(1)] + ", " + op_["token"] + text[m.end(1):]
    elif kind == "list-insert-before":
        new_text = text[:m.end(1)] + op_["token"] + ", " + text[m.end(1):]
    else:
        ms = list(re.finditer(op_["anchor"], scope_text, re.M))
        if not ms:
            rec.update(state=op_.get("missing_anchor_state", "anchor-missing"), reason="anchor not found: " + op_["anchor"])
            return
        if len(ms) > 1:
            rec.update(state="anchor-ambiguous", reason=f"{len(ms)} matches for the anchor")
            return
        idx = s + (ms[0].start() if op_["position"] == "before" else ms[0].end())
        rec["line"] = line_of(text, s + ms[0].start())
        new_text = text[:idx] + op_["insert"] + text[idx:]
    if mode == "check":
        rec["state"] = "missing"
        return
    old = doc.text
    doc.text = new_text
    bad = validate(doc, op_)
    if bad:
        doc.text = old
        rec.update(state=bad[0], reason=bad[1])
        return
    doc.changed = True
    rec["state"] = "applied"


def run(root, ops, mode, tier=3, only=(), skip=(), quiet=False):
    docs, states, results = {}, {}, []
    shape = "ships" if os.path.isfile(os.path.join(root, WF)) else "none"
    if os.path.isfile(os.path.join(root, "library/registry/trails.json")):
        shape = "both" if shape == "ships" else "trails"

    def doc_for(rel):
        if rel not in docs:
            docs[rel] = Doc(root, rel)
        return docs[rel]

    def add(rec):
        results.append(rec)
        states[rec["id"]] = rec["state"]

    for o in ops:
        why = selected(o, tier, only, skip)
        base = {"id": o["id"], "file": o["file"], "tier": o["tier"], "state": "", "reason": "", "line": None}
        if why:
            add({**base, "state": "skipped", "reason": why})
            continue
        if o["kind"] == "report-only":
            if not os.path.isfile(os.path.join(root, *o["file"].split("/"))):
                add({**base, "state": "not-applicable", "reason": "file not found"})
                continue
            doc = doc_for(o["file"])
            if doc.ok and re.search(o["present_if"], doc.text):
                add({**base, "state": "present"})
            else:
                add({**base, "state": "needs-manual", "reason": "this script does not know that file's schema and will not edit it: " + o["hint"]})
            continue
        doc = doc_for(o["file"])
        if not doc.ok:
            add({**base, "state": doc.state, "reason": doc.reason})
            continue
        if o["kind"] == "per-ship":
            names = list(o["ships"])
            names += [n for n in re.findall(r'^    \{\n      "id": "([^"]+)",$', doc.text, re.M) if n not in names]
            for name in names:
                sub = dict(o, kind="insert", scope={"ship": name})
                if name not in o["ships"]:
                    sub["missing_anchor_state"] = "not-applicable"
                rec = {**base, "id": f"{o['id']}-{name}"}
                if get_span(doc.text, sub["scope"]) is None:
                    rec.update(state="anchor-missing", reason="ship not found")
                else:
                    one_insert(sub, doc, root, states, mode, rec)
                    if rec["state"] == "not-applicable":
                        rec["reason"] = "no Gate C row in this ship"
                add(rec)
            continue
        rec = dict(base)
        one_insert(o, doc, root, states, mode, rec)
        if rec["state"] == "anchor-missing" and o.get("optional"):
            rec["state"] = "skipped-optional"
        add(rec)
    if mode == "apply":
        for doc in docs.values():
            if doc.ok and doc.changed:
                doc.write()
    return results, shape


def exit_code(results):
    return 0 if all(r["state"] in OK_STATES for r in results) else 1


def print_results(results, mode, shape):
    for r in results:
        where = f" (line {r['line']})" if r["line"] and r["state"] in ("applied", "missing") else ""
        why = f": {r['reason']}" if r["reason"] else ""
        print(f"{r['id']:<28} {r['file']:<60} {r['state']}{where}{why}")
    counts = {}
    for r in results:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
    print("\n" + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) + f"   [shape: {shape}, mode: {mode}]")
    bad = [r for r in results if r["state"] not in OK_STATES and r["state"] != "missing"]
    if bad:
        print(f"Wiring incomplete: {len(bad)} operation(s) skipped or blocked. Nothing was guessed. See the lines above.")
    if mode == "apply" and any(r["state"] == "applied" for r in results):
        print("Next: python library/tools/project.py all   then   python library/tools/verify.py")


# ------------------------------------------------------------------ self-test
def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def strip_one(o, tmp):
    """Undo one operation on the temp copy by removing exactly the text it inserts."""
    if o["kind"] == "report-only":
        return
    path = os.path.join(tmp, *o["file"].split("/"))
    if not os.path.isfile(path):
        return
    d = Doc(tmp, o["file"])
    if not d.ok:
        return
    t = d.text
    if o["kind"] == "list-append":
        t = t.replace(", " + o["token"] + "]", "]", 1)
    elif o["kind"] == "list-insert-before":
        t = t.replace(o["token"] + ", " + o["before"] + "]", o["before"] + "]", 1)
    elif o["kind"] == "per-ship":
        t = t.replace(o["insert"], "")
    else:
        t = t.replace(o["insert"], "", 1)
    if t != d.text:
        d.text = t
        d.write()


def selftest(root):
    ok = True

    def expect(label, cond, extra=""):
        nonlocal ok
        print(f"selftest {'ok ' if cond else 'BAD'} {label}{(': ' + extra) if extra and not cond else ''}")
        if not cond:
            ok = False

    tmp = tempfile.mkdtemp(prefix="wiring-")
    try:
        files = sorted({o["file"] for o in OPS if o["kind"] != "report-only"} | {p for o in OPS for p in o.get("requires_path", [])})
        for rel in files:
            src, dst = os.path.join(root, *rel.split("/")), os.path.join(tmp, *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isfile(src):
                shutil.copyfile(src, dst)
            else:
                open(dst, "wb").close()
        real, _ = run(root, OPS, "check")
        real_wired = exit_code(real) == 0
        originals = {rel: sha(os.path.join(root, *rel.split("/"))) for rel in files if os.path.isfile(os.path.join(root, *rel.split("/")))}
        for o in reversed(OPS):
            strip_one(o, tmp)
        results, shape = run(tmp, OPS, "check")
        wrong = [r["id"] + ":" + r["state"] for r in results if r["state"] not in ("missing", "not-applicable")]
        expect("every operation is missing after stripping", not wrong, ", ".join(wrong))
        expect("check exits 1 while wiring is missing", exit_code(results) == 1)
        eols = {}
        for rel in {o["file"] for o in OPS if o["kind"] != "report-only"}:
            d = Doc(tmp, rel)
            eols[rel] = (d.eol, d.bom)
        results, shape = run(tmp, OPS, "apply")
        wrong = [r["id"] + ":" + r["state"] for r in results if r["state"] not in ("applied", "not-applicable")]
        expect("apply wires every operation", not wrong, ", ".join(wrong))
        after = {rel: sha(os.path.join(tmp, *rel.split("/"))) for rel in files}
        results, shape = run(tmp, OPS, "apply")
        wrong = [r["id"] + ":" + r["state"] for r in results if r["state"] not in ("present", "not-applicable")]
        expect("second apply finds everything present", not wrong, ", ".join(wrong))
        again = {rel: sha(os.path.join(tmp, *rel.split("/"))) for rel in files}
        expect("second apply changes no byte", after == again)
        results, shape = run(tmp, OPS, "check")
        expect("check exits 0 after apply", exit_code(results) == 0)
        for rel in ("library/registry/skills.registry.json", "library/registry/workflows.json", "templates/run.json"):
            try:
                with open(os.path.join(tmp, *rel.split("/")), encoding="utf-8") as f:
                    json.load(f)
                valid = True
            except ValueError:
                valid = False
            expect(f"{rel} is valid JSON", valid)
        with open(os.path.join(tmp, "library/tools/verify.py"), encoding="utf-8") as f:
            try:
                compile(f.read(), "verify.py", "exec")
                compiled = True
            except SyntaxError:
                compiled = False
        expect("verify.py still compiles", compiled)
        kept = all(Doc(tmp, rel).eol == eols[rel][0] and Doc(tmp, rel).bom == eols[rel][1] for rel in eols)
        expect("line endings and byte-order marks are kept", kept)
        if real_wired:
            same = [rel for rel in originals if originals[rel] != after.get(rel)]
            expect("stripped then re-applied files equal the repository files", not same, ", ".join(same))
        else:
            print("selftest --  repository is not fully wired yet; the byte comparison with the repository was skipped")
        # negative case: the Gate C anchor is gone, nothing may be written
        for o in reversed(OPS):
            strip_one(o, tmp)
        wf_path = os.path.join(tmp, *WF.split("/"))
        with open(wf_path, "rb") as f:
            raw = f.read()
        with open(wf_path, "wb") as f:
            f.write(raw.replace(b'"gate": "C"', b'"gate": "X"'))
        before = sha(wf_path)
        results, shape = run(tmp, OPS, "apply", only=("W-03",))
        states = {r["id"]: r["state"] for r in results if r["id"].startswith("W-03")}
        expect("a missing anchor is reported, not guessed", states.get("W-03-ss-abridged") == "anchor-missing" and exit_code(results) == 1, str(states))
        expect("a missing anchor leaves the file byte-identical", sha(wf_path) == before)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("selftest passed" if ok else "selftest FAILED")
    return 0 if ok else 1


# ------------------------------------------------------------------ command line
def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="apply_wiring.py", description="Insert the upgrade wiring into existing files.")
    ap.add_argument("--root", default=ROOT_DEFAULT)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--self-test", action="store_true", dest="selftest")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--report")
    ap.add_argument("--tier", type=int, default=3, choices=(1, 2, 3))
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--skip", action="append", default=[])
    a = ap.parse_args(argv)
    modes = [a.check, a.apply, a.selftest, a.list]
    if sum(bool(m) for m in modes) != 1:
        ap.print_usage()
        return 2
    root = os.path.abspath(a.root)
    if not os.path.isfile(os.path.join(root, "library", "registry", "skills.registry.json")):
        print(f"{root} does not look like the Convenium.Design repository (no library/registry/skills.registry.json)")
        return 2
    if a.list:
        for o in OPS:
            print(f"{o['id']:<14} tier {o['tier']}  {o['kind']:<18} {o['file']}")
        return 0
    if a.selftest:
        return selftest(root)
    mode = "apply" if a.apply else "check"
    results, shape = run(root, OPS, mode, a.tier, a.only, a.skip)
    if shape in ("trails", "both"):
        print("trails.json found: this script does not know its schema and will not edit it. Add the mobile gate, the spend "
              "gate and the asset-production phase to each trail by hand (docs/upgrade/PLAN.md), then run --check again.")
    print_results(results, mode, shape)
    code = exit_code(results)
    if a.report:
        report = {"tool": "apply_wiring", "version": 1, "root": "(repository root)", "mode": mode, "shape": shape,
                  "ops": [{k: r[k] for k in ("id", "file", "tier", "state", "reason", "line")} for r in results],
                  "summary": {s: sum(1 for r in results if r["state"] == s) for s in sorted({r["state"] for r in results})},
                  "exit": code}
        with open(a.report, "w", encoding="utf-8", newline="\n") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
