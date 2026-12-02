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

- [ ] 1. Read plan and notes; confirm branch and clean tree
- [ ] 2. Gate M files: checker, probe, capture runner, README, fixtures, plan fixtures (self-test exits 0)
- [ ] 3. `library/gates/assets/` (Gate S definition, kickoff prompt)
- [ ] 4. Skill `mobile-web-app`; D7 check for the five impeccable reference files
- [ ] 5. Skill `threejs-build`
- [ ] 6. Catalogues, pointer card, `knowledge/inbox/README.md`
- [ ] 7. `scripts/upgrade/apply_wiring.py` and its README (self-test exits 0)
- [ ] 8. Commit 1: additions
- [ ] 9. Apply wiring, rebuild generated trees, `verify.py` CLEAN with 103 skills; commits 2 (wiring) and 3 (generated)
- [ ] 10. Measure the two fixture pages in a browser, if a browser tool is available
- [ ] 11. Catalogue licence check (30 minutes)
- [ ] 12. The repo's other checks (`scripts/*.ps1`, `apollo.py doctor` if it writes nothing)
- [ ] 13. Phone-app proof run on its screenshots
- [ ] 14. Opus review of the gate; fixes
- [ ] 15. `PROOF.md`, final updates, commit, report
