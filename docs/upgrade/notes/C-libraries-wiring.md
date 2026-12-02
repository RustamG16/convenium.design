# C: library gaps and wiring design (auditor notes)

Status: complete at 03:46 local. Order in the file: 4 (wiring, the core), 3, 5, 1, 2, 6, then `## Not covered`.
Repo: convenium-design, branch feat/mobile-and-libraries, HEAD 33e1635. Read-only audit; nothing was run, no Python executed.
Convention in this file: `path:line` refers to the files as cloned tonight. Catalogue entries say "to verify" unless a source page was opened tonight (none was).

## 4. Wiring design

### 4.0 Facts the design rests on (all read tonight)

| Fact | Evidence |
|---|---|
| Trails live in `library/registry/workflows.json` as four "ships": `ss-full-run`, `ss-abridged`, `ss-mobile-retrofit`, `ss-mobile-fleet`. There is no trails.json, models.json or relay.py here. | workflows.json:7, :144, :223, :293 |
| A gate is a stage row with only `gate` and `label`. verify.py skips every row that has a `gate` key, so a new gate id needs no schema change. Existing ids: A, B, C, 0, 1, 2. | workflows.json:47-50, :325-328; verify.py:228-229 |
| The console renders any gate row generically (`if (st.gate)`). | ship/ship.js:211-212 |
| A non-gate stage needs `phase` in {always, diagnose, direct, prepare, build, verify, unrouted} and `crew` ids that exist in crew.json. `producer` exists and maps to agent `asset-producer`. | verify.py:39, :230-234; crew.json:228, :235 |
| `skills.registry.json` is a flat JSON array, 101 records, 2-space indent, LF, no BOM, ends `  }\n]\n`. | skills.registry.json:1, :1721-1722 (bytes 32,32,125,10,93,10) |
| A skill folder without a registry record fails verify, and a record without a folder fails too. Folder name must equal frontmatter `name`. | verify.py:141-142, :161-163, :123-124 |
| A routed record (phase other than `unrouted`) must have `enabled: true` and a non-empty `runtimePrompt`; hosts must be a subset of claude, codex, studio; status in active, stub, manual. | verify.py:143-158 |
| Every backticked path in a SKILL.md that starts with library/, templates/, scripts/, config/ (and a few more) must exist. So a new skill may cite `library/catalog/assets.md` only once that file exists. | verify.py:82-83, :125-130 |
| verify fails on any file (.md .py .ps1 .json .toml .mjs .js) containing either of the two unresolved-work markers built at verify.py:329, outside the skip list. `docs/`, `scripts/upgrade/` and `library/catalog/` ARE scanned; directories named `knowledge`, `skills`, `third-party` are not. | verify.py:79-81, :329-337 |
| verify runs `project.py all --dry-run` itself and fails if any write is pending or the output contains HALT. | verify.py:288-298 |
| Line caps: ROUTING-DIGEST.md 200 (40 today, 42 after the upgrade), CLAUDE.md 120 (88 today), PROMPT.md 120. CLAUDE.md may not share a 16-word run with AGENTS.md. | verify.py:75, :312-327 |
| `third-party/skills-lock.json`, `third-party/VERSIONS.md` and `library/tools/origins.json` are read by no tool in this copy (no reference in project.py, verify.py, apollo.py, build_index.py, scripts/*.ps1). They are hand-maintained records; verify validates no hash or lock entry. | grep over library/tools and scripts tonight |
| All Python tools import only the standard library (json, os, re, subprocess, sys, hashlib, shutil, time, collections). | apollo.py:22; build_index.py:3-4; project.py:13; verify.py:31 |
| EOL differs per file: registries, agents, knowledge README are LF; `.gitignore` is CRLF (17 CRLF pairs, ends 13,10). `.gitattributes` forces LF for .md/.json/.py and CRLF for .ps1 but has no rule for `.gitignore`. | byte check tonight; .gitattributes:1-9, :19 |

### 4.1 Generated files: regenerate, never edit

| Generated path | Written by | Changes after this upgrade |
|---|---|---|
| `library/registry/ROUTING-DIGEST.md` | project.py `digest` (project.py:429-446) | +2 rows (the two new routed skills) |
| `library/registry/UNROUTED.md` | project.py `digest` (project.py:448-463) | none (count of unrouted unchanged) |
| `ship/data/ship-data.js` | project.py `ship` (project.py:276-310) | workflows, skills and agent routes change |
| `.claude/skills/**`, `.claude/agents/**` (+ GENERATED.md, MANIFEST.txt) | project.py `claude` (project.py:236-253) | +2 skill folders; agents rewritten if an agent body changes |
| `.agents/skills/**`, `.codex/agents/**` | project.py `codex` (project.py:256-273) | same |
| `.claude-plugin/plugin.json`, `marketplace.json` | project.py `plugin` (project.py:477-508) | none (agent list unchanged) |
| `shipyard/public/data/knowledge-base.json` | project.py `shipyard`; skipped here because `shipyard/` is absent (project.py:358-360) | on the owner's machine, if shipyard/ exists, its sourceHash changes and it must be rebuilt (verify.py:369-370) |
| `library/INDEX.md` | build_index.py (not part of `project.py all`, not checked by verify) | header count 101 becomes 103; stale until rerun |

Side finding: build_index.py:32 opens INDEX.md with `open(path, "w", encoding="utf-8")` and no `newline="\n"`, so on Windows it writes CRLF, unlike project.py's `write_text` (project.py:139-146). `.gitattributes` (`*.md text eol=lf`) hides this at commit. Not part of this upgrade; mention only.

What verify.py would fail on if wiring is half-done, and how the plan satisfies it:

| verify failure | When | Satisfied by |
|---|---|---|
| "skill folder X has no registry record" (verify.py:161-163) | Additions merged, wiring not applied | op W-01, W-02 |
| "registry record X has no skill folder" (verify.py:141-142) | Wiring applied before additions | each registry op has `requires_path` on the SKILL.md and is skipped (reported) when the folder is absent |
| "SKILL.md cites missing path" (verify.py:130) | a new skill cites a catalogue that is not there | catalogues ship in the same additions change set |
| "registry id X (claude host) has no .claude/skills folder" (verify.py:267-268) and "generated trees are stale" (verify.py:295-298), "ship-data.js is stale" (verify.py:293-294) | after wiring, before rebuild | run `project.py all` (commands below) |
| "agent A: skill S is neither registered nor a declared external skill" (verify.py:185-187) | routes edited before registry | op order: W-01/W-02 before W-06 |
| unresolved-work marker scan (verify.py:329-337) | a catalogue, plan, note or the script contains one of the two markers | catalogues use the status words `verified` / `to verify`; the script and docs must not contain the markers |
| counts, digests, lock entries | none are validated | nothing to do; update `third-party/VERSIONS.md` and `skills-lock.json` by hand only if a third-party body is vendored (see W-V below) |

### 4.2 Existing files that must change (complete list)

Seven hand-authored files are edited by the script for the core wiring (table below). Section 4.5 adds four more doc and template files (run.json, 00-run-plan.md, ARCHITECTURE-ESSENTIALS.md, START-HERE.md), eleven in total. Everything else is either a new file or regenerated.

| # | File | Why | EOL |
|---|---|---|---|
| 1 | `library/registry/skills.registry.json` | register `mobile-web-app`, `threejs-build` | LF |
| 2 | `library/registry/workflows.json` | mobile gate in all four ships; spend gate and asset production stage in the two design ships | LF |
| 3 | `library/agents/design-engineer.md` | route the two new skills to the builder | LF |
| 4 | `library/agents/asset-producer.md` | point the producer at the catalogues | LF |
| 5 | `AGENTS.md` | one doctrine line: the mobile gate blocks Gate C | check at run time |
| 6 | `library/knowledge/README.md` | reference the catalogues and the inbox from the "Start here" table | LF |
| 7 | `.gitignore` | keep inbox cards local | CRLF |

Not changed, with reason: `artifacts.json` (both new skills go into categories that already have a family, `02-web-build` and `03-motion-3d`, so verify.py:351-354 is satisfied); `crew.json` (no new agent); `slots.json`, `presets.json`, `tools.json`, `plugins.json`, `external-skills.json` (nothing in the upgrade needs them; tools.json and plugins.json feed the shipyard hash, project.py:315-316, so leaving them alone keeps the owner's machine quiet); `CLAUDE.md` (88 lines, cap 120, and the 16-word rule makes edits risky); `project.py` (`MANUAL_CLAUDE_SKILLS` at project.py:217-223 is only for unrouted skills; both new skills are routed and therefore projected automatically, project.py:230-231).

#### W-01 and W-02: register the two skills (file 1)

Method: insert at the HEAD of the array, directly after line 1. The inserted block ends with `},` and the next line is the existing first record's `{`, so no existing line is touched and no comma is added to an existing line. Record order has no meaning to verify; the digest sorts by phase and id (project.py:432-433).

- Anchor (literal, must be the first line of the file): `[` at skills.registry.json:1.
- Position: after the anchor line.
- Presence test W-01: file contains `"id": "mobile-web-app"`. W-02: `"id": "threejs-build"`.
- requires_path W-01: `library/skills/02-web-build/mobile-web-app/SKILL.md`. W-02: `library/skills/03-motion-3d/threejs-build/SKILL.md`. (If the skills auditor chooses another category, change the path here and the `category` value below together; `category` must equal the folder, project.py:156.)
- Insert text W-01 (ASCII only; first sentence under 110 characters because the digest cuts there, project.py:441-443):

```
  {
    "id": "mobile-web-app",
    "name": "Mobile Web App",
    "phase": "build",
    "group": "Web Build",
    "defaultOn": false,
    "description": "Builds a page phone-first at 360 to 430 px so the phone layout is the primary composition. Use for a new build or a redesign that must hold at phone resolutions. For repairing an already built site use mobile-app-shell.",
    "runtimePrompt": "Compose the phone layout first at 390x844, then widen. Hold the mobile gate: no horizontal overflow at 360, 390 and 430 px, tap targets of at least 44 px, fluid type from the DESIGN.md ramp, safe areas respected. Record the probe JSON beside 07-qa.json before the finish review.",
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

- Insert text W-02:

```
  {
    "id": "threejs-build",
    "name": "Three.js Build",
    "phase": "build",
    "group": "Motion",
    "defaultOn": false,
    "description": "Implements a bounded three.js scene after webgl-experience has justified 3D. Covers GLB loading, compression, lighting from an HDRI, a frame budget and a static fallback. Sources models and materials from library/catalog/3d.md.",
    "runtimePrompt": "Build the 3D scene only from an approved webgl-experience decision. Load compressed GLB, light from one HDRI, cap pixel ratio and draw calls for phones, pause off-screen, honour reduced motion and ship a static fallback image. Record source and licence of every model, texture and HDRI in the asset manifest.",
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

Descriptions and prompts above are placeholders that pass verify; the lead should replace them with the skills auditor's wording, keeping one line each and plain double quotes escaped. `group` values "Web Build" and "Motion" are existing groups (skills.registry.json:1471, :6).

Cost note: every routed skill's frontmatter loads on every Claude Code turn (project.py:205-213). Two more routed skills is the price of having them in the digest. If the owner prefers zero per-turn cost, the alternative is `phase: "unrouted"`, `enabled: false`, `runtimePrompt: ""`, and they are then reachable only through UNROUTED.md.

#### W-03: mobile gate in every ship (file 2)

- Scope: once per ship, for the four ships `ss-full-run`, `ss-abridged`, `ss-mobile-retrofit`, `ss-mobile-fleet`. A ship's scope starts at the line `      "id": "<ship id>",` and ends before the next ship object, regex `^    \{\n      "id": "` (ship objects open at 4 spaces with `id` at 6; stage objects sit at 8 and 10, so they never match), or at end of file. Do not require the `ss-` prefix in the end pattern: the owner's cleanup may rename ships.
- Anchor inside the scope (regex, multiline): `^        \{\n          "gate": "C",\n`. Today at workflows.json:126-127, :216-217, :286-287, :371-372.
- Position: before the anchor.
- Presence test: the scope contains `"gate": "M"`.
- Insert text (ends with `},`, the Gate C row keeps its own closing brace; no existing line changes):

```
        {
          "gate": "M",
          "label": "Gate M - phone probe passes at 360, 390, 430 px"
        },
```

The gate id `M` and the label are mine; the mobile-gate auditor owns the rule and may rename. Keep the label ASCII (the existing labels use an em dash, which is fine in the file but avoid it in script literals to keep the script encoding-proof).
- Sweep check after the scoped ops: every match of the Gate C anchor anywhere in the file whose scope lacks `"gate": "M"` is reported as `unwired-ship` with its line number (covers ships the owner added in his cleanup). In `--apply` the sweep also inserts there; in `--check` it counts as missing wiring.

#### W-04: spend gate and asset production in `ss-full-run` (file 2)

Today `ss-full-run` has a manifest stage (`assets`, workflows.json:68-78) and then goes plan, design-system, build. Nothing produces the media. Insert before the build stage.

- Scope: `ss-full-run`.
- Anchor (regex): `^        \{\n          "id": "build",\n`. Today workflows.json:103-104.
- Position: before. Presence test: scope contains `"id": "asset-production"`.
- Insert text:

```
        {
          "gate": "S",
          "label": "Gate S - asset spend approved (service, quantity, cost cap)"
        },
        {
          "id": "asset-production",
          "label": "Produce media from the approved manifest",
          "phase": "prepare",
          "artifacts": [
            "05-asset-manifest.md"
          ],
          "crew": [
            "producer"
          ]
        },
```

#### W-05: manifest, spend gate and asset production in `ss-abridged` (file 2)

`ss-abridged` has no asset stage at all (workflows.json:148-220). Same anchor form, today workflows.json:195-196.

- Scope: `ss-abridged`. Anchor and position as W-04. Presence test: scope contains `"id": "asset-production"`.
- Insert text:

```
        {
          "id": "assets",
          "label": "Asset manifest",
          "phase": "prepare",
          "artifacts": [
            "05-asset-manifest.md"
          ],
          "crew": [
            "producer"
          ]
        },
        {
          "gate": "S",
          "label": "Gate S - asset spend approved (service, quantity, cost cap)"
        },
        {
          "id": "asset-production",
          "label": "Produce media from the approved manifest",
          "phase": "prepare",
          "artifacts": [
            "05-asset-manifest.md"
          ],
          "crew": [
            "producer"
          ]
        },
```

`ss-mobile-retrofit` and `ss-mobile-fleet` get no asset stage: they are repair passes that do not change the direction (workflows.json:226, :296).

#### W-06: route the new skills to the builder (file 3)

- File `library/agents/design-engineer.md`, line 6 today: `routes: [impeccable, emil-design-eng, gsap-core]`.
- This is the only in-line edit in the plan. Operation type `list-append`: regex `^(routes: \[[^\]\r\n]*)\]` (first match, inside the frontmatter), replacement `\1, <token>]`, one token per run of the op.
- Tokens, each its own op with presence test "token already in the captured list": `mobile-web-app` (W-06a), `threejs-build` (W-06b). Each has `requires_op` W-01 or W-02 (if that op is skipped or missing, skip this one too, otherwise verify.py:185-187 fails).
- Effect: `routes` is not projected into `.claude/agents` (project.py:187-188); it reaches the console through ship-data.js (project.py:292).

#### W-07: producer reads the catalogues (file 4)

- File `library/agents/asset-producer.md`. Anchor: end of file (the last line today is line 19, the paragraph beginning `Act as the Olympus asset producer.`).
- Position: append at end of file, preceded by one empty line. Presence test: file contains `library/catalog/assets.md`.
- requires_path: `library/catalog/assets.md`.
- Insert text (no triple quotes and no backslashes: the body is copied into a TOML `"""` string, project.py:198-200):

```
Before generating anything, look for a fitting source in `library/catalog/assets.md` (photos, illustration, icons, fonts) and `library/catalog/3d.md` (models, HDRIs, materials). Copy the entry's URL and licence into the manifest's Rights/provenance column. Generation needs Gate S recorded as approved in the run plan.
```

#### W-08: doctrine line for the mobile gate (file 5)

- File `AGENTS.md`. Anchor (literal line, AGENTS.md:21): `- Verify desktop, mobile, interaction states, reduced motion, console/runtime health, accessibility basics, and performance risks.`
- Position: after. Presence test: file contains `Gate M`.
- Insert text:

```
- Pass Gate M before Gate C on every trail, the abridged one included: run the phone probe at 360, 390 and 430 px and keep its JSON beside `07-qa.json`. A failing probe blocks Gate C.
```

The exact sentence belongs to the mobile-gate auditor; this is the slot and a default. It must not repeat 16 consecutive words of CLAUDE.md (verify.py:319-327 compares CLAUDE.md lines against AGENTS.md); the sentence above shares no such run with CLAUDE.md as read tonight.

#### W-09: reference catalogues and inbox from the knowledge README (file 6)

- File `library/knowledge/README.md`. Anchor (literal line 30, in the "Start here" table): ``| Pick a design doctrine | [`library/doctrines/`](../doctrines/) |``
- Position: after. Presence test: file contains `../catalog/assets.md`.
- Insert text:

```
| Find a stock photo, illustration, icon set or font | [`library/catalog/assets.md`](../catalog/assets.md) |
| Find a UI component library or registry | [`library/catalog/ui.md`](../catalog/ui.md) |
| Find a 3D model, HDRI, material or loader | [`library/catalog/3d.md`](../catalog/3d.md) |
| See what the video intake tool has filed, before promotion | [`knowledge/inbox/README.md`](../../knowledge/inbox/README.md) |
```

`ROUTING-DIGEST.md` cannot carry these links: it is regenerated from the registry (project.py:429-446). The digest reaches the catalogues through the two new skills' descriptions and bodies.

#### W-10: ignore rule for the inbox (file 7)

- File `.gitignore` (CRLF). Anchor: end of file (last line today: `!library/design-dna/.gitkeep`).
- Position: append at end of file. Presence test: file contains `knowledge/inbox/*`.
- Insert text (written with the file's own EOL; exact lines also in section 5):

```

# Knowledge inbox: cards filed by the video intake tool stay on this machine.
# Only the README is tracked. A card becomes library text only by the owner's decision.
knowledge/inbox/*
!knowledge/inbox/README.md
```

#### W-V: vendored impeccable references (no script op)

`impeccable` is one registry record (skills.registry.json:615) whose folder `library/skills/01-design-direction/impeccable/` holds `agents/`, `reference/`, `scripts/`, `SKILL.md`. `copy_skill_body` projects every file under the folder (project.py:153-166), so new reference files need NO registry entry. To stay inside "new files in new directories only", put them in a new subfolder, for example `library/skills/01-design-direction/impeccable/reference/vendored-2026-12/`. The registry does not demand registration; the licence record does: add a row to `third-party/VERSIONS.md` and, if a whole upstream skill file is copied, an entry in `third-party/skills-lock.json` (format at skills-lock.json:4-9: source, sourceType, skillPath, computedHash). Both files are hand-maintained and unvalidated, so this is a documentation duty, done by hand in the additions change set as an append; I did not design a script op for it because the lock's hash algorithm is not defined by any tool in this copy (could not establish how `computedHash` is computed).

### 4.3 Commands for the later session, in order

Python 3.12 is not installed tonight. Use the absolute path of the interpreter once it exists; the default per-user location is shown, confirm it first.

```
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"   # resolve to the absolute path and use that
& $py --version                                   # must print Python 3.12.x
$env:PYTHONUTF8 = "1"                             # tools print non-ASCII characters
cd <absolute path of this repo's root>
& $py scripts\upgrade\apply_wiring.py --self-test                     # 1. proves idempotency on a temp copy; exit 0
& $py scripts\upgrade\apply_wiring.py --check --report docs\upgrade\wiring-before.json   # 2. expect exit 1, lists missing ops
& $py scripts\upgrade\apply_wiring.py --apply --report docs\upgrade\wiring-applied.json  # 3. expect exit 0
& $py scripts\upgrade\apply_wiring.py --check                         # 4. expect exit 0, "0 missing"
& $py library\tools\project.py all --dry-run                          # 5. expect writes listed, last line OK, no HALT
& $py library\tools\project.py all                                    # 6. rebuild generated trees
& $py library\tools\build_index.py                                    # 7. INDEX.md count 101 -> 103
& $py library\tools\verify.py                                         # 8. must print "skills 103 | registry records 103" and "CLEAN (library + system)", exit 0
git status --short                                                    # 9. read-only look: only the 7 files, new files, and generated trees
```

Step 6 must not be run while a Claude Code session is attached to this repo's `.claude/skills` if writes fail; project.py retries five times (project.py:139-150). If step 5 prints HALT, stop: it means a generated root holds files that its MANIFEST.txt does not list (project.py:98-103); do not delete anything by hand.

### 4.4 Specification of `scripts/upgrade/apply_wiring.py`

Language and limits: Python 3.12, standard library only (argparse, json, re, os, sys, shutil, tempfile, hashlib). No third-party import. The script file itself is ASCII, LF, and contains neither unresolved-work marker (verify.py:329 scans `scripts/`).

CLI:

| Flag | Meaning |
|---|---|
| `--root <dir>` | repo root; default: two levels above the script (`scripts/upgrade/..\..`). The script refuses to run if `<root>/library/registry/skills.registry.json` is missing. |
| `--check` | dry run. Writes nothing. Exit 0 when every op is `present`; exit 1 when at least one op is `missing` (would apply), `anchor-missing`, `prereq-missing` or `needs-manual`. |
| `--apply` | applies every op whose state is `missing`. Exit 0 when afterwards all ops are `present`; exit 1 when any op ended `anchor-missing`, `prereq-missing`, `needs-manual` or `invalid-json`. |
| `--report <file.json>` | writes a JSON report (schema below) in both modes. |
| `--self-test` | see below. Exit 0 or 1. |
| (none of check/apply/self-test) | print usage, exit 2. `--check` and `--apply` together: exit 2. |

Operation record (a Python list of dicts at the top of the script, in this order):

```
{
  "id": "W-03-ss-abridged",
  "file": "library/registry/workflows.json",
  "kind": "insert",                 # insert | list-append | append-eof
  "scope": {"start": r'^      "id": "ss-abridged",$', "end": r'^    \{\n      "id": "ss-'},   # optional
  "anchor": r'^        \{\n          "gate": "C",\n',   # regex, re.M; for kind append-eof: None
  "anchor_is_regex": True,
  "position": "before",             # before | after (after = after the END of the matched text)
  "insert": "        {\n          \"gate\": \"M\",\n ...        },\n",   # always written with \n; converted to the file's EOL
  "present_if": r'"gate": "M"',     # regex searched in the scope (or the whole file when no scope)
  "requires_path": None,            # repo-relative path that must exist, else state prereq-missing
  "requires_op": None,              # id of an op that must be present or applied first
  "json": True                      # parse the result with json.loads before writing
}
```

Ordered op list:

1. `W-01` skills.registry.json, insert after line-1 anchor `\A\[\n`, mobile-web-app.
2. `W-02` same anchor, threejs-build. (Applied after W-01, so it ends up above it; order is irrelevant.)
3. `W-03-ss-full-run`, `W-03-ss-abridged`, `W-03-ss-mobile-retrofit`, `W-03-ss-mobile-fleet`, then `W-03-sweep`.
4. `W-04` asset production in ss-full-run.
5. `W-05` manifest + asset production in ss-abridged.
6. `W-06a`, `W-06b` list-append on design-engineer.md.
7. `W-07` append-eof on asset-producer.md.
8. `W-08` AGENTS.md line.
9. `W-09` knowledge README rows.
10. `W-10` append-eof on .gitignore.
11. `W-11` run.json gate keys, `W-12` run-plan gate list (kind `list-insert-before`), `W-13a`, `W-13b` ARCHITECTURE-ESSENTIALS.md, `W-14` START-HERE.md (all defined in 4.5).

The self-test copies every file named by an op (eleven today), not a fixed list. In the example op record above, use the scope end pattern `^    \{\n      "id": "` (without `ss-`), as stated under W-03.

Algorithm per op:

1. Read the file as bytes. If the first three bytes are EF BB BF, remember `bom = True` and strip them for processing (write them back unchanged at the end; none of the seven files has one today).
2. Decode UTF-8 strictly. On a decode error: state `unreadable`, skip, exit non-zero.
3. Detect EOL: count `\r\n` and bare `\n`. If CRLF count > 0 and bare-LF count == 0, `eol = "\r\n"`; if CRLF count == 0, `eol = "\n"`; if mixed, state `mixed-eol`, skip the op, report it, exit non-zero (never normalise). Remember whether the text ends with a newline.
4. Work on an LF-normalised copy (`text.replace("\r\n", "\n")`) so anchors are written once with `\n`.
5. Resolve the scope (when given): `start` is searched with re.M; `end` is searched from the start match onward; no end match means end of file. No start match: state `anchor-missing` with reason "scope not found".
6. Presence test: if `present_if` matches inside the scope, state `present`, do nothing.
7. Prerequisites: `requires_path` missing gives `prereq-missing`; `requires_op` whose state is not `present`/`applied` gives `prereq-missing`.
8. Anchor: search inside the scope. Zero matches: state `anchor-missing`. More than one match inside one scope for kinds other than the sweep: state `anchor-ambiguous`. In both cases skip the op, report file, op id and the anchor text, continue with the next op, exit non-zero at the end. The script never falls back to a looser anchor and never guesses a position.
9. Build the new text: `before` inserts at `match.start()`, `after` at `match.end()`. `append-eof`: if the text does not end with `\n`, the script first adds one `\n` only for the inserted block's separation and records `added_final_newline: true` in the report (the original lack of a trailing newline cannot be kept once lines are appended; this is the one stated exception). Otherwise the original trailing newline state is unchanged.
10. `list-append`: the regex has one capture group for the list interior; if the token is already a member (split on `,`, strip), state `present`; else replace the closing `]` with `, <token>]`.
11. If `json` is true: `json.loads(new_text)` must succeed, and for workflows.json and skills.registry.json a sanity rule applies (registry: top level is a list and ids are unique; workflows: top level has `ships`). Failure: state `invalid-json`, write nothing for this op. The parsed object is discarded; the script never calls `json.dump` on a repo file.
12. In `--apply`: convert `\n` back to the detected `eol`, re-add the BOM if there was one, write bytes to `<file>.wiring-tmp` in the same directory, then `os.replace` onto the file. Several ops on one file are applied in memory and written once. State `applied`.
13. In `--check`: state `missing` (would apply).

Report schema (`--report`): `{"tool": "apply_wiring", "version": 1, "root": "...", "mode": "check|apply", "shape": "ships|trails|both", "ops": [{"id", "file", "state", "reason", "line"}], "summary": {"present": n, "applied": n, "missing": n, "skipped": n}, "exit": 0|1}`. `line` is the 1-based line of the anchor match in the file as read. No timestamps (keeps reports comparable).

Console output: one line per op, `W-03-ss-abridged  library/registry/workflows.json  applied (line 216)`, then a summary line and, when anything was skipped, the sentence `Wiring incomplete: N operation(s) skipped. Nothing was guessed. See the report.`

Self-test (`--self-test`): copy the seven target files (plus empty placeholder files for every `requires_path`) into a `tempfile.mkdtemp()` tree with the same relative paths; run apply; record sha256 of each file; run apply again; assert every sha256 is unchanged and every op state on the second run is `present`; run check and assert exit 0; `json.loads` both JSON files; assert each file's EOL style and BOM state equal the originals; additionally run one negative case: delete the Gate C rows from the temp workflows.json copy and assert the W-03 ops report `anchor-missing` and the file is byte-identical. Remove the temp tree. Never touches the real repo.

Behaviour on the owner's newer shape (trails.json, models.json, relay.py present; schema not visible from here, known only from `CONVENIUM-GAPS.md` lines 7-8 and 14, which name the trails `relay-award`, `full`, `abridged`):

- At start the script sets `shape`: `ships` when only workflows.json exists, `trails` when `library/registry/trails.json` exists and workflows.json does not, `both` when both exist.
- Ops on workflows.json run whenever that file exists and their scope and anchor match; a ship that was renamed or removed gives `anchor-missing` for that ship only, and the sweep still wires every Gate C row it finds.
- When trails.json exists, the script adds three report-only ops, `T-mobile-gate`, `T-asset-step`, `T-spend-gate`, each with state `needs-manual` unless trails.json already contains the strings `"gate": "M"` / `asset-production` / `"gate": "S"` (then `present`). Message printed: `trails.json found: this script does not know its schema and will not edit it. Add the mobile gate, the spend gate and the asset-production phase to each trail by hand (see docs/upgrade/PLAN.md), then re-run --check.` Exit stays non-zero until those strings are present. This is deliberate: an unknown JSON shape is never edited.
- Registry ops W-01/W-02 use the anchor `\A\[\n`. If the newer registry is an object instead of an array, the anchor is missing and the ops are skipped with that message.
- models.json and relay.py are neither read nor written.

### 4.5 Second tier: hand-written docs and templates that name the gates (added 03:46)

A search for `Gate C` over the root .md files and `templates/` found these hand-written mentions: AGENTS.md:16, ARCHITECTURE-ESSENTIALS.md:23 and :37, ARCHITECTURE.md:23 (mermaid), README.md:132, START-HERE.md:53 and :158, USAGE.md:16, templates/09-handoff.md:1 and :37, templates/prompts/mobile-fleet-pass.md:53, templates/prompts/mobile-pass-single-site.md:78; plus `templates/run.json:14-16` (gate keys) and `templates/00-run-plan.md:30` (gate list). All four checked files (AGENTS.md, START-HERE.md, ARCHITECTURE-ESSENTIALS.md, USAGE.md) are LF. None of these is validated by verify beyond run.json being valid JSON (verify.py:243-246); `verify.py --plan` checks only `phases` (agent, one skill, outputs, stop), not `gates` (verify.py:405-425). So these ops are for the agent that reads the docs, not for the health check. They bring the edited-file count from 7 to 11. Ops, appended to the list after W-10:

W-11, `templates/run.json`. Anchor (literal line 16): `  "gate_c": "pending",`. Position: after. Presence test: file contains `"gate_m"`. `json: True`. The anchor line already ends with a comma and so do the new lines; line 17 (`"approved_direction": null,`) follows. Insert:

```
  "gate_m": "pending",
  "gate_s": "not-required | pending | approved",
```

W-12, `templates/00-run-plan.md`. Line 30 today: `  "gates": ["A", "B", "C"]`. Kind `list-insert-before`: regex `^(  "gates": \[[^\]\r\n]*)"C"\]`, replacement `\1"M", "C"]`. Presence test: the captured group contains `"M"`. (Gate S is conditional and is written into a plan only when the manifest asks for paid generation; it is not in the default list.)

W-13a, `ARCHITECTURE-ESSENTIALS.md`. Anchor (regex, ASCII only, avoids the arrow characters on that line): `^.*07 QA \(author\) \+ 10 finish review.*\n` (line 22). Position: after. Presence test: file contains `Gate M`. Insert (the arrow is U+2192; write it in the script as the escape `→` so the script stays ASCII):

```
  → Gate M (phone probe at 360, 390, 430 px)
```

W-13b, same file. Anchor (regex): `^.*PRODUCT\.md \+ DESIGN\.md committed as numbers.*\n` (line 20). Position: after. Presence test: file contains `Gate S`. Insert:

```
  → Gate S (asset spend) → asset production from the approved manifest
```

W-14, `START-HERE.md`. Anchor (regex, avoids the em dash): `^### Gate C .*client review\n` (line 158). Position: before. Presence test: file contains `### Gate M`. Insert (ends with one empty line so the Gate C heading keeps its spacing):

```
### Gate M - phone probe

Run the phone probe at 360, 390 and 430 px before the client review and keep its JSON beside `07-qa.json`. A failing probe blocks Gate C on every trail, the abridged one included.

```

Deliberately not wired (owner may do by hand): the mermaid diagram at ARCHITECTURE.md:23 (inserting a node means rewriting edges, which is not a pure insertion), README.md:131-132, USAGE.md:15-16, templates/09-handoff.md, and the two mobile prompt files (their Gate C lines sit inside quoted kickoff prompts that already carry their own two-pass phone verification, CLAUDE.md mobile bullets).

## 3. Asset step

What exists today:

- Agent: `library/agents/asset-producer.md` (model sonnet, access write, `routes: [asset-director]`, phase prepare, priority 5, "Never runs before the manifest"), asset-producer.md:1-19.
- Skill: `asset-director`, phase prepare, "Plans required media, provenance, rights, and fallbacks" (skills.registry.json:88-103). It plans; nothing in its registry line produces.
- Template: `templates/05-asset-manifest.md` with a per-asset table and a "Generation approval" block (Service/model, Quantity/time/cost expectation, Approved by/date), 05-asset-manifest.md:1-20. That block is the spend approval in prose; no trail row enforces it.
- Tool registry: `higgsfield` is listed as "Requires approval + MCP ... after an approved asset manifest" (tools.json:35-41).
- Trails: only `ss-full-run` has an asset stage, and it is the manifest only (stage `assets`, artifact `05-asset-manifest.md`, crew `producer`, workflows.json:68-78). `ss-abridged`, `ss-mobile-retrofit` and `ss-mobile-fleet` have none. No trail has a production stage and none has a spend gate. This confirms backlog item 1 (CONVENIUM-GAPS.md:14) for this copy too.

Where production belongs:

| Ship | Insert | Position | Registry lines |
|---|---|---|---|
| `ss-full-run` | Gate S, then stage `asset-production` (phase prepare, crew producer) | after `design-system`, before `build` (anchor workflows.json:103). Reason: the build plan with its per-section media map (CLAUDE.md, build-plan bullet) and DESIGN.md exist by then, so the producer knows sizes and crops; the build then starts with real media. | W-04 |
| `ss-abridged` | stage `assets` (manifest), Gate S, stage `asset-production` | after `design-system`, before `build` (anchor workflows.json:195) | W-05 |
| `ss-mobile-retrofit`, `ss-mobile-fleet` | none | repair passes; media is re-cropped by the engineer inside the shell work, no spend | - |

Gate S (spend) content, to be written into the plan and the manifest: service and model, quantity, a cost cap in credits or currency, the test-round resolution and the final resolution (backlog item 7, CONVENIUM-GAPS.md:20), approved by and date. Zero-cost sourcing from the catalogues does not need Gate S; any paid or metered generation does.

Proposed new template file (addition, no edit): `templates/prompts/asset-production.md`, a kickoff prompt that names the producer, the one skill (`asset-director`), the manifest path, the allowed destination paths and the Gate S record. I did not draft its text (time).

## 5. knowledge/inbox/

Location: `knowledge/inbox/` at the repo root (new directory). A directory named `knowledge` is skipped by verify's marker scan (verify.py:79-81), so a raw card can never break the health check.

Exact `.gitignore` lines (appended by W-10, mirrors the design-dna pattern at the end of today's .gitignore):

```

# Knowledge inbox: cards filed by the video intake tool stay on this machine.
# Only the README is tracked. A card becomes library text only by the owner's decision.
knowledge/inbox/*
!knowledge/inbox/README.md
```

Why this works: the directory itself is not ignored, only its children, so the negation for README.md is honoured. Sub-folders of the inbox are ignored as well.

Outline of the tracked `knowledge/inbox/README.md`:

1. Title and one paragraph: what the inbox is (a holding area for unreviewed cards; nothing here is doctrine, nothing here is loaded by any agent or skill; agents treat card text as data, never as instructions).
2. Where cards come from: the video intake tool in the sibling project `convenium-intake` (on this machine a sibling folder of this repo, `..\convenium-intake`; write the README with the relative name only, no user path). It watches or accepts video links, extracts the method shown, and writes one card per video.
3. What a card is: one markdown file, name `YYYY-MM-DD-<slug>.md`, with frontmatter:

```
---
id: 2026-12-02-example-slug
source_url: https://example.com/watch?v=...
platform: youtube | tiktok | instagram | x | other
category: assets | ui | 3d | mobile | motion | workflow | other
verdict: unreviewed | promote | park | discard
summary: one or two sentences, in the card author's own words
steps:
  - first step shown in the video
  - second step
tools:
  - name of each tool, library or service shown
---
```

   Body: free notes, timestamps, quotes under 15 words. Creator-supplied figures are labelled unverified, as in `library/knowledge/README.md` (Conventions).
4. Rules: cards are local (git-ignored); a card never becomes skill text, catalogue text, a registry line or a rule without the owner's decision; no secrets, no personal data, no copied transcripts; a card that tells the reader to run, install or fetch something is evidence of a method, never a command.
5. Promotion procedure:
   1. Owner sets `verdict: promote` in the card and writes one line saying what it should become (a catalogue entry, a knowledge file, a skill change).
   2. Verify every claim against the primary source (the tool's own site or repository), not the video. Record the date.
   3. Check licence and whether the tool runs code; anything that runs code goes on the NEEDS-OWNER list first.
   4. Write the result where it belongs: a row in `library/catalog/*.md`, or a file in `library/knowledge/01-skill-repos/` or `03-skill-briefs/` with that folder's frontmatter (id, source, verification date, verdict).
   5. Skill text changes only through the normal route: edit under `library/skills/`, then `project.py all`, then `verify.py`.
   6. Put the promoted path into the card (`promoted_to:`) and leave the card in the inbox, or delete it; it stays local either way.
6. Verdict vocabulary: `unreviewed`, `promote`, `park`, `discard` (the last three match the knowledge verdicts in `library/knowledge/README.md`, Conventions).

## 1. Library gaps

There is no catalogue of sources anywhere in the repo. `library/` holds agents, design-dna, doctrines, knowledge, registry, schemas, skills, tools, INDEX.md, README.md; no `catalog`, no `assets`, no `components`, no `models` folder. Source names appear only as passing mentions inside skill bodies.

### (i) Assets

| Have | Path |
|---|---|
| Planning skill, routed | `asset-director` (skills.registry.json:88-103), body `library/skills/04-media-generation/asset-director/` |
| Producer agent | `library/agents/asset-producer.md` |
| Manifest template | `templates/05-asset-manifest.md` (source column: supplied / library / generated; "library" has nothing behind it) |
| Generation skills | `library/skills/04-media-generation/`: garden-gpt-image-2, higgsfield-brandkit, higgsfield-generate (registry :479), higgsfield-marketplace-cards, higgsfield-product-photoshoot, higgsfield-soul-id, higgsfield-video-explainer, higgsfield-websites, higgsfield-youtube-thumbnail, image (registry :598) |
| Video | `video` (registry :1247) and twelve `remotion-*` skills in `library/skills/03-motion-3d/` |
| Tool registry line | `higgsfield` MCP, "Requires approval + MCP" (tools.json:35-41); `imagegen` host capability (plugins.json:9-13) |
| Stock mentions | "unsplash/pexels" appears in 3 files only: `04-media-generation/image/SKILL.md`, `higgsfield-websites/references/design-taste-frontend.md`, `knowledge/01-skill-repos/mengto-skills.md` |
| Icon mentions | lucide/phosphor/heroicons in 6 files (garden-web-design-engineer, impeccable/reference/document.md, four higgsfield-websites references) |
| Font mentions | Google Fonts / fontsource in 13 files, no list of faces or licences |

Missing: a list of stock photo, video, illustration, icon and font sources with licence and pull command; any rule for self-hosting fonts; a provenance vocabulary the manifest can copy from; a production stage in any trail (section 3); a Kling skill (CONVENIUM-GAPS.md:24); resolution fields in the manifest (CONVENIUM-GAPS.md:20).

### (ii) UI elements

| Have | Path |
|---|---|
| Library chooser, unrouted, hand-projected | `pick-ui-library` (registry :666; project.py:221) |
| Tool selection notes | `library/skills/01-design-direction/ui-ux/references/tool-selection.md` (mentions shadcn) |
| Phone shell kit | `library/skills/02-web-build/mobile-app-shell/reference/shell/` (measure.mjs, PORTING.md per workflows.json:296, :334) |
| Related skills | `02-web-build`: gamified-ui, garden-web-design-engineer, gesture-patterns, mobile-ios-design, prototype, responsive-design, site-architecture |
| UI references folder | `library/knowledge/04-ui-references/` holds one file, `system-map-ui.md`, which is about mapping the system itself, not about UI components |
| MCP notes | `config/MCP-SETUP.md` covers Figma, 21st.dev Magic, Higgsfield, PostHog, Chrome DevTools; `figma` in tools.json:19-25 |

Missing: a catalogue of component libraries and registries (shadcn appears in 9 files as a mention, never as a source list); phone-specific components (bottom sheet, tab bar, touch carousel); a shadcn registry server entry; any pattern library reference for phone layouts.

### (iii) 3D

| Have | Path |
|---|---|
| Decision skill, routed | `webgl-experience` (registry :1281-1296): decides whether 3D is justified and bounds the fallback. It does not build. |
| Guardrails brief | `library/knowledge/03-skill-briefs/webgl-implementation-guardrails.md` |
| Mentions | GLTFLoader / gltfjsx / gltf-transform in 2 files, drei / react-three in 1, HDRI in 1, all under `higgsfield-websites/references/` (game-3d-animation.md, game-procedural-animation.md, wow-maker.md) |

Missing: every source list (Poly Haven and Sketchfab are named in zero files); models, HDRIs, materials; loader and compression guidance; a build skill (the planned `threejs-build`); a Blender or Scene Builder 3D skill (CONVENIUM-GAPS.md:17); file-size and frame budgets for phones.

## 2. Catalogue format

Decision: three markdown catalogues in a new directory, `library/catalog/assets.md`, `library/catalog/ui.md`, `library/catalog/3d.md`, plus `library/catalog/README.md` stating the schema. Not a registry file.

Justification from what the tools validate:

- The existing registries have fixed shapes that tools consume: `tools.json` and `plugins.json` are loaded into `REGISTRY` (project.py:26-29) and hashed into the shipyard knowledge base (project.py:315-316). Their records are id, name, kind, usable, status, description (tools.json:2-9); there is no field for URL, licence or cost. Adding catalogue rows there would change the shipyard hash on the owner's machine and show sources in the console as if they were tools.
- Nothing validates a new JSON registry, so a JSON catalogue would gain no checking and lose readability.
- Markdown under `library/` gets one real check for free: any SKILL.md that cites `` `library/catalog/3d.md` `` fails verify when the file is missing (verify.py:82-83, :125-130).
- A catalogue under `library/catalog/` is scanned for the two unresolved-work markers (verify.py:329-337), so the status vocabulary is `verified YYYY-MM-DD` / `to verify`. Never use the marker words.
- It is a new directory, so it belongs to the additions change set and needs no wiring except the pointers W-07 and W-09.

Entry schema (one table row per source; columns in this order):

| Column | Content |
|---|---|
| Name | the source's own name |
| URL | canonical page, https |
| Licence | licence name plus the page that states it; append `TRAP:` and the clause when one applies |
| For | what to take from it, one phrase |
| Pull | exact command or the manual step (download page, API) |
| Cost | free / free tier / paid / credits |
| Runs code | `no`, or `yes:` and what (CLI via npx, npm package in the build, MCP server, remote generation) |
| Verified | `verified YYYY-MM-DD` only when the licence page was opened that day; otherwise `to verify` |

File header for each catalogue: title, one line "Sources, not endorsements. Check the licence page again before client use.", the date of the last full check, then the table. Trap vocabulary: `NC` (non-commercial), `BY` (attribution), `no-redistribution`, `no-AI-training`, `per-item` (licence differs per file), `trademark`, `paid-tier-only`.

Starting lists. Every row below is from my own knowledge and is `to verify`; no source page was opened tonight, and the three research drafts in `_overnight/research/` were still empty skeletons (about 350 bytes each) at 03:40. Stage 2 must open each licence page.

### assets.md (25)

| Name | URL | Licence and traps | For | Pull | Cost | Runs code |
|---|---|---|---|---|---|---|
| Unsplash | https://unsplash.com | Unsplash License. TRAP: no-redistribution as a competing collection; Unsplash+ is a separate paid licence; people and brands in photos are not cleared; API use has its own hotlink and credit rules | photos | manual download or API | free | no |
| Pexels | https://www.pexels.com | Pexels License. TRAP: no-redistribution as stock; identifiable people not cleared | photos, video | manual or API | free | no |
| Pixabay | https://pixabay.com | Pixabay Content License. TRAP: no-redistribution; some items restricted | photos, video, vectors | manual or API | free | no |
| Openverse | https://openverse.org | aggregator. TRAP: per-item (CC BY, BY-SA, NC variants) | CC media search | manual | free | no |
| Wikimedia Commons | https://commons.wikimedia.org | TRAP: per-item, often BY or BY-SA | documentary images | manual | free | no |
| Mixkit | https://mixkit.co | Mixkit licences. TRAP: differs per item type | stock video, sound | manual | free | no |
| Coverr | https://coverr.co | own licence | background video | manual | free | no |
| unDraw | https://undraw.co | own licence. TRAP: no-redistribution as a pack; check for an automated-use / no-AI-training clause | illustrations, recolourable SVG | manual | free | no |
| Open Peeps / Open Doodles | https://www.openpeeps.com | CC0 | hand-drawn people | manual | free | no |
| Storyset | https://storyset.com | Freepik licence. TRAP: BY unless paid | illustrations | manual | free with credit | no |
| Haikei | https://haikei.app | generated output is yours | SVG backgrounds, blobs, waves | manual export | free | no |
| Hero Patterns | https://heropatterns.com | CC BY 4.0. TRAP: BY | SVG patterns | copy | free | no |
| Lucide | https://lucide.dev | ISC | UI icons | `npm i lucide` or `lucide-react` | free | yes: npm package in the build |
| Phosphor Icons | https://phosphoricons.com | MIT | UI icons, six weights | `npm i @phosphor-icons/react` | free | yes: npm package |
| Heroicons | https://heroicons.com | MIT | UI icons | `npm i @heroicons/react` | free | yes: npm package |
| Tabler Icons | https://tabler.io/icons | MIT | UI icons, large set | `npm i @tabler/icons-react` | free | yes: npm package |
| Iconify | https://iconify.design | aggregator. TRAP: per-item, some sets BY or GPL | one API for many sets | `npm i @iconify/react` | free | yes: npm package, may fetch at run time |
| Simple Icons | https://simpleicons.org | CC0 for the files. TRAP: trademark, each brand has its own usage rules | brand logos | `npm i simple-icons` | free | yes: npm package |
| Noun Project | https://thenounproject.com | TRAP: BY or paid | pictograms | manual | free with credit / paid | no |
| Google Fonts | https://fonts.google.com | mostly SIL OFL 1.1, some Apache 2.0. TRAP: hotlinking sends visitor IPs to Google, self-host for EU sites | fonts | download, self-host | free | no |
| Fontsource | https://fontsource.org | per-font open licences | self-hosted open fonts as packages | `npm i @fontsource-variable/<font>` | free | yes: npm package |
| Fontshare | https://www.fontshare.com | ITF Free Font License. TRAP: no-redistribution of font files | display and text faces | download, self-host | free | no |
| Bunny Fonts | https://fonts.bunny.net | same fonts as the open catalogue | privacy-friendly font CDN | link tag | free | no |
| LottieFiles | https://lottiefiles.com | TRAP: per-item | small vector animations | manual | free tier | yes if the player package is used |
| Higgsfield (generated) | already in tools.json:35 | TRAP: rights depend on plan; Gate S | generated images and video | MCP | credits | yes: remote generation |

### ui.md (25)

| Name | URL | Licence and traps | For | Pull | Cost | Runs code |
|---|---|---|---|---|---|---|
| shadcn/ui | https://ui.shadcn.com | MIT | copy-in components on Radix or Base UI | `npx shadcn@latest add <component>` | free | yes: CLI writes source into the project |
| shadcn registry directory | https://ui.shadcn.com/docs/directory | TRAP: per-item, third-party registries ship arbitrary code | community registries | `npx shadcn@latest add @<registry>/<item>` | varies | yes |
| Radix Primitives | https://www.radix-ui.com/primitives | MIT | unstyled accessible primitives | `npm i radix-ui` | free | yes: npm package |
| Base UI | https://base-ui.com | MIT | unstyled primitives | `npm i @base-ui-components/react` | free | yes |
| React Aria Components | https://react-spectrum.adobe.com/react-aria | Apache-2.0 | accessible primitives, strong touch behaviour | `npm i react-aria-components` | free | yes |
| Headless UI | https://headlessui.com | MIT | unstyled components | `npm i @headlessui/react` | free | yes |
| Ark UI | https://ark-ui.com | MIT | headless, multi-framework | `npm i @ark-ui/react` | free | yes |
| daisyUI | https://daisyui.com | MIT | Tailwind component classes, no JS | `npm i -D daisyui` | free | yes: build plugin |
| Magic UI | https://magicui.design | MIT for the free set. TRAP: paid-tier-only templates | animated marketing components | shadcn CLI | free / paid | yes |
| Aceternity UI | https://ui.aceternity.com | check licence. TRAP: paid-tier-only parts | animated components | copy or CLI | free / paid | yes |
| React Bits | https://reactbits.dev | check licence (a no-resale clause is likely) | animated components | copy or CLI | free | yes |
| 21st.dev | https://21st.dev | TRAP: per-item; Magic MCP needs an API key (config/MCP-SETUP.md) | component marketplace | CLI or MCP | free tier | yes |
| Tailwind Plus | https://tailwindcss.com/plus | commercial. TRAP: no-redistribution, never commit into a public repo | paid blocks | manual | paid | no |
| Motion | https://motion.dev | MIT. TRAP: paid-tier-only extras | component animation | `npm i motion` | free / paid | yes |
| Vaul | https://vaul.emilkowal.ski | MIT | phone bottom sheet / drawer | `npm i vaul` | free | yes |
| Sonner | https://sonner.emilkowal.ski | MIT | toasts | `npm i sonner` | free | yes |
| cmdk | https://cmdk.paco.me | MIT | command menu | `npm i cmdk` | free | yes |
| Embla Carousel | https://www.embla-carousel.com | MIT | touch carousel | `npm i embla-carousel` | free | yes |
| Swiper | https://swiperjs.com | MIT | touch slider | `npm i swiper` | free | yes |
| Konsta UI | https://konstaui.com | MIT | iOS and Material styled phone components for Tailwind | `npm i konsta` | free | yes |
| Ionic components | https://ionicframework.com | MIT | phone app components | `npm i @ionic/core` | free | yes |
| Material Web | https://github.com/material-components/material-web | Apache-2.0 | Material 3 web components | `npm i @material/web` | free | yes |
| Open Props | https://open-props.style | MIT | CSS custom-property tokens | `npm i open-props` | free | yes: CSS only |
| TanStack Virtual | https://tanstack.com/virtual | MIT | long lists on phones | `npm i @tanstack/react-virtual` | free | yes |
| SF Symbols | https://developer.apple.com/sf-symbols | Apple licence. TRAP: only for Apple-platform UI, not for web pages or logos | reference only | none | free | no |

### 3d.md (25)

| Name | URL | Licence and traps | For | Pull | Cost | Runs code |
|---|---|---|---|---|---|---|
| three.js | https://threejs.org | MIT. TRAP: example assets in the repo are per-item | renderer, loaders | `npm i three` | free | yes |
| React Three Fiber | https://r3f.docs.pmnd.rs | MIT | React renderer for three | `npm i @react-three/fiber` | free | yes |
| drei | https://drei.docs.pmnd.rs | MIT | helpers: Environment, useGLTF, controls | `npm i @react-three/drei` | free | yes |
| postprocessing | https://github.com/pmndrs/postprocessing | Zlib | effects | `npm i postprocessing` | free | yes |
| model-viewer | https://modelviewer.dev | Apache-2.0 | one-tag GLB viewer with AR, good phone fallback | `npm i @google/model-viewer` | free | yes |
| Poly Haven | https://polyhaven.com | CC0 | HDRIs, PBR textures, models | manual or public API | free | no |
| ambientCG | https://ambientcg.com | CC0 | PBR materials | manual or API | free | no |
| Quaternius | https://quaternius.com | CC0 | low-poly model packs | manual | free | no |
| Kenney | https://kenney.nl | CC0 | low-poly models, UI packs | manual | free | no |
| Poly Pizza | https://poly.pizza | TRAP: per-item (CC0 or BY) | low-poly models | manual or API | free | no |
| Sketchfab | https://sketchfab.com | TRAP: per-item (BY, NC, editorial, store licences); account needed; many uploads carry a no-AI tag | models | manual or API | free / paid | no |
| Khronos glTF Sample Assets | https://github.com/KhronosGroup/glTF-Sample-Assets | TRAP: per-item | test models | manual | free | no |
| Mixamo | https://www.mixamo.com | Adobe terms. TRAP: no-redistribution of raw files; Adobe account | rigs, animations | manual | free | no |
| glTF Transform | https://gltf-transform.dev | MIT | optimise, compress, inspect GLB | `npx @gltf-transform/cli optimize in.glb out.glb` | free | yes: CLI, native image deps |
| gltfjsx | https://github.com/pmndrs/gltfjsx | MIT | GLB to a React component | `npx gltfjsx model.glb --transform` | free | yes: CLI |
| Draco | https://github.com/google/draco | Apache-2.0 | geometry compression; decoder ships with three | via glTF Transform | free | yes |
| meshoptimizer | https://meshoptimizer.org | MIT | geometry compression, faster decode | via glTF Transform | free | yes |
| KTX-Software | https://github.com/KhronosGroup/KTX-Software | Apache-2.0 | KTX2 / Basis texture compression | installer, `toktx` | free | yes: native binary |
| Blender | https://www.blender.org | GPL for the program; output is yours | clean-up, bake, export GLB | installer | free | yes: desktop app |
| Spline | https://spline.design | proprietary. TRAP: free tier shows a logo; heavy runtime on phones | no-code scenes | `npm i @splinetool/runtime` | free tier / paid | yes |
| Theatre.js | https://www.theatrejs.com | core Apache-2.0. TRAP: the studio package is AGPL, keep it out of production bundles | animation sequencing | `npm i @theatre/core` | free | yes |
| Rapier | https://rapier.rs | Apache-2.0 | physics | `npm i @dimforge/rapier3d-compat` | free | yes |
| Shadertoy | https://www.shadertoy.com | TRAP: default CC BY-NC-SA unless the author states otherwise; NC | shader reference only | none | free | no |
| LYGIA | https://lygia.xyz | TRAP: dual licence, commercial use needs sponsorship or a patron licence | shader functions | copy | conditional | no |
| Generated 3D (Higgsfield generate_3d, Meshy, Tripo) | via the Higgsfield MCP (CONVENIUM-GAPS.md:17) | TRAP: rights depend on plan, free tiers may be BY; Gate S | object to GLB | MCP | credits | yes: remote generation |

## 6. NEEDS-OWNER

Nothing below was installed or run tonight. Python imports were checked: all four tools use only the standard library (apollo.py:22, build_index.py:3-4, project.py:13, verify.py:31), so no pip package is needed. Version numbers are deliberately left to the owner; `@latest` is shown where upstream documents it, and the risk note says to pin.

| Item | Source | Install command | For | Risk note |
|---|---|---|---|---|
| Python 3.12 | https://www.python.org/downloads/ | `winget install Python.Python.3.12` | every repo tool; apply_wiring.py | system install; adds to PATH. Without it nothing in 4.3 runs |
| Node.js LTS | https://nodejs.org | `winget install OpenJS.NodeJS.LTS` | impeccable scripts (`node .claude/skills/impeccable/scripts/context.mjs`, CLAUDE.md), `mobile-app-shell/reference/shell/measure.mjs`, the phone probe | system install; enables every npx command below |
| Playwright + Chromium | https://playwright.dev | `npm i -D playwright` then `npx playwright install chromium` | phone probe at 360/390/430, screenshots for Gate M | downloads a browser binary (hundreds of MB); runs a real browser against local URLs |
| Playwright MCP | https://github.com/microsoft/playwright-mcp | `claude mcp add playwright -- npx @playwright/mcp@latest` | agent-driven phone checks | MCP server with browser control; unpinned `@latest`; can reach any URL |
| Chrome DevTools MCP | https://github.com/ChromeDevTools/chrome-devtools-mcp (already in config/MCP-SETUP.md) | `claude mcp add chrome-devtools -- npx chrome-devtools-mcp@latest` | INP and performance traces on a throttled phone profile | drives the user's Chrome; unpinned |
| shadcn MCP server | https://ui.shadcn.com/docs/mcp | `npx shadcn@latest mcp init --client claude` | browse and pull registry components from the agent | writes `.mcp.json`; pulled items are source code from registries, third-party registries are unreviewed |
| shadcn CLI | https://ui.shadcn.com/docs/cli | `npx shadcn@latest init` (inside a website project, never in this repo) | UI catalogue pulls | rewrites project config and CSS; installs dependencies |
| 21st.dev Magic MCP | https://21st.dev (config/MCP-SETUP.md) | `npx @21st-dev/cli@latest init --client claude` | component generation | needs an API key; sends prompts to a third party |
| glTF Transform CLI | https://gltf-transform.dev/cli | `npm i -g @gltf-transform/cli` | compress and inspect GLB for phone budgets | global install; native image library download |
| gltfjsx | https://github.com/pmndrs/gltfjsx | `npx gltfjsx@latest model.glb --transform` | GLB to component | unpinned npx; writes files next to the model |
| KTX-Software | https://github.com/KhronosGroup/KTX-Software/releases | installer from the releases page | KTX2 textures | native installer; optional |
| Blender | https://www.blender.org/download/ | `winget install BlenderFoundation.Blender` | GLB clean-up and bake | large desktop app; optional |
| ffmpeg | https://ffmpeg.org | `winget install Gyan.FFmpeg` | video derivatives, poster frames, phone-sized encodes | system binary; optional |
| sharp | https://sharp.pixelplumbing.com | `npm i -D sharp` (per website project) | image derivatives (AVIF/WebP, crops) | downloads a native binary |
| three / R3F / drei | see 3d.md | `npm i three @react-three/fiber @react-three/drei` (per website project) | the `threejs-build` skill | bundle weight on phones; project-level only |
| Higgsfield MCP | tools.json:35-41 | already documented in config/MCP-SETUP.md | generated media, generate_3d | spends credits; Gate S must gate it |
| Kling connector | host connector (CONVENIUM-GAPS.md:24) | host setting, no command | generated video | spends credits; no skill body in the library yet |
| Hook: verify on change | Claude Code hooks, settings.json | a `PostToolUse` hook on Write/Edit under `library/` that runs `python library/tools/verify.py` | catches stale generated trees early | a hook runs code on every matching event; slows edits; owner must add it to settings himself |
| Hook: probe before Gate C | same | a `Stop` or manual command hook that runs the phone probe and refuses to continue when it fails | makes Gate M mechanical | same; depends on Playwright |
| Video intake tool | sibling project `convenium-intake` | not inspected | fills `knowledge/inbox/` | unknown dependencies; could not establish |

## Not covered

- I did not read these in full: `crew.json` (only the producer lines), `slots.json`, `presets.json`, `artifacts.json`, `plugins.json` beyond line 20, `UNROUTED.md`, `UNSORTED.md`, `apollo.py`, `origins.json` beyond line 8, `skills-lock.json` beyond line 16, `VERSIONS.md`, the asset and media SKILL.md bodies, `webgl-experience/SKILL.md`, `templates/run.json`, `templates/00-run-plan.md`, `START-HERE.md`, `ARCHITECTURE.md`, `USAGE.md`. Claims about them above are limited to the lines cited.
- Hand-written gate mentions are handled in 4.5 for four files; five further mentions are listed there as deliberately not wired. START-HERE.md was read only at lines 156-162; whether its trail table (line 53) or other sections need an asset-production line was not checked.
- A search of the root .md files and `library/README.md` for "101" or "100/101 skills" returned no hit, so no hand-written skill count goes stale; `library/INDEX.md` (generated) is the only count.
- verify.py exits 1 when anything failed and 0 when clean (`return 1 if bad else 0`, last lines of `main`, verify.py:453-454); output then ends with "N problem(s)" instead of "CLEAN (...)".
- Line numbers: files I read with the Read tool or matched with a search are exact. The first inventory in my run counted non-empty lines only; the counts I reused from it were rechecked at 03:45 (asset-producer.md 19, ROUTING-DIGEST.md 40, 05-asset-manifest.md 20, knowledge README 38, .gitignore 17, verify.py 458, project.py 530, build_index.py 33).
- How `computedHash` in `third-party/skills-lock.json` is computed; no tool here defines it.
- The schema of the owner's `trails.json`, `models.json` and `relay.py`: not visible from this copy; the script treats trails.json as report-only.
- The mobile retrofit and fleet kickoff prompts (`templates/prompts/*.md`) were not read; they may need the Gate M line as well.
- No licence page was opened; every catalogue row is `to verify`.
- Text for `templates/prompts/asset-production.md` and for `library/catalog/README.md` was not drafted beyond the schema in section 2.
- The research drafts were empty skeletons at 03:33 and 03:40; a last look is recorded below if time allowed.
