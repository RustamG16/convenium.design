# Routing digest

One line per pipeline-active skill. Route from this table, then follow the two-stage skill-loading rule in `AGENTS.md`.
Unrouted skills (61) are in `UNROUTED.md` — capabilities, invoked explicitly, not part of the pipeline.

**default** marks the default loadout (`AGENTS.md` § Default loadout).

| Skill | Phase | Line |
|---|---|---|
| `olympus-design-director` | always | Use when a page or site must be designed, redesigned or built end to end: routes intake, audit, one directi… |
| `competitor-profiling` | diagnose | Use when competitors must be researched from their URLs into structured competitor profiles. |
| `customer-research` | diagnose | Use when customer research must be run or synthesized: interviews, surveys, reviews, support tickets, forum… |
| `product-marketing` | diagnose | Use when the product marketing context (product, audience, positioning) must be written or updated before o… |
| `reference-deconstruction` | diagnose | Use when a named reference site, moodboard, screenshot or reel should shape the direction: extracts its tra… |
| `site-architecture` | diagnose | Use when a site's pages, navigation, URL structure or internal links must be planned or restructured. |
| `ui-ux` **default** | diagnose | Use when frontend work changes a product surface and needs a UI/UX quality gate: critique, states, accessib… |
| `ux-evidence-audit` | diagnose | Use when an existing page must be diagnosed before design work: collects browser, source, content, accessib… |
| `apple-design` | direct | Use when building or reviewing Apple-style gesture UI on the web: springs, drag, swipe and sheets, momentum… |
| `award-rubric` | direct | Use when a frozen direction or a finished build needs an independent score against the approved brief; it m… |
| `cinematic-copy-handoff` | direct | Use when a cinematic site with scroll-scrubbed video, WebGL or parallax needs its visitor story written bef… |
| `concept-studio` | direct | Use when the approved brief needs its one design direction written in full (layout, type, media, motion, mo… |
| `convenium-design-style-picker` | direct | Use when the owner wants to pick one of the built-in design doctrines as a style and fill the rest of the t… |
| `convenium-design-taste-interview` | direct | Use when the owner wants a bespoke taste profile built from a full interview over every field of the taste-… |
| `asset-director` **default** | prepare | Use when an approved concept needs photos, video, renders, textures or icons: writes the asset manifest and… |
| `brand-identity-studio` | prepare | Use when a client needs a logo or identity system: rendered options from an image model, shortlist, vectori… |
| `gsap-core` **default** | prepare | Adds responsive, reduced-motion-aware tweens. |
| `gsap-plugins` **default** | prepare | Routes approved plugin use such as Flip, Draggable, or SplitText. |
| `gsap-scrolltrigger` **default** | prepare | Controls justified scroll-linked narratives and pinning. |
| `gsap-timeline` **default** | prepare | Sequences dependent animation beats. |
| `gsap-utils` **default** | prepare | Official GSAP skill for gsap.utils — clamp, mapRange, normalize, interpolate, random, snap, toArray, wrap, … |
| `higgsfield-brandkit` **default** | prepare | Use when a full brand kit must be made or extended with Higgsfield: palette, logo marks, type, mockups, pac… |
| `higgsfield-product-photoshoot` **default** | prepare | Use when brand-quality product images must be made with Higgsfield: studio, lifestyle, hero banner, carouse… |
| `video` **default** | prepare | Use when video content must be produced with AI tools or code: generation, avatars, programmatic video, or … |
| `webgl-experience` **default** | prepare | Use when an approved concept may need WebGL: decides whether 3D earns its place and specifies a bounded Thr… |
| `animate` **default** | build | Use when something must be animated from scratch: decides whether to animate, why, with which tool, propert… |
| `awwwards-web-design` | build | Use when a high-end marketing or portfolio site should reach award level from reference analysis, GSAP moti… |
| `better-colors` **default** | build | Use when a colour system must be built or checked: palettes, semantic tokens, format conversion and contrast. |
| `better-typography` **default** | build | Use when the type scale, spacing, font features, wrapping, truncation or punctuation of a product must be s… |
| `cinematic-gsap-lenis-motion-system` **default** | build | Use when a premium editorial motion system must be built with GSAP, ScrollTrigger and Lenis: reveals, paral… |
| `cinematic-scroll-storytelling` | build | Use when a cinematic scroll-driven landing page must be analyzed or built with Lenis and ScrollTrigger: rev… |
| `copywriting` | build | Use when marketing copy for a page must be written or rewritten: headlines, value proposition, hero, calls … |
| `emil-design-eng` **default** | build | Polishes component feel, interaction feedback, animation decisions, easing, performance, and invisible inte… |
| `gsap-frameworks` **default** | build | Scopes Vue, Nuxt, Svelte, and SvelteKit animation lifecycle. |
| `gsap-react` **default** | build | Scopes React animation lifecycle and cleanup. |
| `impeccable` **default** | build | Own the finish: commit the design system as numbers before layout (PRODUCT.md, DESIGN.md, design.json), the… |
| `mobile-app-shell` | build | Use when an already built site's phone experience must be rebuilt: screen budgets, touch targets, phone scr… |
| `mobile-web-app` **default** | build | Use when a page must be composed phone-first at 390 px or behave as a home-screen web app: first viewport, … |
| `remotion-best-practices` **default** | build | Use when any Remotion video work starts: routes to the right Remotion skill. |
| `remotion-create` **default** | build | Use when a new Remotion video project must be created. |
| `remotion-markup` **default** | build | Use when Remotion content, animation or effects are being written. |
| `remotion-render` **default** | build | Use when a Remotion video must be rendered and exported. |
| `scroll-scrubbed-visual-sequence` **default** | build | Use when a visual must transform forward and backward with native scrolling: a pinned stage driven by one p… |
| `taste-skill` **default** | build | Use when a company, product, shop or SaaS site must avoid a generic AI look: plain copy, one system, one se… |
| `threejs-build` **default** | build | Use when an approved Three.js scene must be built after webgl-experience said go: GLB pipeline, renderer, p… |
| `better-interface` | verify | Use when one combined interface review is wanted across accessibility, layout, writing, typography, colour … |
| `copy-editing` | verify | Use when existing marketing copy must be edited, proofread, tightened or refreshed rather than rewritten fr… |
| `design-analytics` | verify | Use when a redesign with a business goal must be tied to measured behaviour: baseline, hypothesis, event co… |
| `gsap-performance` **default** | verify | Finds animation jank and layout-thrashing risk. |
| `visual-qa` **default** | verify | Use when a built page must be checked against the approved direction in a real browser: screenshots, respon… |
