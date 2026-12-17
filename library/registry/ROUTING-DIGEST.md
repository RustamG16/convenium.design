# Routing digest

One line per pipeline-active skill. Route from this table, then follow the two-stage skill-loading rule in `AGENTS.md`.
Unrouted skills (60) are in `UNROUTED.md` — capabilities, invoked explicitly, not part of the pipeline.

**default** marks the default loadout (`AGENTS.md` § Default loadout).

| Skill | Phase | Line |
|---|---|---|
| `olympus-design-director` | always | Orchestrate an evidence-based redesign through intake, audit, one direction resolved at intake, human appro… |
| `competitor-profiling` | diagnose | Profile a business's competitors from their URLs — offer, positioning, pricing, and how they present themse… |
| `customer-research` | diagnose | Synthesise existing customer evidence (interviews, tickets, reviews, surveys) into the user, their primary … |
| `product-marketing` | diagnose | Structure a business's offer, audience, ICP and positioning into a reusable context the Brand DNA is built on |
| `reference-deconstruction` | diagnose | Extracts transferable visual logic without copying expression. |
| `site-architecture` | diagnose | Plan the page/route hierarchy, navigation model, URL structure, and internal linking so the redesign has a … |
| `ui-ux` **default** | diagnose | Establishes product cognition, task journeys, progressive disclosure, recovery states, mobile priorities, a… |
| `ux-evidence-audit` | diagnose | Diagnoses source, browser, responsive, accessibility, and content evidence. |
| `apple-design` | direct | Applies Apple-inspired purpose, agency, familiarity, simplicity, typography, material restraint, and fluid … |
| `award-rubric` | direct | Independently critique and score the single frozen website direction against an approved brief using design… |
| `cinematic-copy-handoff` | direct | Define visitor questions, offer and service demonstrations before art direction |
| `concept-studio` | direct | Produce the one website redesign direction the approved brief specifies — in full: layout, typography, medi… |
| `convenium-design-style-picker` | direct | Path B of the taste-profile system |
| `convenium-design-taste-interview` | direct | Path A of the taste-profile system |
| `asset-director` **default** | prepare | Plans required media, provenance, rights, and fallbacks. |
| `brand-identity-studio` | prepare | Produce a professional brand identity and logo with AI image generation plus an open-source vector pipeline… |
| `gsap-core` **default** | prepare | Adds responsive, reduced-motion-aware tweens. |
| `gsap-plugins` **default** | prepare | Routes approved plugin use such as Flip, Draggable, or SplitText. |
| `gsap-scrolltrigger` **default** | prepare | Controls justified scroll-linked narratives and pinning. |
| `gsap-timeline` **default** | prepare | Sequences dependent animation beats. |
| `gsap-utils` **default** | prepare | Official GSAP skill for gsap.utils — clamp, mapRange, normalize, interpolate, random, snap, toArray, wrap, … |
| `higgsfield-brandkit` **default** | prepare | Brand-kit mockups through Higgsfield: logo, packaging, signage, merch, social graphics |
| `higgsfield-product-photoshoot` **default** | prepare | Product and brand stills through Higgsfield (GPT Image 2) |
| `video` **default** | prepare | Entry point for any video, reel or brand-film request; routes production to ../convenium-mediastudio. |
| `webgl-experience` **default** | prepare | Tests whether 3D has communication value and specifies a bounded fallback. |
| `animate` **default** | build | Build an animation from scratch, making the decisions in the order that determines whether it feels right —… |
| `awwwards-web-design` | build | Adds premium editorial craft after hierarchy is stable. |
| `better-colors` **default** | build | Build and check a colour system: palettes, tokens, contrast. |
| `better-typography` **default** | build | Set and review type: scale, spacing, wrapping, features. |
| `cinematic-gsap-lenis-motion-system` **default** | build | Create premium cinematic web motion with GSAP, ScrollTrigger and Lenis smooth scroll |
| `cinematic-scroll-storytelling` | build | Create cinematic scroll-driven landing pages with Lenis smooth scrolling, GSAP ScrollTrigger, scroll-linked… |
| `copywriting` | build | Write the interface's copy against the approved direction and primary action - headline, subheads, body, CT… |
| `emil-design-eng` **default** | build | Polishes component feel, interaction feedback, animation decisions, easing, performance, and invisible inte… |
| `gsap-frameworks` **default** | build | Scopes Vue, Nuxt, Svelte, and SvelteKit animation lifecycle. |
| `gsap-react` **default** | build | Scopes React animation lifecycle and cleanup. |
| `impeccable` **default** | build | Own the finish: commit the design system as numbers before layout (PRODUCT.md, DESIGN.md, design.json), the… |
| `mobile-app-shell` | build | Rebuild a site's phone experience when mobile pages are too long, unoptimized or below current standards |
| `mobile-web-app` **default** | build | Compose a page phone-first at 390 px and build it as a home-screen web app |
| `remotion-best-practices` **default** | build | Router for Remotion skills: pick create, markup or render. |
| `remotion-create` **default** | build | Create a new Remotion video project. |
| `remotion-markup` **default** | build | Remotion content, animation and effects practices. |
| `remotion-render` **default** | build | Render and export a Remotion video. |
| `scroll-scrubbed-visual-sequence` **default** | build | Build reversible scroll-controlled visual transformations with a pinned or sticky stage, normalized progres… |
| `taste-skill` **default** | build | Anti-slop frontend build for company, product, shop, SaaS and game sites: plain copy, one system, one secti… |
| `threejs-build` **default** | build | Implement an approved Three.js scene with phone GPU budgets and fallbacks |
| `better-interface` | verify | Combines all of the `better-*` skills into a single review across accessibility, layout, writing, typograph… |
| `copy-editing` | verify | Edit implemented interface copy in focused passes (clarity, concision, consistency, voice) without changing… |
| `design-analytics` | verify | Connects design hypotheses to a minimal event contract. |
| `gsap-performance` **default** | verify | Finds animation jank and layout-thrashing risk. |
| `visual-qa` **default** | verify | Verify an implemented website redesign against the approved direction using browser screenshots, responsive… |
