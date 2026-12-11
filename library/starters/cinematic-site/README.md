# Cinematic site starter

The default starting point for a **cinematic site** and a **marketing site** (rows `cinematic-site` and
`marketing-site` in `library/registry/WORK-TYPES.md`). It is the code of the VisaPanda hero preview that the owner
approved on 2026-12-11 as good enough for client prototypes (reference entry `visapanda-hero-preview`), with
every VisaPanda brand asset, text and colour replaced by neutral placeholders.

Start here unless the run plan's reference study justifies another stack in writing
(`### Justification against the reference`).

## Start a project from it

```bash
# from the project root (not inside convenium-design)
cp -r <convenium-design>/library/starters/cinematic-site ./site
cd site
# fonts: download the files listed in public/fonts/README.md, or swap in the brand's type
npm install
npm run dev        # http://localhost:5173 and http://localhost:5173/about/
npm run build      # tsc --noEmit && vite build, output in dist/
```

Then replace, in this order: the placeholders (headline, lead, nav, proof figures, doors, captions), the palette
(`:root` tokens in `src/styles.css`, the `vec3` constants in `src/field.glsl.ts`, the material colours in
`src/Scene.tsx`, `P` in `src/textures.ts`), the signature object (`Passport` in `src/Scene.tsx` is a booklet with a
stamp; make it the client's own object), and the chapter-4 film (`.vid-ph` in `src/Hero.tsx`).

## What it contains

| Part | File | What it does |
|---|---|---|
| Pinned scrubbed hero | `src/Hero.tsx` | One master GSAP timeline, ScrollTrigger pin over 3.8 viewports, `scrub: 0.8`; positions are percent of scroll. Four chapters: arrive (load intro), flow 0–35 %, stamp 35–64 %, window 63–100 %. Chapter index and a progress line follow the scroll. |
| Load sequence and preloader | `src/Hero.tsx` (`.pre`) | Mark in a disc, fade, stage in, SplitText headline by masked characters, then nav, buttons and hints. Lenis starts only after the intro. |
| Shader background | `src/field.glsl.ts`, `Field` in `src/Scene.tsx` | Full-screen fbm strata field; uniforms for flow, camera push, intro and pointer. |
| react-three-fiber scene | `src/Scene.tsx`, `src/textures.ts` | Booklet with hinged cover and fanned pages, a stamp that presses, a seal and ink bloom; textures drawn on canvas at runtime; HDRI lighting; `dpr={[1,2]}`; render loop stops when the tab is hidden. |
| Lenis sync | `src/Hero.tsx` | One ticker: `lenis.on('scroll', ScrollTrigger.update)` and `gsap.ticker.add(t => lenis.raf(t * 1000))`, lag smoothing off. |
| Shared state, no re-renders | `src/state.ts` | GSAP writes numbers into `S`; three.js reads them every frame. |
| Custom cursor | `src/Cursor.tsx` | `gsap.quickTo` follower with labels (SCROLL, OPEN); only on fine pointers. |
| Magnetic button, tilt cards | `src/Hero.tsx`, `src/Next.tsx` | Elastic magnet on the primary button; "Choose your door" cards tilt and light under the pointer. |
| Reduced-motion fallback | `src/state.ts`, `src/Hero.tsx`, `src/Scene.tsx` | `prefers-reduced-motion`: one composed frame, no Lenis, no scrub, numbers shown final, canvas renders on demand. |
| Multi-page build | `vite.config.ts`, `about/index.html`, `src/about.tsx` | Each page is its own HTML entry and route. Add one `input` entry per page. |

## Default stack

Vite 8, React 19, TypeScript, GSAP 3.15 with ScrollTrigger and SplitText through `@gsap/react` (`useGSAP`),
Lenis 1.3, three.js 0.187 with `@react-three/fiber` 9 and `@react-three/drei` 10, GLSL in template strings.
The same list is `default_stack` in `library/registry/work-types.json`.

## Default asset libraries and licences

Checked on 2026-12-11 for the VisaPanda run. Check the licence again before shipping and keep a `CREDITS.md`
in the project for every file that needs attribution.

| Library or source | Use | Licence |
|---|---|---|
| GSAP 3.15 (incl. ScrollTrigger, SplitText, Flip, DrawSVG, MorphSVG) | motion | GSAP Standard "no charge" licence: any site or app; not inside no-code animation builders. Ask the owner if the product charges end users. |
| Lenis | smooth scroll | MIT |
| three.js, @react-three/fiber, @react-three/drei, @react-three/postprocessing | 3D | MIT |
| shadcn/ui, Radix UI primitives | accessible UI behind custom visuals | MIT |
| Magic UI | marquee, number ticker, bento, beams | MIT (the paid Pro templates are not needed) |
| React Bits | split text, magnet, tilted and spotlight cards, aurora | MIT + Commons Clause: fine inside a site; do not resell or repackage the components |
| Aceternity UI (free collection) | spotlight, sticky scroll reveal, hero parallax | site terms, no OSI licence: read the terms first; prefer Magic UI or React Bits when equal |
| Motion (motion.dev) | layout and presence animation | MIT |
| Phosphor icons, Lucide | icons | MIT, ISC |
| Poly Pizza | GLB models | per model: CC0 needs nothing; CC BY 3.0 needs a credit line in the shipped site |
| Poly Haven | HDRIs (the bundled `studio_small_09_1k.hdr`, Sergej Majboroda) | CC0 |
| Mixkit | stock video | Mixkit Stock Video Free License (confirm once in a browser before launch) |
| Fontshare | Gambetta, Manrope, JetBrains Mono | ITF Free Font License (files not in git, see `public/fonts/README.md`) |
| google/fonts | OFL families | SIL OFL 1.1 |

Full list with ten useful features per library: the VisaPanda project's `.olympus/reference/asset-libraries.md`
(owner's computer). Build-plan rule: name the libraries in the asset-library table of `06-build-plan.md`; Gate G
checks that they are present in the build.

## Not in the starter

No VisaPanda logo, mascot, video, copy or palette. No `node_modules`, no `dist`. No backend, forms, CMS or i18n.
Phone layout is the preview's; run Gate M on the real project.
