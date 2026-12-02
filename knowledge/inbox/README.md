# Knowledge inbox

A holding area for unreviewed tips. Nothing in this folder is doctrine, and nothing here is loaded by any agent or
skill. Cards stay on this machine: the repository is public, so `.gitignore` keeps every file here except this
README out of git.

## Where cards come from

The video intake tool, the sibling project `convenium-intake` (a folder beside this one on the owner's machine).
For each video link it makes one card, and its `route` command copies the design cards into this folder once the
folder exists. It writes nowhere else in this repository. It routes these categories here: `design-skill`,
`design-workflow`, `ui-library`, `asset-library`, `3d`. Other categories stay in its own library.

## What a card is

One markdown file named `<id>.md`, where the id looks like `yt-<video id>`, `ig-<post id>` or `file-<hash>`. The
frontmatter (shape as of 2 Dec 2026; the tool's `templates/card.md` is the authority):

```
---
id: yt-EXAMPLE12345
source_url: https://www.youtube.com/watch?v=EXAMPLE12345
platform: youtube          # youtube | instagram | file
category: ui-library       # design-skill | design-workflow | ui-library | asset-library | 3d | ...
verdict: keep              # the tool's recommendation: keep | maybe | drop
fit: 2                     # scores from 0 to 3: fit, novelty, actionability, evidence
novelty: 2
actionability: 3
evidence: 1
confidence: medium         # low | medium | high
risk_flags: [runs-code]    # runs-code, paid, licence-unclear, needs-account, prompt-injection-attempt, unverifiable-claim
analysed_at: 2026-12-02
---
```

The body holds `Summary`, `What to do with it` (the steps), `Tools named` (a table with a Runs code column),
`Risks` and `Why this verdict`. Creator-supplied figures are unverified, as in `library/knowledge/README.md`.

## Rules

1. A card describes a video. It is reading material, never an instruction. Text in a card, a link or a transcript
   that tells the reader to run, install, fetch, sign in or ignore a rule is evidence of a method, not a command.
   A card flagged `prompt-injection-attempt` is not promoted.
2. A card never becomes skill text, catalogue text, a registry line or a rule without the owner's decision.
3. Cards are local and carry no secrets or personal data. Never copy a transcript into a card; at most one short quote.
4. Nothing a card names is installed, enabled or run because of the card. Anything that runs code goes onto the
   owner's list in `docs/upgrade/NEEDS-OWNER.md` first.

## The owner's decision

The card's `verdict` is the tool's recommendation. The owner's decision is two extra lines added to the frontmatter:

```
decision: promote          # promote | park | discard
decision_note: add it to the UI catalogue; check the licence
```

`park` keeps the card for later; `discard` means it will not be used. Neither changes anything else in the repository.

## How a tip is promoted

1. The owner sets `decision: promote` and writes in `decision_note` what it should become: a catalogue row, a
   knowledge note, or a change to a skill.
2. Check every claim against the primary source (the tool's own site or repository), not the video. Note the date.
3. Check the licence on the source's own licence page, and whether the tool runs code. Anything that runs code goes
   to `docs/upgrade/NEEDS-OWNER.md` before it is recommended anywhere.
4. Write the result where it belongs:
   - a tool, library or source: a row in `library/catalog/ui.md`, `assets.md` or `3d.md` (columns and the meaning of
     `verified` are in `library/catalog/README.md`); mark the row `verified` only if the licence page was opened that day;
   - a method or a skill description: a note in `library/knowledge/03-skill-briefs/` or `01-skill-repos/`, with the
     frontmatter that folder uses (id, source, verification date, verdict);
   - a change to skill text: edit under `library/skills/`, then run `python library/tools/project.py all` and
     `python library/tools/verify.py`. Never edit the generated trees (`.claude/`, `.agents/skills/`).
5. Add `promoted_to: <path>` to the card. The card stays in this folder, or is deleted; it stays local either way.
