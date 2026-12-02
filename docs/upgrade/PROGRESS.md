# Upgrade progress: mobile gate and libraries

Branch `feat/mobile-and-libraries`, local only (never pushed, no pull request). Cut from `main` at `33e1635`.
On "continue": resume at the first unchecked item. Times are local (2 Dec 2026).

## Stage 1: audit and plan (Fable) - complete

- [x] Clone under the heavy lock, branch created (03:31)
- [x] Python 3.12.10 installed with winget, user scope, no agreement prompt (03:36).
      Path: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`. Nothing installed with pip.
- [x] Baseline before any change (03:37): `verify.py` prints `skills 101 | registry records 101` and
      `CLEAN (library + system)`; `project.py all --dry-run` plans 0 writes (33 routed, 68 unrouted)
- [x] Three parallel audits (03:34 to 03:46): `notes/A-flow-gates-mobile.md`, `notes/B-skills-inventory.md`,
      `notes/C-libraries-wiring.md`. Read and checked against the code; conflicts settled in `PLAN.md` section 1
- [x] `AUDIT.md`
- [x] `PLAN.md`
- [x] `QUESTIONS.md` (eleven entries), `NEEDS-OWNER.md` (start)
- [x] `verify.py` re-run with the new `docs/` folder present
- [x] Stage 1 commit (files added by path)

Not done in Stage 1, by design: no implementation, no wiring, nothing fetched from the web, no licence page opened.

## Stage 2: apply the plan (Sonnet; starts only on the orchestrator's message)

Steps are those of `PLAN.md` section 6. Tick each one as it lands; write a blocked step's reason beside its box.

- [x] 1. Read plan and notes; confirm branch and clean tree (2 Dec 07:54, tree clean at f811060)
- [x] 2. Gate M files: checker, probe, capture runner, README, fixtures, plan fixtures. `--selftest` exits 0 (11 cases);
      fixtures give exit 1 and 0; `node --check` clean on both JS files. Found while measuring (step 10 done early,
      see below): in mobile emulation an overflowing page widens `innerWidth` to the content width, so the probe now
      measures against `screen.width` and reports `zoomed_out`; a 1 px tolerance was added for the first-viewport test
- [x] 3. `library/gates/assets/` (Gate S definition, kickoff prompt)
- [x] 4. Skill `mobile-web-app` (SKILL.md, agents/openai.yaml, reference/sources.md) and the D7 check: upstream has tag
      `cli-v4.9.2` (commit bba37e8f..., no `skill-v4.9.2` tag exists); the five files under `.agents/skills/impeccable/reference/`
      at that commit are byte-identical to the Codex copies and were read in full; licence and notice equal the repo's. Vendored
      into `reference/impeccable-4.9.2/` with NOTICE.md and README.md. iPhone claims verified against primary sources by a
      Haiku reader: confirmed items kept, unconfirmed ones worded as "observed" (see `reference/sources.md`)
- [x] 5. Skill `threejs-build` (SKILL.md, references/budgets.md, references/sources.md, agents/openai.yaml); corrections from
      the doc check applied (ratified `KHR_meshopt_compression`, optional Basis transcoder path, self-hosted decoders)
- [x] 6. Catalogues (`library/catalog/`: README, assets 27 rows, ui 25, 3d 25; all `to verify` until step 11), pointer card
      `library/knowledge/07-private-pointers/hig-review.md`, `knowledge/inbox/README.md` (written against the intake tool's
      real card template and schema). Inbox ignore rule applied early with `--apply --only W-10` (Q15)
- [x] 7. `scripts/upgrade/apply_wiring.py` (38 operations in 3 tiers, `--only`, `--skip`, `--tier`, `--list`) and its README
      with the `--skip H2` switch. `--check` on the repository: every anchor found (37 missing, 3 not applicable);
      `--self-test` passes 14 checks (strips each insertion from a temp copy, re-applies, idempotence, EOL kept, a missing
      anchor writes nothing)
- [x] 8. Commit 1: additions (new files only, added by path; `.gitignore` and the two docs are left for commit 2)
- [x] 9. Wiring applied (36 operations applied, W-10 already present, 3 not applicable; second apply changed nothing);
      `project.py all` and `build_index.py` run; `verify.py` prints `skills 103 | registry records 103` and
      `CLEAN (library + system)`. `verify.py --plan` on the three plan fixtures: 0, 1, 1. `verify.py --mobile` on a folder
      without evidence: 3. Commit 2 is the wiring (hand-written files), commit 3 the generated trees
- [x] 10. Measure the two fixture pages in a browser (done early, before commit 1: both pages, four sizes, in the
      Claude Code browser pane; the expected-probe files hold the measured values; screenshots were not stored)
- [ ] 11. Catalogue licence check (30 minutes)
- [ ] 12. The repo's other checks (`scripts/*.ps1`, `apollo.py doctor` if it writes nothing)
- [ ] 13. Phone-app proof run on its screenshots
- [ ] 14. Opus review of the gate; fixes
- [ ] 15. `PROOF.md`, final updates, commit, report
