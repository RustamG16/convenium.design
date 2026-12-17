---
id: ui-003
title: Five resource libraries for premium sites (references, sliders, interactions, GSAP components, palettes)
source: ig-Dg9c6GXpAEb — https://www.instagram.com/reel/Dg9c6GXpAEb/ (ayzz.thedesigner)
evidence: whisper transcript (338 words) and post caption, convenium-intake/media/ig-Dg9c6GXpAEb/
filed: '2026-12-17'
verified: '2026-12-17'
intake_verdict: keep
verdict: park
intent: where to look for references and ready interactions; nothing here is installed
---

# Five resource libraries for premium sites

**Not installed; add at first real use.** A library enters a project only through this
card and one real use, never because the video named it.

## What the video says (claim, not verified)

"Stop designing your websites through just one prompt": better references beat a better
prompt. It names five resources in order. The caption tags `@osmo.supply`,
`@detailsdotso`, `@annnimate`. The creator gives the links only by DM, so the names
below were matched by us.

| As said in the video | Claim |
|---|---|
| "Detailed" | 3,700+ hand-picked websites and sections; study the interaction, make your own variation; has an MCP you install into Claude |
| "Smooth" | smooth sliders: easing, infinite loops, parallax; pre-made templates; works in Webflow |
| "Osmo Supply" | ready interactions (mega navigation, page and section transitions); copy the code, the Figma file or the Webflow component; makers won site awards |
| "Animate" | 180+ GSAP animation components by an award-winning developer "Julian"; live preview, copy, paste |
| "Maxi best of" | colour palettes pulled from real websites, with exact hex codes |

How they connect, per the video: you browse a reference (Details), then rebuild the
interaction with ready parts (Smooth, Osmo, Annnimate) and pick colours from a real site
(Maxibestof). Only Details is said to connect to Claude directly (MCP). Nothing else on
connection is said.

## What we verified (2026-12-17, each library's own site or repository)

| Library | URL | Maker | Licence / cost | Last activity | Check against the video |
|---|---|---|---|---|---|
| Details | https://details.so | "Details", made in Switzerland; no person named | proprietary; free account sees a small share, full library and MCP on paid plans | items marked "2D AGO", "updated weekly" | 3,700+ examples confirmed on the site. MCP exists (beta) at `https://api.details.so/mcp`, setup listed for Claude, Codex, Cursor. Site says examples are "references, not templates". |
| Smooothy | https://github.com/vallafederico/smooothy (npm `smooothy`, demo https://smooothy.vercel.app) | Federico Valla (repo owner) | MIT, free | last push 2026-09-07, 946 stars | **Match is our inference** from "smooth" + sliders + easing/infinite/parallax. Readme confirms infinite loop, snap, lerp smoothing, parallax values, no dependencies, optional GSAP ticker. "Templates" = premade slider classes in the readme. Webflow: not stated in the readme (unconfirmed). Demo site did not answer our fetch. |
| Osmo Supply | https://www.osmo.supply | Dennis Snellenberg and Ilja van Eck | paid membership; free demo of 20 resources; licensing agreement linked, not read | "new stuff every week"; 2026 showcase entries | Webflow and HTML components, page transitions, navigation, easings for CSS and GSAP confirmed. Awards claim matches the site's own statement (Awwwards SOTDs). Figma files not confirmed. |
| Annnimate | https://www.annnimate.com | site credits the studio "Good Fella"; the name "Julian" is **not** confirmed | paid library; free starter pack of 22 components; commercial client use allowed, no resale as a competing library | 54 components shipped in the last 30 days, changelog | GSAP components for React, Vue and HTML confirmed (187 on the site, video said 180+). It also has an MCP server (sign-in needed). |
| Maxibestof | https://maxibestof.one | **unverified** | **unverified** | **unverified** | Exists: search indexes show colour-palette tag pages and a website gallery on maxibestof.one. The site refused our fetches (HTTP 403), so maker, cost, licence and the "exact hex from real sites" claim stay unverified. |

## Useful for us?

| Library | Useful | Core row |
|---|---|---|
| Details | **Yes.** The strongest of the five for a cinematic site: real interaction references to study before direction is set. The MCP needs a paid plan, so start with browsing. | Sits beside **Direction and anti-generic taste** (`frontend-design`) as a reference source. Replaces nothing. |
| Smooothy | **Yes, for slider and carousel jobs only.** Free, MIT, tiny, made for exactly the drag-and-lerp feel the video shows. | Sits in **Scroll and animation engine** next to the `gsap-*` skills (GSAP can drive its loop). Replaces nothing. |
| Osmo Supply | Maybe. Award-level reference implementations, but paid; read the licence before any code is reused. | Sits beside **Motion and interaction detail** (`emil-design-eng`) as reference. Replaces nothing. |
| Annnimate | Maybe. Ready GSAP components save build time, but paid beyond the starter pack, and our GSAP skills already cover the engine. | Sits beside `gsap-core` / `gsap-timeline`. Replaces nothing. |
| Maxibestof | Weak until verified. Colour from real sites is a good habit, but nothing about the site could be confirmed. | No core row; stays a card. |

## Rule for use

Not installed; add at first real use. Anything paid needs the owner's yes before sign-up.
The free parts are now listed in the Reference study step (`START-HERE.md` § 0.5).
Use references to learn the interaction, not to copy a site's expression.
