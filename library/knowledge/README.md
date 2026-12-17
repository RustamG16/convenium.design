# Knowledge

Curated, verified knowledge filed from sources. This holds **conclusions**, organised by
what they are for rather than by where they came from.

Every claim here is marked as observed or inferred, and every external repo was resolved
live against the GitHub API on the date in its frontmatter. Unresolvable claims are
recorded as unsupported rather than repeated.

```
knowledge/
├── 00-rules/            practices promoted to standing rules
├── 01-skill-repos/      external skill repositories, verified
├── 03-skill-briefs/     individual skills described by a source
├── 04-ui-references/    UI and design references to build from
└── 06-health/           is the local setup correct and correctly used
```

The design doctrines (atelier, kinetic, instrument, cyberpunk-athens) live in
`library/doctrines/`, not here. Tool-shopping research (`02-tool-inventories`,
`05-pending-capture`) and the superseded three-agent design setups (`07-design-systems`)
moved to `unused/library/knowledge/` on 2026-10-08.

## Start here

| If you want to | Read |
|---|---|
| Know whether your installed skills are healthy | [06-health/installed-skills-check.md](06-health/installed-skills-check.md) |
| Build the map of your own system | [04-ui-references/system-map-ui.md](04-ui-references/system-map-ui.md) |
| Find interaction references, sliders, ready GSAP parts and real-site palettes (Details, Smooothy, Osmo, Annnimate, Maxibestof; not installed) | [04-ui-references/premium-site-resource-libraries.md](04-ui-references/premium-site-resource-libraries.md) |
| Make AI-made motion feel less AI (motion principles, real UI capture, a sound library; not installed) | [04-ui-references/ai-motion-edits-feel-real.md](04-ui-references/ai-motion-edits-feel-real.md) |
| Pick a design doctrine | [`library/doctrines/`](../doctrines/) |
| Find a stock photo, illustration, icon set or font | [`library/catalog/assets.md`](../catalog/assets.md) |
| Find a UI component library or registry | [`library/catalog/ui.md`](../catalog/ui.md) |
| Find a 3D model, HDRI, material or loader | [`library/catalog/3d.md`](../catalog/3d.md) |
| See what the video intake tool has filed, before promotion | [`knowledge/inbox/README.md`](../../knowledge/inbox/README.md) |
| The rule that now applies to every new project | [00-rules/six-files-before-code.md](00-rules/six-files-before-code.md) |
| Know why skill records, the reference study and Gates E and G exist | [00-rules/incident-2026-12-11-visapanda.md](00-rules/incident-2026-12-11-visapanda.md) |
| Know why Gate R (readiness, default skills, UI reference, critic before every preview) exists | [00-rules/incident-2026-12-12-convenium-az-preview.md](00-rules/incident-2026-12-12-convenium-az-preview.md) |
| Know the owner's ten binding rules (quote his words, no guessing, no stand-ins, critic before he sees anything) | [00-rules/owner-binding-rules-2026-12-12.md](00-rules/owner-binding-rules-2026-12-12.md) |

## Conventions

- One file per item. Frontmatter carries id, source, verification date and verdict.
- Verdicts: `installed` · `gap` · `park` · `discard`.
- Creator-supplied figures (star counts, time savings, agent counts) are labelled as
  unverified wherever they are repeated.
