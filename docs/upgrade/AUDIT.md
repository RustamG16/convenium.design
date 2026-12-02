# Audit: mobile output, libraries, workflow

Public copy `RustamG16/convenium.design` at `33e1635`, read on 2 Dec 2026. Line numbers refer to that commit.
Three detailed auditor notes sit beside this file and carry the file references for every claim:
`notes/A-flow-gates-mobile.md` (flow, gates, phone gap, gate design), `notes/B-skills-inventory.md`
(skills, vendoring, two skill outlines), `notes/C-libraries-wiring.md` (library gaps, wiring, catalogues).
Where a note and `PLAN.md` disagree, `PLAN.md` wins.

Baseline before any change (run tonight with Python 3.12.10): `verify.py` prints
`skills 101 | registry records 101` and `CLEAN (library + system)`; `project.py all --dry-run` plans 0 writes
(33 routed skills, 68 unrouted).

## 1. This copy is not the copy the brief describes

| Brief says | This copy has |
|---|---|
| Tools in `scripts/` | Tools in `library/tools/` (`verify.py`, `project.py`, `apollo.py`, `build_index.py`); `scripts/` holds two thin `.ps1` wrappers |
| `relay.py`, trails, `models.json` | None of the three. "Trail" is a word in prose plus one string in the run plan; the data is `library/registry/workflows.json`, four "ships" |
| impeccable lacks `ios.md`, `adapt.md`, `android.md` | The repo copy has all three (and `adapt.native.md`, `audit.native.md`), in an older version than the 4.9.2 copy under the Codex folder |
| `pick-ui-library`, `apple-design` to be checked for vendoring | Both ids already exist in the repo (different texts from the two personal copies) |

The backlog file was written against the owner's newer private copy. Items 8, 9 and 10 (relay packet, fix counter,
relay kickoff prompt) do not apply here; items 1 to 7 and 11 are visible here (table in note A, section 6).

## 2. How a run flows

```
read order: ARCHITECTURE-ESSENTIALS.md -> AGENTS.md -> START-HERE.md
step 0: .olympus/ from templates/, 00-run-plan.md, verify.py --plan, trail = full | abridged
Brand DNA + intake -> 01 audit -> Gate A -> 02 one direction + 03 critique -> Gate B
-> 05 asset manifest + 06 build plan -> PRODUCT.md + DESIGN.md as numbers
-> build in a fresh session -> 07 QA (author) + 10 finish review (independent) + 08 metrics
-> Gate C -> 09 handoff
```

- Ships (`workflows.json`): `ss-full-run` (line 7), `ss-abridged` (144), `ss-mobile-retrofit` (223),
  `ss-mobile-fleet` (293). A gate is a row with only `gate` and `label`; existing ids are A, B, C, 0, 1, 2.
- Eight agents in `library/agents/`; the director is the main session. One skill body per phase
  (`AGENTS.md:107-135`, `:171-178`). The packet for an agent quotes its row of `00-run-plan.md`.
- Evidence lives in `<project>/.olympus/` (`00` to `10` files, `run.json`). Nothing in this repo stores project evidence.
- Generated trees (`.claude/`, `.agents/skills/`, `.codex/agents/`, `ship/data/`, `ROUTING-DIGEST.md`,
  `UNROUTED.md`, `.claude-plugin/`) are rebuilt by `project.py all`; `verify.py` fails while they are stale.

## 3. What is enforced by code and what is only written down

`verify.py` has three modes (`library/tools/verify.py:429-454`):

| Mode | Checks | Does not check |
|---|---|---|
| no flag | the system repo: skill folders against the registry, phases, agents against crew, workflows shape, required files, generated trees fresh, line caps, unresolved-work markers | anything about a project |
| `--project <path>` | six context files exist and are not empty (`:377-388`) | never opens `.olympus/` |
| `--plan <file>` | plan JSON parses; agent exists; one registered skill or null; outputs and stop present (`:391-426`) | which phases exist, the `gates` array, any review or evidence phase |

