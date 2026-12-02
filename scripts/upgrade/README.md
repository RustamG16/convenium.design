# Upgrade wiring

`apply_wiring.py` makes the small edits to existing files that the mobile gate, the asset step and the catalogues
need. Everything else of the upgrade is new files in new folders. The script is meant to be re-run on top of the
owner's cleanup: it inserts whole lines at an anchor, skips what is already there, and never rewrites a JSON file.

```powershell
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"     # Python 3.12; the script needs only the standard library
& $py scripts\upgrade\apply_wiring.py --self-test                  # proves the operations on a temporary copy; exit 0
& $py scripts\upgrade\apply_wiring.py --check --report wiring-check.json   # dry run; exit 1 while anything is missing
& $py scripts\upgrade\apply_wiring.py --apply --report wiring-applied.json # inserts what is missing; exit 0 when all wired
& $py library\tools\project.py all                                 # rebuild the generated trees
& $py library\tools\build_index.py                                 # refresh library/INDEX.md (the skill count changes)
& $py library\tools\verify.py                                      # must end with CLEAN (library + system)
& $py scripts\upgrade\apply_wiring.py --list                       # every operation with its file and tier
```

Run it from the repository root. `--root DIR` points it at another checkout. The report files are scratch output;
do not commit them.

## What it does and refuses to do

- Each operation has an id, a file, an anchor (a whole-line literal or a regex), a position (before or after the
  anchor), the exact lines to insert, and a presence test. If the presence test matches, the operation is
  `present` and nothing is written, so a second run changes no byte.
- It keeps each file's line endings (`.gitignore` is CRLF, the rest LF) and byte-order mark, and writes a file only
  when an operation changed it. JSON files are parsed in memory to check the result and are never serialised again.
  `verify.py` is compiled in memory after its insertions.
- When an anchor is missing or matches more than once it writes nothing for that operation, prints the operation id,
  the file and the anchor, goes on with the next one, and exits 1. It never falls back to a looser anchor.
- An operation that needs a new file first (a registry record needs its skill folder) reports `prereq-missing` until
  the additions are in place. Apply the additions first, then the wiring.

## States

`present` already wired; `applied` written now; `missing` (check only) would be written; `anchor-missing` and
`anchor-ambiguous` the file changed shape, nothing written; `prereq-missing` a needed file or earlier operation is
absent; `invalid-json` or `invalid-python` the result would not parse, nothing written; `needs-manual` a file whose
schema the script does not know; `not-applicable` nothing to wire there; `skipped` left out by `--tier`, `--only` or
`--skip`; `skipped-optional` an optional record whose prerequisite is absent.

## Tiers and switches

| Tier | Operations | Use |
|---|---|---|
| 1 | W-01 to W-05, H1 to H3 (with the guards H2g and H2h), W-10 | enforcement: the two skill records, Gate M and Gate S in the ships, the asset-production stage, the `verify.py` hooks, the ignore rule for the inbox |
| 2 | H5 to H7, H9 to H16, W-06, W-07, W-11 to W-13 | doctrine, agents, templates and the three kickoff prompts |
| 3 | H8, B-P1, B-P2, W-09, W-V | pointers between skills, the knowledge README rows, the licence record |

`--tier 1` applies only tier 1; `--tier 2` tiers 1 and 2; the default is all three. `--only ID` runs one operation
(a trailing `*` matches a prefix) and `--skip ID` leaves one out; both can be repeated and must be given on `--check`
too, otherwise `--check` reports the skipped operation as missing.

## The one switch that softens the plan rule

After wiring, `verify.py --plan` fails a run plan that has no phase that outputs `.olympus/07-mobile-probe.json`
(unless it is a plan with no build that sets `"mobile_gate": "not-applicable: concept-only"`), whose Gate M phase does not
name `mobile_gate` in its stop condition, that has no independent-critic phase after it, or whose reviewer does not list
the phone evidence first. That includes the plans of runs that were written before the upgrade. This strict rule is
what "Gate M on every trail" means. To soften it, skip the one operation that inserts it:

```powershell
& $py scripts\upgrade\apply_wiring.py --apply --skip H2
& $py scripts\upgrade\apply_wiring.py --check --skip H2
```

Then `verify.py --plan` goes back to checking only the shape of a plan. Gate M itself, `verify.py --mobile <project>`,
the templates and the ships are unchanged, so the gate can still be run and recorded; it is just no longer required by
the plan check. The two guards H2g and H2h stay: they only make `verify.py --plan` report a malformed plan (not a
JSON object, `phases` not a list, a phase that is not an object) instead of raising. If H2 was applied earlier, delete
the block that starts with the comment `Gate M (phone evidence)` in `check_plan` in `library/tools/verify.py`.

## When an anchor is missing

The file changed shape, usually because of the cleanup. Nothing was written for that operation. Open the file and
find the equivalent line, then either change the anchor in the `OPS` list at the top of the script (a regex, and
`lit()` makes a whole-line literal) or add the lines by hand: the text to insert is the `insert` string of the
operation. Run `--check` again. Never edit the generated trees (`.claude/`, `.agents/skills/`, `.codex/agents/`,
`ship/data/`, the digests, `.claude-plugin/`); rebuild them with `project.py all`.

## The owner's newer shape

If `library/registry/trails.json` exists, the three `T-` operations report `needs-manual`: that file's schema is not
known here, so it is never edited. Add by hand, to every trail, a phase that outputs `.olympus/07-mobile-probe.json`
before the finish review, an `asset-production` phase after the plan, and a user gate S before it; the script then
reports them `present` when their markers are in the file. `relay.py` and `models.json` are neither read nor written.
The registry operations expect `skills.registry.json` to start with `[` on its first line; if it is an object in the
newer shape they report `anchor-missing` and stay unapplied.

## The three commits

The upgrade is kept as three commits so it combines cleanly: 1. additions (new files only), 2. wiring (the hand-written
files this script edits), 3. generated trees (`.claude/`, `.agents/`, `.codex/`, `ship/data/`, `ROUTING-DIGEST.md`,
`UNROUTED.md` if it changed, `.claude-plugin/`, `library/INDEX.md`). Commit 3 can be dropped and rebuilt with
`project.py all` after the cleanup is merged. On a machine that also has `shipyard/`, its knowledge base must be rebuilt
too (`project.py shipyard`), because the registry, the workflows and three agent files feed its source hash.
