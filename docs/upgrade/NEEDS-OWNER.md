# Needs the owner's yes or no

Everything here runs code, costs money, or changes what the public repository redistributes. Nothing on this list
was installed, enabled or changed. Commands are for the owner to run; `@latest` is shown where upstream documents
it, and pinning a version is the safer choice. Entries marked "to verify" were written from general knowledge and
their source page was not opened on 2 Dec 2026; Stage 2 updates this file.

## Already done under the owner's approval

| Item | What happened |
|---|---|
| Python 3.12.10 | installed 2 Dec 2026 with `winget install --id Python.Python.3.12 -e --source winget --scope user --silent --disable-interactivity`; no agreement prompt appeared; no package installed with pip. All four repo tools import only the standard library. |

## Tools that run code

| Item | Source | Install command | What for | Risk |
|---|---|---|---|---|
| Playwright + Chromium | https://playwright.dev | in a website project: `npm i -D playwright` then `npx playwright install chromium` | automated phone evidence for Gate M (`library/gates/mobile/capture.mjs`), the existing `measure.mjs` | downloads a browser (hundreds of MB); drives a real browser against local URLs |
| Chrome DevTools MCP | https://github.com/ChromeDevTools/chrome-devtools-mcp (already named in `config/MCP-SETUP.md`) | `claude mcp add chrome-devtools -- npx chrome-devtools-mcp@latest` | phone emulation, the probe, INP traces without Playwright | drives the user's Chrome; unpinned |
| Playwright MCP | https://github.com/microsoft/playwright-mcp | `claude mcp add playwright -- npx @playwright/mcp@latest` | agent-driven phone checks | browser control from the agent; can reach any URL; unpinned |
| shadcn MCP server | https://ui.shadcn.com/docs/mcp (to verify) | `npx shadcn@latest mcp init --client claude` | browse and pull registry components | writes `.mcp.json`; third-party registries ship unreviewed source |
| shadcn CLI | https://ui.shadcn.com/docs/cli | inside a website project only: `npx shadcn@latest init` | UI catalogue pulls | rewrites project config and CSS; installs dependencies |
| 21st.dev Magic MCP | https://21st.dev (named in `config/MCP-SETUP.md`) | `npx @21st-dev/cli@latest init --client claude` (to verify) | component generation | needs an API key; sends prompts to a third party |
| glTF Transform CLI | https://gltf-transform.dev/cli | `npm i -g @gltf-transform/cli` | compress and inspect GLB for phone budgets (`threejs-build`) | global install; downloads a native image library |
| gltfjsx | https://github.com/pmndrs/gltfjsx | `npx gltfjsx@latest model.glb --transform` | GLB to a React component | unpinned; writes files beside the model |
| KTX-Software | https://github.com/KhronosGroup/KTX-Software/releases | installer from the releases page | KTX2 textures | native installer; optional |
| Blender | https://www.blender.org/download/ | `winget install BlenderFoundation.Blender` | GLB clean-up and baking | large desktop program; optional |
| three, React Three Fiber, drei | see `library/catalog/3d.md` | per website project: `npm i three @react-three/fiber @react-three/drei` | the `threejs-build` skill | bundle weight on phones; project level only |
| sharp | https://sharp.pixelplumbing.com | per website project: `npm i -D sharp` | image derivatives | downloads a native binary |
| ffmpeg | https://ffmpeg.org | `winget install Gyan.FFmpeg` | video derivatives, poster frames | system binary; optional |
| Higgsfield MCP, Kling connector | `library/registry/tools.json`, host connectors | host settings | generated media and 3D | spend credits; Gate S must be approved first |
| Hook: verify on change | Claude Code `settings.json` | a `PostToolUse` hook on writes under `library/` that runs `verify.py` | catches stale generated trees early | a hook runs code on every matching event; the owner adds it himself |
| Hook: Gate M before stopping | Claude Code `settings.json` | a hook that runs `mobile_gate.py` and blocks while it fails | makes Gate M mechanical inside a session | same; depends on a capture tool |

## Decisions about what the repository redistributes

| Item | Finding | Proposed action |
|---|---|---|
| Nine skills from `emilkowalski/skills` (`animate`, `animation-vocabulary`, `apple-design`, `emil-design-eng`, `find-animation-opportunities`, `improve-animations`, `pick-ui-library`, `prototype`, `review-animations`) | in the public repo without the licence text in `third-party/` and without a row in `VERSIONS.md`; the repo's own knowledge file calls the source MIT (not verified online) | fetch the upstream LICENSE, add it as `third-party/EMILKOWALSKI-SKILLS-LICENSE.txt`, add a `VERSIONS.md` row with the commit; if upstream has no licence file, decide whether the nine may stay public |
| impeccable 4.9.2 | the vendored copy is pinned at commit `1cbee02`; the 4.9.2 copy adds ten reference pages and a new launcher (code) | decide whether to upgrade the whole vendored skill from upstream; tonight at most five text files are vendored, and only if their bytes match upstream (plan, D7) |
| Hub `apple-design` (Apple guideline pages) | cannot go into a public repository | keep it as a personal or project skill under another name; the repo gets a pointer card only |
| Third-party skill candidates: `anthropics/skills` (frontend-design), `vercel-labs/agent-skills`, `expo/skills`, `ehmo/platform-design-skills` | licence and content not opened tonight | read each in full, record URL, commit and licence, then decide; nothing is copied before that |
| `third-party/VERSIONS.md` lines 10 and 24 | cite a lock-file path that does not exist and a package version that is not recorded | correct during the cleanup |
| `library/tools/origins.json` line 9 | a personal Windows path in a public file | remove during the cleanup |

## Terms of the generation services (read on 2 Dec 2026)

| Service | What the terms say | Decision for the owner |
|---|---|---|
| Higgsfield | Terms of Use s.4.4 (23 Oct 2026): it claims no ownership of Inputs or Outputs and does not restrict commercial use of Outputs; it may use Inputs and Outputs to train its own models except under an Enterprise Agreement; Outputs may not be used to train competing models; subscriptions auto-renew with overage fees | decide whether client material may be sent to it, and whether confidential work needs an enterprise agreement; Gate S covers the spend |
| Kling | Terms of Service s.4.6: Kling's written permission is needed for commercial use of Output; s.4.5: distributed Output carries Kling's brand label; Kling may train on Input and Output. The paid-service terms and the credits policy were not read | confirm in the paid terms before any client use; until then treat generated video as not cleared for commercial use |

## Catalogue rows still marked `to verify` (12)

Their licence pages returned an error, an empty shell or a sign-in page to the reader on 2 Dec 2026, so they were not
confirmed: Openverse, Haikei, Noun Project, Fontshare, Kling (assets); Tailwind Plus, SF Symbols (UI); Sketchfab,
Mixamo, Blender, Shadertoy, Higgsfield generate_3d (3D). Open them in a browser, read the licence, and update the row
(`library/catalog/README.md` says what `verified` means).

## Defects for the owner's cleanup (code edits outside this upgrade)

| Item | Finding |
|---|---|
| `library/tools/project.py:153-166` | copies every skill file as text, so 28 binary files in 15 skill folders are corrupted in `.claude/skills` and `.agents/skills`; fix: copy non-text files as bytes |
| `library/tools/build_index.py:28` | writes `library/INDEX.md` with the platform line ending |
| `mobile-app-shell/reference/shell/measure.mjs:18`, `templates/07-qa.json` | count targets under 24 px while the skill and Gate M ask for 44 px |