Everything else is honour system: Gates A, B and C, "DESIGN.md has numbers", the fresh build session, the two
verification passes, the QA loop bound, and every sentence about mobile. No tool reads `run.json`, a screenshot or a
QA file. A run can reach Gate C on desktop screenshots alone.

## 4. Where a phone viewport is and is not demanded

On the two normal trails the phone appears only as an unquantified word:

- `AGENTS.md:21` "Verify desktop, mobile, ..."; `START-HERE.md:76`, `:142`, `:173` "representative desktop and mobile".
- `visual-qa/SKILL.md:12` "representative wide desktop and narrow mobile widths": no widths, no order.
- `templates/07-qa.md:12` one "Mobile" cell after the "Desktop" cell; `templates/10-finish-review.md:13` free-text
  "Viewport(s):", hero checked "in vw" (`:37`).
- `templates/06-build-plan.md:59-62` "Responsive behavior" is the eighth section; `templates/DESIGN.md:53-54` one
  `breakpoints.target` line; `templates/02-concepts.md:16` one "Mobile behavior" line.
- `workflows.json:107`, `:199`: the build stage has no artifacts; no ship lists a screenshot or a probe file.

Real numbers exist only in the repair lane: `mobile-app-shell` (360 to 430 px band, 390x844 measurement, 44 px
primary and 24 px floor, safe areas on four sides, no overflow from 320 px, device matrix), its `measure.mjs`
(needs Playwright, counts targets under 24 px, takes no screenshot, checks neither safe areas nor thumb reach),
`templates/07-qa.json` (one viewport, fleet lane) and the three mobile kickoff prompts.

## 5. Why phone output comes out weak (a reading, not a fact)

Ranked, strongest first. Evidence per point is in note A, section 4.

1. **The phone is a repair lane, not a design constraint.** Every concrete phone rule sits in `mobile-app-shell`,
   which the digest words as a repair trigger and which only the retrofit and fleet ships name. With one skill body
   per build phase and the engineer's routes being `impeccable, emil-design-eng, gsap-core`, a normal build never
   opens the phone body. The system's own default is "build for desktop, repair the phone in a second run".
2. **Nothing on the normal trails can fail for a phone reason.** No number, no file, no code path.
3. **The design document is desktop-shaped.** The build is made from `06-build-plan.md`; the phone layout is not in
   it as numbers, so the engineer improvises it while typing. This is the same failure the design-system rule
   describes for type (`AGENTS.md:80-84`), left open for the phone.
