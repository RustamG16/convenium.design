# Reference library

Studied websites and own work that the `reference-study` phase starts from. Award-level work is never made without a
reference; this is where the references live between runs, so each run starts from what was already learned instead
of from memory.

**References teach technique. Their design is never copied.** Every entry says what not to copy.

## Use it (reference-study phase)

1. Classify the request first (`library/registry/WORK-TYPES.md`); its row names the reference types it needs.
2. Pick the entries in `references.json` whose `serves` matches. Read their `entries/<id>.md` and look at `shots/<id>/`.
   Read `techniques.md` for the fifteen techniques the entries cite.
3. Add fresh references from the web for anything the library lacks (always for a gap below), capture them, and
   **write each new one back** here: an entry in `references.json`, `entries/<id>.md`, and one to three screenshots at
   1440 px in `shots/<id>/` (first viewport plus one or two key scroll moments, WebP, about 100 KB each).
4. Record in the project's `01-reference-study.md` under `## From the reference library` which entries were used and
   which were added.

## What is here

| Path | What |
|---|---|
| `references.json` | the index (schema `library/schemas/references.schema.json`), checked by `verify.py` |
| `entries/<id>.md` | one page per reference: structure, motion, type, stack, lesson |
| `shots/<id>/` | screenshots at 1440 px (local only, not in git) |
| `techniques.md` | T01 to T18, the checkable techniques, plus template tells to avoid |

| Entry | Kind | Serves |
|---|---|---|
| `rayda-offer` | owner's own | offer-page (structure and calculator model) |
| `rayda-home` | owner's own | cinematic-site, marketing-site (default setup for pitch sites) |
| `visapanda-hero-preview` | own work, approved by owner on 2026-12-11 as good enough for client prototypes | cinematic-site, marketing-site |
| `white-desert`, `monet-100`, `huxley-saga`, `continuance`, `monument` | external, Awwwards Site of the Day | cinematic-site (and marketing-site) |
| `contralabs` | external, named by the owner for convenium.az | cinematic-site, marketing-site (video-loop hero, one art idea, tile field) |

## Gaps (no reference yet)

**app-ui, dashboard, mobile-app, brand, video.** No reference has been studied for these. A run of one of these types
must add fresh references in its reference study and write them back here. Do not fill a gap with an entry nobody
studied; `verify.py` keeps `gaps` equal to the work types with no entry.

## Rules for entries

- `date_seen` is the day the site was opened; re-check an entry older than six months before relying on its stack.
- Stack clues say how they were found (Awwwards tags, DOM evidence, `package.json`); "not detected" means unproven.
- Screenshots of external sites are study material for this team, not for publication. `shots/` is in `.gitignore`
  and stays on this machine; the repository is public. On a fresh clone `verify.py` warns that the folder is absent;
  when the folder exists, every screenshot `references.json` lists must be there.
- Own work enters only with a recorded owner approval (`approval`).
