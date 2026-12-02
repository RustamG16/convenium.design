# Questions and the defaults taken

Nobody was available to answer overnight. Each entry: the question, the conservative default that was used, and
what changes if the owner decides otherwise.

## Stage 1 (2 Dec 2026)

**Q1. The brief describes a copy this is not.** It names `scripts/relay.py`, trails and a trail called abridged;
this public copy has its tools in `library/tools/`, no `relay.py`, no `trails.json`, no `models.json`. Trails are
the four ships in `library/registry/workflows.json`.
Default: the gate is planned where enforcement exists here (`verify.py --plan`, a new `verify.py --mobile`, the
ships, the templates). On the newer private shape the wiring script edits neither `trails.json` nor `relay.py`; it
reports `needs-manual` with the row to add. If the owner wants those wired by script, their schema has to be shown.

**Q2. "New files in new directories only" against the repo's own rules.** A skill must live under
`library/skills/<category>/<id>/` and its projections must be regenerated, or `verify.py` fails.
Default: a new skill folder inside an existing category counts as a new directory. Generated trees are rebuilt with
`project.py all` and committed as a third, separate commit, so it can be dropped and rebuilt after the cleanup.

**Q3. 44 px against the repo's 24 px.** The brief asks for tap targets of at least 44 px. The repo's own floor is
44 px for primary controls and 24 px for everything else, and `measure.mjs` counts only targets under 24 px.
Default: Gate M requires 44 px on both axes for every target, except inline text links inside a text block (no 44
px requirement, but they fail under 24 px high). `measure.mjs` and `templates/07-qa.json` are not edited. If the
owner prefers the softer repo rule, change one constant and one filter in `probe.js`.

**Q4. Pages with no primary action.** "Primary action within thumb reach" cannot hold on a legal page or an article.
Default: a waiver per route, accepted only when the build plan's phone section already says `Primary action: none`
with a reason, and printed by the checker as WAIVED so the reviewer and the client see it.

**Q5. What "fresh" means.** Default: probe and screenshots must not be older than the newest source file of the
project (file times, 120 s tolerance on the recorded capture time, plus the commit hash when one is recorded).
Limit: file times mean nothing after a fresh clone or a copy, so evidence has to be captured in the working tree it
describes. A content-hash stamp would remove that limit; it is listed as a follow-up.

**Q6. Old run plans.** After wiring, `verify.py --plan` fails every plan that builds without a phone-evidence
phase, including the plans of client runs already in flight. This is what "every trail" asks
for. Default: ship the rule in the first wiring pass; a concept-only plan sets
`"mobile_gate": "not-applicable: concept-only"`. To soften it, apply the wiring with `--tier 1` minus op H2.

**Q7. impeccable references.** The repo copy already has `ios.md`, `android.md`, `adapt.md` (older than 4.9.2).
The 4.9.2 copy under the Codex folder has no licence file and may carry local edits.
Default: vendor the five newer text files only if their bytes match upstream at a 4.9.2 tag (plan, D7); otherwise
vendor nothing and point at the existing copies. A full upgrade of the vendored skill (scripts included) is the
owner's decision.

**Q8. `pick-ui-library` and `apple-design`.** Both ids already exist in the repo. The hub's `apple-design` holds
Apple guideline pages.
Default: copy nothing; add one pointer card that names no machine path. The hub skill stays out of the public repo.

**Q9. Routed or unrouted.** A routed skill adds its frontmatter to every Claude Code turn; an unrouted one is not
projected to the Claude host at all.
Default: `mobile-web-app` and `threejs-build` are routed (`build`), each with a runtime prompt that states its
condition. To avoid the per-turn cost, set both to `unrouted`; they are then reachable only on Codex or by path.

**Q10. Research drafts.** The three drafts in the shared overnight folder were empty skeletons (about 350 bytes)
at 03:33, 03:40 and 03:44.
Default: the catalogues start from the auditors' own lists, every row marked `to verify`; Stage 2 merges draft
rows only where it opened the licence page itself.

**Q11. Follow-ups seen but out of scope** (not fixed, listed in `AUDIT.md` section 9 and `PLAN.md` section 8):
binary files corrupted by projection; backlog items 4, 5, 6 and 11; a personal path in `library/tools/origins.json`;
two stale statements in `third-party/VERSIONS.md`.

**Q12. No git identity on this machine.** `user.name` and `user.email` are not set, and changing git config was
ruled out.
Default: the commit carries a per-command identity (environment variables for that one command, no config file
touched): the owner's GitHub login with the GitHub no-reply address that already appears in this repository's
history. The owner can amend the author of the local commits before the branch is combined.

## Stage 2

**Q13. impeccable 4.9.2 has no `skill-v4.9.2` tag.** Upstream tags the skill up to `skill-v4.9.1` and has `cli-v4.9.2`
(commit bba37e8f); the install that reports `metadata.version: 4.9.2` matches that commit. The five reference files are
byte-identical to upstream's built copies under `.agents/skills/impeccable/reference/` at that commit (line endings
normalised), and upstream's LICENSE and NOTICE equal the repo's.
Default: vendor the five files unchanged into `mobile-web-app/reference/impeccable-4.9.2/` with NOTICE.md (tag, commit,
source path) and a README that says `audit.native.md` ends with a launcher step that is not vendored and must be skipped.
Alternative if the owner prefers no new vendored text: delete that folder and point `mobile-web-app` at the older copies
in `01-design-direction/impeccable/reference/`; also drop operation W-V.

**Q14. The probe measures against `screen.width`.** Measured in a real mobile emulation: a page wider than the screen
makes the browser widen the layout viewport, so `innerWidth` becomes the content width (600) and a naive probe reports
"no overflow". The probe now compares against `screen.width`, reports `zoomed_out`, and the checker fails it. It also
allows 1 px when testing whether the primary action is inside the first viewport (measured 667.33 on a 667 px screen).
Both came from the measurement of the two fixture pages, not from the plan.

**Q15. The inbox ignore rule was applied early.** The intake tool copies cards into `knowledge/inbox/` once the folder
exists, so the `.gitignore` operation (W-10) was run alone with `--apply --only W-10` right after the folder was created.
The script's presence test treats it as already applied.

**Q16. Verdict words in the inbox.** The intake tool's own card uses `verdict: keep | maybe | drop` and extra score and risk
fields. The inbox README documents that shape and keeps the owner's choice in a separate `decision:` line, so the tool's
field is never overwritten.

**Q17. Softening the plan rule.** The single switch is `--skip H2` on `apply_wiring.py` (documented in
`scripts/upgrade/README.md`). Default stays strict, as decided for Q6.