4. **The one strong culture rule pushes type up for desktop** (hero against the doctrine's display range, in vw).
   No phone type, spacing or first viewport is committed anywhere.
5. **The reviewer has no phone-first order** and a rubric where the phone is a sub-clause of one axis.
6. **The existing measurement is weaker than the stated standard and optional** (24 px against the 44 px rule).
7. **No screenshot tool is assigned on Claude Code**; phone emulation depends on what the host happens to have.

Skills contradict each other on phone numbers (44/24 px, 48 dp, 40 px desktop; breakpoints 767 against
640/768/1024; `vh` units), and no skill says which governs a web build (note B, section 2).

## 6. Skills: coverage, routing, what cannot be reached

101 skills in 11 categories; 33 routed, 68 unrouted. Claude Code gets 38 (33 routed plus five allow-listed in
`project.py:217-223`); Codex gets all 101. Registry, folders and projections agree.

| Area | What exists | Gap |
|---|---|---|
| Mobile | `mobile-app-shell` (routed build, good, a retrofit body); `responsive-design`, `mobile-ios-design`, `gesture-patterns`, `better-layout` (unrouted); impeccable `adapt.md`, `ios.md`, `android.md` | nothing routes phone rules into direction or planning; no home-screen web app body; `mobile-app-shell` hands off to four skills that are absent from the Claude host |
| Assets | `asset-director` (routed, plans only), `asset-producer` agent, manifest template, ten generator skills (unrouted) | no source list of any kind; no production stage in any ship; no icon, font or favicon guidance |
| UI | `pick-ui-library` (unrouted, cannot self-trigger, React only), `impeccable`, `emil-design-eng` | no catalogue of component libraries or registries; no phone component references |
| 3D | `webgl-experience` (routed prepare, a go/no-go spec that refuses numbers) | no build body, no loader or compression guidance, no budgets, no model or HDRI sources |
| Review | `visual-qa` (routed verify), `award-rubric`, `better-interface` | no fixed widths, no phone-first order, no required evidence files |

Unreachable or weakly reachable: 63 unrouted skills are not on the Claude host (backlog item 2); the four
hand-offs named in `mobile-app-shell/SKILL.md:12-15`; `pick-ui-library` (`disable-model-invocation: true`).

## 7. Library gaps

There is no catalogue of sources anywhere in the repo. Stock, icon and font sources appear only as passing
mentions inside skill bodies; Poly Haven and Sketchfab are named in no file; shadcn is mentioned in nine files and
listed nowhere. `templates/05-asset-manifest.md` has a source value "library" with nothing behind it.
`library/knowledge/04-ui-references/` holds one file about the system's own map.

## 8. Licence and provenance findings

- impeccable: upstream `pbakaus/impeccable`, Apache-2.0, pinned commit `1cbee02` in `third-party/VERSIONS.md:7`;
  licence and notice are in `third-party/`. The Codex copy (4.9.2) has no licence file of its own and includes
  code (launcher, bundles). Text references may be vendored with a notice; scripts may not be added tonight.
- Nine skills from `emilkowalski/skills` (among them `pick-ui-library` and the repo's `apple-design`) are in the
  public repo without a licence text in `third-party/` and without a row in `VERSIONS.md`; the repo's own
  knowledge file calls the source MIT. Not verified online tonight.
- The `apple-design` in the hub project is a different skill: it carries Apple guideline pages. It must not go
  into a public repository.
- `third-party/VERSIONS.md:10` cites a lock-file path that does not exist; `:24` claims a recorded package version
  that is not recorded.

## 9. Defects found in passing (not fixed by this upgrade)

1. `project.py:153-166` copies every skill file as text; 28 binary files in 15 skill folders are corrupted in the
   projected trees (three compared, all three differ). Consequence for this upgrade: no binary file goes into a
   skill folder.
2. `build_index.py:28` writes `library/INDEX.md` with the platform line ending.
3. `library/tools/origins.json:9` contains a personal Windows path.
4. `templates/run.json:13` allows `full | abridged`; `templates/00-run-plan.md:15` allows `full | abridged | fleet`.

## 10. Backlog items matched by this upgrade

| Backlog item | Answer in `PLAN.md` |
|---|---|
| 1. No trail includes `asset-producer` | Gate S and an `asset-production` stage in `ss-full-run` and `ss-abridged` |
| 2. Unrouted skills are not projected | the two new skills are routed, so they are projected; the general problem stays with the owner |
| 3. No Three.js build body | `threejs-build` (the backlog calls it `webgl-build`) |
| 4. No Blender or Scene Builder skill | not built; tools listed in `library/catalog/3d.md` and `NEEDS-OWNER.md` |
| 7. No test-round resolution field | carried in the Gate S record (`library/gates/assets/README.md`); the manifest template is not edited |
| 5, 6, 11 | not in scope; listed as follow-ups in `QUESTIONS.md` |
| 8, 9, 10 | not applicable to this copy |

## Not established tonight

- No licence page, upstream commit or third-party skill was opened online; every catalogue row starts as "to verify".
- About 90 skill bodies were not read in full; quality notes exist only for the skills named in note B.
- `apollo.py` and `ARCHITECTURE.md` were read in part only.
- The three research drafts in the shared overnight folder were empty skeletons (about 350 bytes each) at 03:44.
