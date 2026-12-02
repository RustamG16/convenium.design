# Catalogues: assets, UI elements, 3D

Where to get media, components and 3D material, with the licence and the exact way to pull each source. Sources, not
endorsements: open the licence page again before client use.

| File | What it lists |
|---|---|
| `assets.md` | photos and video, illustration and patterns, icons, fonts, motion files, generated media |
| `ui.md` | component sources and registries, unstyled primitives, phone components, tokens and helpers |
| `3d.md` | engines and helpers, model and material sources, compression and optimisation tools, shader sources |

## Columns (one table row per source)

| Column | Content |
|---|---|
| Name | the source's own name |
| URL | the canonical page |
| Licence | the licence name and the page that states it; `TRAP:` and the clause when one applies |
| For | what to take from it, in one phrase |
| Pull | the exact command, or the manual step |
| Cost | free, free tier, paid, or credits |
| Runs code | `no`, or `yes:` and what runs (an npm package in the build, a command line tool, an MCP server, remote generation) |
| Verified | `verified YYYY-MM-DD` when the licence page named in the Licence column was opened that day and says what the row says; otherwise `to verify` |

A `to verify` row is a lead, not a clearance. Do not rely on it for a client; open its licence page first and record
the date.

## Trap words

`NC` non-commercial only; `BY` attribution required; `SA` share-alike; `no-redistribution` the files may not be offered
again as a collection or pack; `no-AI-training` the licence forbids use for training; `per-item` the licence differs
per file; `trademark` brand marks have their own rules; `paid-tier-only` part of the set needs a paid plan;
`copyleft` the licence forces the project's own source to be opened.

## Rules

1. A source enters with the URL of its own licence page. Never copy licence text into a row; link it.
2. A source that runs code says so in the Runs code column. Installing or enabling that code is the owner's decision
   and is listed in `docs/upgrade/NEEDS-OWNER.md`; this repository installs nothing.
3. The chosen source goes into the project's asset manifest, Rights/provenance column: name, URL, licence, date.
4. Binary files never go into this repository; they live in the website project (`public/media/`).
5. Paid or metered sources, and every generated asset, need Gate S: `library/gates/assets/README.md`.
6. Fonts are self-hosted. A request to a third-party font server sends the visitor's address to that server, and some
   licences forbid handing the font files on; self-hosting avoids the first and the licence column shows the second.
7. A tip from `knowledge/inbox/` enters a catalogue only through the promotion steps in its README.
