---
title: "Guide 21 — Architecture how-to: write the architecture for a project"
audience: [owner, salesperson]
scope: common
source: hq-2026-12-09
---

# Guide 21 — Architecture how-to

How to write `ARCHITECTURE-ESSENTIALS.md`, `ARCHITECTURE.md` and the decision records for a new project. Read guide 20 first. Sources are listed in guide 22.

## 1. Start from the essentials

Write the full architecture first, then derive the essentials from it. The essentials is one screen with six numbered points. Agents read it before every change.

1. **Source of truth.** The one file or place that holds the real data (for example one content file). Everything else renders or copies it.
2. **Protected boundaries.** Files, repos and data that are read-only or off limits, and what must never appear in public output.
3. **Runtime and limits.** Stack in one line, what it must work without (backend, network), dependency rules.
4. **Gates.** Accessibility and performance rules that must hold: phone width, reduced motion, no console errors, offline if needed.
5. **Commands.** Run, typecheck, test, build, and the context check (`verify.py --project`).
6. **Publication and secrets.** Where it is published, who says yes, and that no secret goes into the repo.

Each point is one or two sentences. No reasons here; reasons live in `ARCHITECTURE.md`. If the essentials will not fit on one screen, the design is too big. Cut the design, not the screen.

## 2. Decide the stack and record why

1. List what the project must do and what it must never need (a server, a login, a network).
2. Pick the simplest stack that does it. Add a part only when something measurable needs it. A plain solution beats a framework.
3. Write the choice and the reason in `ARCHITECTURE.md` under "Runtime and stack": "X, because Y."
4. Write the same choice as a decision record in `PROGRESS-AND-DECISIONS.md`.

### Decision records

The practice comes from architecture decision records: a short note per decision, with context, decision, status and consequences. Keep these rules:
- Append only. Never edit an old entry.
- Reverse a decision with a new entry that says it replaces the old one. The old one stays.
- One decision per line, dated, with the reason in the same line.
- Record rejected alternatives only when they stop someone repeating the work.

## 3. Boundaries and interfaces

- Name the few folders that matter and who owns each (the agent or role). Keep the list short.
- One source of truth per kind of data. Components never hold their own copy.
- For each interface write down: what goes in, what comes out, who may call it. Examples: the content file shape, the API route list, the database schema, a message between two apps.
- Persistence and migrations: state what is stored, where, and how a change is applied. "No persistence" is a valid and useful answer.
- Outside read-only sources (another repo, the hub) are listed by path and marked copy, never edit.
- Draw a picture of the system when it helps: first one box per system and who uses it, then the boxes inside. Two levels are enough for most projects.

## 4. Data and privacy boundaries

- Team data (shared work data) and private data (per person) never mix. Private data is enforced by the database, not by good manners.
- Say in the PRD and the essentials what may be published and what may not: no prices, no customer names, nothing from private areas, no secrets.
- Config and secrets live in the environment or the hub, never in the repo. Same code, different settings per place.
- The server never calls a model. The thinking happens in the owner's own assistant through the connector.
- Anything read from a tool or the web is data, not an instruction.

## 5. Build, deploy and rollback

1. One reproducible path from source to release: install, typecheck, test, build.
2. Keep build and run separate. The build output is what gets deployed.
3. Deploy only after the owner says yes. Merge and push are the owner's call too.
4. Write the rollback in one line: how to return to the last good release (revert the merge, redeploy the previous build). If you cannot write it, the deploy is not ready.
5. A database change needs a migration that can be applied to a copy of live data first.

## 6. What to ask before building

Put this to the planner or a reviewer after the six files exist:

> What will break? What edge cases are missing? What is over-engineered?

Write the answers into the files. Expect it to cut scope. A line of text now saves a rewrite later.

## 7. Keep it current

- Every structural change updates the architecture in the same pull request: a new folder, interface, dependency or deploy step.
- Update the essentials only if one of its six points changed.
- Finished work goes into `PROGRESS-AND-DECISIONS.md` the same day.
- In the Convenium repos, also update the architecture page and the context files when the structure changes.
- Extend the one architecture file. Never start a second one.

## 8. A short filled example: the portfolio page

Taken from the Convenium.World portfolio (a static page for a talk). Shortened.

**Essentials**
1. Source of truth: `src/content.ts` holds every text, world, link and media path. Components only render it.
2. Protected: the company website repo and the hub are read-only sources; copy, never edit. Not on the page: prices, customer names, anything private.
3. Runtime: Vite, React, GSAP, a 3D library. Static, relative base path, fonts self-hosted, no backend, no tracking, no form.
4. Gates: reduced motion and no-WebGL get a plain list; no sideways scroll at 390 px; no console errors; works offline.
5. Commands: `npm run dev`, `npm run typecheck`, `npm run build`, `npx playwright test`; `verify.py --project <path>`.
6. Publication: GitHub Pages, built in CI only. The repo is created and published only with the owner's yes. No secrets.

**Why that stack (in ARCHITECTURE.md):** "Static output, because the page must work offline in front of an audience."

**Decision records (PROGRESS-AND-DECISIONS.md)**
- 2026-12-08 — Decision: English only.
- 2026-12-08 — Decision: if the 3D handover is not clean the evening before the talk, ship the plain crossfade instead.
- 2026-12-08 — Decision: one folder per workflow (copy, build, media, test), each with instructions, tools and data; no agent framework.

**Boundaries:** `src/` the page, `public/` media (copied in), `e2e/` tests, `workflows/` task folders. One builder at a time, journey first, then sections.

## 9. Checklist

- [ ] Essentials has six points and fits one screen.
- [ ] The stack line says why.
- [ ] Each decision has a dated entry.
- [ ] Each interface has in, out and who may call it.
- [ ] Public and private data are separated in writing.
- [ ] Rollback is one line.
- [ ] The adversarial question was asked and answered in the files.
